from collections import deque

import cv2 as cv
import numpy as np

# Horizontal boundaries in lanes.mp4. 0 is the turntable.
edges = np.array([0, 125, 198, 252, 326, 381, 454, 508, 584])


def profiles(a):
    w = a.shape[1] / 584
    return np.stack(
        [
            a[:, int((x + 7) * w) : int((y - 7) * w)].mean(1)
            for x, y in zip(edges, edges[1:])
        ]
    )


class Tracker:
    """Look for a downward trajectory and extrapolate its crossing of y=668."""

    def __init__(self, speed=1480):
        self.speed = speed
        self.history = deque()
        self.pending = [[] for _ in range(8)]
        self.last = np.full(8, -1.0)
        self.hold = np.full(8, -1.0)
        self.events = []

    def update(self, t, scores):
        while self.history and t - self.history[0][0] > 0.115:
            self.history.popleft()
        for k, v in enumerate(scores):
            # One candidate per band. Rows are in original video crop coordinates.
            peaks = np.where(
                (v >= 1)
                & (v == cv.dilate(v[:, None], np.ones((31, 1), np.uint8)).ravel())
            )[0]
            for y in peaks:
                if y < 90 or y > 363:
                    continue
                votes = 0
                for stamp, old in self.history:
                    dy = (t - stamp) * self.speed
                    if dy < 15 or y - dy < 0:
                        continue
                    pos = round(y - dy)
                    if old[k, max(0, pos - 21) : pos + 22].max() >= 0.85:
                        votes += 1
                if votes < 2:
                    continue
                eta = t + (668 - y) / self.speed
                q = self.pending[k]
                if all(abs(eta - u) > 0.057 for u in q) and eta - self.last[k] > 0.057:
                    q.append(eta)
        self.history.append((t, scores))

    def state(self, t):
        for k, q in enumerate(self.pending):
            while q and min(q) <= t:
                eta = min(q)
                q.remove(eta)
                self.last[k] = eta
                self.hold[k] = eta + 0.085
                self.events.append((round(eta, 4), k))
        return self.hold > t


def video_scores(frame):
    gray = cv.cvtColor(frame[:375], cv.COLOR_BGR2GRAY)
    return profiles(cv.blur(gray, (1, 7))) / 100


def dvs_scores(rect):
    # Local contrast removes static hot pixels and broad LCD refresh bands.
    f = profiles(rect.astype("float32"))
    f = cv.blur(f, (5, 1))
    contrast = f - cv.blur(f, (37, 1))
    contrast -= np.median(contrast, axis=0)
    return cv.resize(contrast, (375, 8)) / 0.8
