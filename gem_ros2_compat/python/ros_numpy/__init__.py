import numpy as np

from sensor_msgs.msg import Image


_ENCODING_TO_DTYPE = {
    "mono8": (np.uint8, 1),
    "rgb8": (np.uint8, 3),
    "bgr8": (np.uint8, 3),
    "rgba8": (np.uint8, 4),
    "bgra8": (np.uint8, 4),
}


def _encoding_spec(encoding):
    if encoding not in _ENCODING_TO_DTYPE:
        raise ValueError(f"Unsupported image encoding: {encoding}")
    return _ENCODING_TO_DTYPE[encoding]


def numpify(message):
    if not isinstance(message, Image):
        raise TypeError("ros_numpy.numpify currently supports sensor_msgs.msg.Image only")

    dtype, channels = _encoding_spec(message.encoding)
    flat = np.frombuffer(message.data, dtype=dtype)

    if channels == 1:
        return flat.reshape((message.height, message.width))

    row_width = message.step // np.dtype(dtype).itemsize
    array = flat.reshape((message.height, row_width))
    array = array[:, : message.width * channels]
    return array.reshape((message.height, message.width, channels))


def msgify(msg_type, array, encoding="rgb8"):
    if msg_type is not Image:
        raise TypeError("ros_numpy.msgify currently supports sensor_msgs.msg.Image only")

    dtype, channels = _encoding_spec(encoding)
    image = np.asarray(array, dtype=dtype)
    if channels == 1 and image.ndim != 2:
        raise ValueError("mono8 images must be 2D arrays")
    if channels > 1 and (image.ndim != 3 or image.shape[2] != channels):
        raise ValueError(f"{encoding} images must have shape (H, W, {channels})")

    message = Image()
    message.encoding = encoding
    message.height = int(image.shape[0])
    message.width = int(image.shape[1])
    message.is_bigendian = False
    message.step = int(image.shape[1] * channels * image.dtype.itemsize)
    message.data = image.tobytes()
    return message
