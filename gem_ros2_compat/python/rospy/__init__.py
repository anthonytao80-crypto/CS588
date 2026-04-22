import logging
import math
import sys
import threading
import time as wall_time
import uuid

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.time import Time as RclpyTime


_LOGGER = logging.getLogger("rospy")

_NODE = None
_EXECUTOR = None
_SPIN_THREAD = None
_LOCK = threading.RLock()


class ROSException(Exception):
    pass


class ROSInterruptException(Exception):
    pass


class ServiceException(Exception):
    pass


def _ensure_rclpy(args=None):
    if not rclpy.ok():
        rclpy.init(args=args if args is not None else sys.argv)


def _normalize_name(name):
    normalized = name.strip()
    if normalized.startswith("~"):
        normalized = normalized[1:]
    normalized = normalized.lstrip("/")
    normalized = normalized.replace("/", ".")
    while ".." in normalized:
        normalized = normalized.replace("..", ".")
    return normalized


def _log(level, message):
    text = str(message)
    if _NODE is None:
        getattr(_LOGGER, level)(text)
        return
    getattr(_NODE.get_logger(), level)(text)


def loginfo(message):
    _log("info", message)


def logwarn(message):
    _log("warning", message)


def logerr(message):
    _log("error", message)


def get_ros2_node():
    if _NODE is None:
        raise ROSException("rospy.init_node() must be called before using this API")
    return _NODE


def _spin_forever():
    try:
        _EXECUTOR.spin()
    except Exception as exc:  # pragma: no cover - best-effort compatibility path
        _LOGGER.exception("ROS 2 executor stopped unexpectedly: %s", exc)


def init_node(name, anonymous=False, *args, **kwargs):
    global _NODE, _EXECUTOR, _SPIN_THREAD

    with _LOCK:
        if _NODE is not None:
            return _NODE

        _ensure_rclpy()

        node_name = name
        if anonymous:
            node_name = f"{name}_{uuid.uuid4().hex[:8]}"

        _NODE = rclpy.create_node(
            node_name,
            allow_undeclared_parameters=True,
            automatically_declare_parameters_from_overrides=True,
        )
        _EXECUTOR = MultiThreadedExecutor()
        _EXECUTOR.add_node(_NODE)
        _SPIN_THREAD = threading.Thread(target=_spin_forever, daemon=True)
        _SPIN_THREAD.start()
        return _NODE


def is_shutdown():
    return not rclpy.ok()


def spin():
    try:
        while rclpy.ok():
            wall_time.sleep(0.1)
    except KeyboardInterrupt as exc:  # pragma: no cover - keyboard path
        raise ROSInterruptException() from exc


def signal_shutdown(reason=""):
    if reason:
        loginfo(reason)

    global _NODE, _EXECUTOR, _SPIN_THREAD
    with _LOCK:
        if _EXECUTOR is not None and _NODE is not None:
            try:
                _EXECUTOR.remove_node(_NODE)
            except Exception:
                pass
        if _NODE is not None:
            try:
                _NODE.destroy_node()
            except Exception:
                pass
        _NODE = None
        _EXECUTOR = None
        _SPIN_THREAD = None
        if rclpy.ok():
            rclpy.shutdown()


def sleep(duration):
    wall_time.sleep(float(duration))


def get_time():
    if _NODE is None:
        return wall_time.time()
    return _NODE.get_clock().now().nanoseconds / 1e9


class Time:
    def __init__(self, secs=0.0):
        self._secs = float(secs)

    @staticmethod
    def now():
        return Time(get_time())

    def to_sec(self):
        return self._secs

    def to_rclpy_time(self):
        if math.isclose(self._secs, 0.0):
            return RclpyTime()
        nanoseconds = int(self._secs * 1e9)
        return RclpyTime(nanoseconds=nanoseconds)


class Rate:
    def __init__(self, hz):
        if hz <= 0:
            raise ROSException("Rate must be greater than zero")
        self._period = 1.0 / float(hz)

    def sleep(self):
        wall_time.sleep(self._period)


def get_param(name, default=None):
    node = get_ros2_node()
    normalized = _normalize_name(name)
    if not normalized:
        return default

    if not node.has_parameter(normalized):
        node.declare_parameter(normalized, default)

    value = node.get_parameter(normalized).value
    if value is None and default is not None:
        return default
    return value


def _coerce_message(msg_type, payload=None, kwargs=None):
    kwargs = kwargs or {}
    if isinstance(payload, msg_type):
        return payload

    if payload is None and not kwargs:
        return msg_type()

    message = msg_type()

    if kwargs:
        for key, value in kwargs.items():
            setattr(message, key, value)
        return message

    if hasattr(message, "data") and not isinstance(payload, (list, tuple, dict)):
        message.data = payload
        return message

    if isinstance(payload, dict):
        for key, value in payload.items():
            setattr(message, key, value)
        return message

    raise TypeError(f"Cannot coerce payload of type {type(payload)!r} into {msg_type!r}")


class _Publisher:
    def __init__(self, publisher, msg_type):
        self._publisher = publisher
        self._msg_type = msg_type

    def publish(self, payload=None, **kwargs):
        message = _coerce_message(self._msg_type, payload, kwargs)
        self._publisher.publish(message)

    def get_num_connections(self):
        return self._publisher.get_subscription_count()


def Publisher(topic, msg_type, queue_size=10, *args, **kwargs):
    node = get_ros2_node()
    publisher = node.create_publisher(msg_type, topic, queue_size)
    return _Publisher(publisher, msg_type)


def Subscriber(topic, msg_type, callback, queue_size=10, *args, **kwargs):
    node = get_ros2_node()
    return node.create_subscription(msg_type, topic, callback, queue_size)


class ServiceProxy:
    def __init__(self, service_name, service_type):
        self._service_name = service_name
        self._service_type = service_type
        self._client = get_ros2_node().create_client(service_type, service_name)

    def wait_for_service(self, timeout=None):
        timeout_sec = 0.1 if timeout is None else float(timeout)
        while rclpy.ok():
            if self._client.wait_for_service(timeout_sec=timeout_sec):
                return True
        return False

    def __call__(self, *args, **kwargs):
        request = self._service_type.Request()
        if len(args) == 1 and isinstance(args[0], self._service_type.Request):
            request = args[0]
        elif args:
            raise ServiceException("Only keyword arguments or a request object are supported")

        for key, value in kwargs.items():
            setattr(request, key, value)

        future = self._client.call_async(request)
        while rclpy.ok() and not future.done():
            wall_time.sleep(0.01)

        if future.exception() is not None:
            raise ServiceException(str(future.exception()))
        return future.result()


def wait_for_service(service_name, timeout=None):
    node = get_ros2_node()
    end_time = None if timeout is None else wall_time.time() + float(timeout)
    while rclpy.ok():
        names = {name for name, _types in node.get_service_names_and_types()}
        if service_name in names:
            return True
        if end_time is not None and wall_time.time() > end_time:
            return False
        wall_time.sleep(0.1)
    return False


class _Core:
    @staticmethod
    def is_shutdown():
        return is_shutdown()


class _RosTime:
    @staticmethod
    def wallsleep(duration):
        sleep(duration)


core = _Core()
rostime = _RosTime()
