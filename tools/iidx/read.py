import struct
import zlib

import numpy as np


def frames(f):
    while h := f.read(4):
        n = struct.unpack("<I", h)[0]
        assert 0 < n < 200000
        yield np.frombuffer(zlib.decompress(f.read(n)), np.uint8).reshape(360, 480)


if __name__ == "__main__":
    import sys

    import cv2

    a = np.array(list(frames(open(sys.argv[1], "rb"))))
    print(a.shape, a.sum((1, 2))[:30])
    cv2.imwrite("sensor.jpg", np.clip(a.mean(0) * 50, 0, 255).astype("uint8"))
