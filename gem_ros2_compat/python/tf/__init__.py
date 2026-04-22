import time as wall_time

import rclpy
from rclpy.time import Time as RclpyTime
from tf2_ros import Buffer, TransformException
from tf2_ros import TransformListener as TF2TransformListener

import rospy

from .transformations import euler_from_quaternion, quaternion_from_euler


class TransformListener:
    def __init__(self):
        node = rospy.get_ros2_node()
        self._buffer = Buffer()
        self._listener = TF2TransformListener(self._buffer, node, spin_thread=False)

    def lookupTransform(self, target_frame, source_frame, time):
        if hasattr(time, "to_rclpy_time"):
            lookup_time = time.to_rclpy_time()
        else:
            lookup_time = RclpyTime()

        while rclpy.ok():
            try:
                transform = self._buffer.lookup_transform(target_frame, source_frame, lookup_time)
                translation = transform.transform.translation
                rotation = transform.transform.rotation
                return (
                    (translation.x, translation.y, translation.z),
                    (rotation.x, rotation.y, rotation.z, rotation.w),
                )
            except TransformException:
                wall_time.sleep(0.05)
