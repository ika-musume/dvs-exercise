import os
import time
from collections import deque

import cv2 as c
import numpy as np

from live import Camera

data = deque(maxlen=3)
count = 0


def receive(t, a):
    global count
    count += 1
    data.append((t, a))
    if count % 60 == 1:
        print(round(t, 3), count, int(a.sum()), flush=True)
        c.imwrite(
            "current-dvs.png",
            np.uint8(np.clip(np.log1p(a.astype(float)) * 64, 0, 255))[::-1, ::-1],
        )


cam = Camera(receive)
name = "DVS focus"
c.namedWindow(name, c.WINDOW_NORMAL)
c.setWindowProperty(name, c.WND_PROP_FULLSCREEN, c.WINDOW_FULLSCREEN)
t = time.monotonic()
n = 0
try:
    while not os.path.exists("stop-stripes"):
        d = time.monotonic() - t
        im = np.full((1080, 2560, 3), 18, np.uint8)
        for x in range(1550 + int(d * 170) % 96, 2500, 96):
            c.rectangle(im, (x, 260), (x + 43, 940), (240, 240, 240), -1)
        recent = list(data)
        if recent:
            b = np.mean([a for stamp, a in recent], 0)
            b = np.uint8(np.clip(np.log1p(b) * 64, 0, 255))[::-1, ::-1]
            im[150:960, 100:1180] = c.cvtColor(
                c.resize(b, (1080, 810)), c.COLOR_GRAY2BGR
            )
        status = (
            "LIVE"
            if recent and time.monotonic() - recent[-1][0] < 1
            else "RECONNECTING"
        )
        c.putText(
            im,
            "E850    /    DVS FOCUS      |      " + status,
            (100, 100),
            0,
            1,
            (235, 235, 235),
            2,
            c.LINE_AA,
        )
        c.imshow(name, im)
        n += 1
        if c.waitKey(15) == 27:
            break
finally:
    c.destroyAllWindows()
    cam.close()
