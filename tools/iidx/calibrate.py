import subprocess
import threading
import time

import cv2 as c
import numpy as np

from read import frames

p = subprocess.Popen(["./board", "sh /tmp/sensor.sh"], stdout=subprocess.PIPE)
data = []


def listen():
    for a in frames(p.stdout):
        data.append(
            (
                time.monotonic(),
                c.resize(
                    np.minimum(a, 35).astype("float32"),
                    (240, 180),
                    interpolation=c.INTER_AREA,
                ),
            )
        )


threading.Thread(target=listen, daemon=True).start()
name = "DVS map"
c.namedWindow(name, c.WINDOW_NORMAL)
c.setWindowProperty(name, c.WND_PROP_FULLSCREEN, c.WINDOW_FULLSCREEN)
im = np.full((1080, 2560, 3), 18, np.uint8)
c.imshow(name, im)
c.waitKey(60)
while not data and p.poll() == None:
    c.waitKey(20)
t = time.monotonic()
xy = np.array([(x, y) for y in range(180, 1050, 100) for x in range(1200, 2540, 100)])
np.random.default_rng(7).shuffle(xy)
stamps = []
for i, (x, y) in enumerate(xy):
    im[:] = 18
    c.putText(
        im,
        "E850    /    OPTICAL MAPPING      %02d / %d" % (i + 1, len(xy)),
        (100, 520),
        0,
        1,
        (180, 180, 180),
        2,
        c.LINE_AA,
    )
    stamps.append(time.monotonic() - t)
    for j in range(7):
        im[y - 32 : y + 32, x - 32 : x + 32] = 18
        c.circle(
            im,
            (x + int(14 * np.sin(j * 0.9)), y + int(14 * np.cos(j * 0.9))),
            16,
            (250, 250, 250),
            -1,
        )
        c.imshow(name, im)
        if c.waitKey(16) == 27:
            raise SystemExit
c.destroyAllWindows()
np.savez(
    "mapdata",
    a=np.array([x for _, x in data]),
    t=np.array([u - t for u, _ in data]),
    xy=xy,
    s=stamps,
)
p.terminate()
