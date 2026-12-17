import sys

import cv2 as cv
import numpy as np

from notes import Tracker, dvs_scores
from score import evaluate

d = np.load(sys.argv[1] + ".npz")
t = d["t"]
r = d["rect"]
print(len(r), np.percentile(np.diff(t), [10, 50, 90, 99, 100]))
scores = np.array([dvs_scores(a) for a in r])
print(np.percentile(scores, [50, 90, 95, 99, 99.9, 100]))
cv.imwrite(
    "rect.png",
    np.uint8(
        np.minimum(
            np.log1p(
                np.vstack([np.hstack(r[i : i + 3]) for i in (40, 220)]).astype(
                    "float32"
                )
            )
            * 70,
            255,
        )
    ),
)
for threshold in [12, 13, 14, 15, 16, 17, 18]:
    tr = Tracker()
    for stamp, s in zip(t, scores):
        tr.update(stamp - 0.106, s / threshold)
        tr.state(stamp)
    print(threshold, end=" ")
    evaluate(tr.events, d["start"] + 0.5, d["end"] - 0.5)
