import cv2 as cv
import numpy as np

from notes import Tracker, video_scores

v = cv.VideoCapture("lanes.mp4")
tr = Tracker()
i = 0
while True:
    ok, f = v.read()
    if not ok:
        break
    if 16 <= i / 60 < 145:
        tr.update(i / 60, video_scores(f))
        tr.state(i / 60)
    i += 1
np.savetxt(
    "reference.csv",
    tr.events,
    fmt=["%.4f", "%d"],
    delimiter=",",
    header="video_seconds,lane",
)
print(len(tr.events), np.bincount([k for t, k in tr.events]), tr.events[:15])
