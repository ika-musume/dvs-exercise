import cv2 as c
import numpy as np

d = np.load("mapdata.npz")
a = d["a"]
t = d["t"]
xy = d["xy"]
s = d["s"]
b = np.median(a[::5], 0)
a = np.array([c.blur(x, (11, 11)) for x in a - b])
print(len(a), t[-1], s[-1])
best = 0
for lag in np.arange(0.02, 0.55, 0.02):
    points = []
    for i in range(len(xy) - 1):
        z = a[(t >= s[i] + lag) & (t < s[i + 1] + lag)]
        if len(z) < 2:
            continue
        m = z.mean(0)
        _, v, _, (x, y) = c.minMaxLoc(m)
        if v > 1.0 and 4 < x < 236 and 4 < y < 176:
            points.append([*xy[i], 2 * x, 2 * y, v])
    if len(points) < 5:
        continue
    pts = np.float32(points)
    M, mask = c.findHomography(pts[:, :2], pts[:, 2:4], c.RANSAC, 12)
    if M is None:
        continue
    score = mask.sum()
    if score > best:
        best = score
        mm = M
        pp = pts[mask.ravel() > 0]
        delay = lag
if best < 8 or np.ptp(pp[:, 2]) < 140 or np.ptp(pp[:, 3]) < 80:
    raise RuntimeError("Insufficient visible dots")
print(best, delay, mm, pp.round(1))
print(
    c.perspectiveTransform(
        np.float32([[[15, 15], [465, 15], [465, 345], [15, 345], [240, 180]]]),
        np.linalg.inv(mm),
    )
)
np.save("mapping", mm)
