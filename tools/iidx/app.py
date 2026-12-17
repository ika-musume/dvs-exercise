import argparse
import os
import time
from collections import deque

import cv2 as cv
import numpy as np

from live import Camera
from notes import Tracker, dvs_scores, video_scores
from panel import label, panel
from score import evaluate

parser = argparse.ArgumentParser()
parser.add_argument("--record")
parser.add_argument("--start", type=float, default=17)
parser.add_argument("--duration", type=float, default=25)
args = parser.parse_args()
cv.setNumThreads(3)
# Project the unmodified top 375 rows of the playfield into the calibrated screen rectangle.
x, y, w, h = 1610, 335, 792, 570
M = np.load("mapping.npy") @ np.array([[w / 396, 0, x], [0, h / 285, y], [0, 0, 1]])


def warp(a):
    return cv.warpPerspective(
        a, M, (396, 285), flags=cv.INTER_LINEAR | cv.WARP_INVERSE_MAP
    )


queue = deque(maxlen=90)
cam = Camera(lambda t, a: queue.append((t, a)))
name = "E850   /   DVS Note Monitor"
cv.namedWindow(name, cv.WINDOW_NORMAL)
cv.setWindowProperty(name, cv.WND_PROP_FULLSCREEN, cv.WINDOW_FULLSCREEN)
canvas = np.full((1080, 2560, 3), 18, np.uint8)
label(canvas, "E850    /    Connecting to DVS", 110, 540, 1.1, (240, 240, 240))
cv.imshow(name, canvas)
cv.waitKey(20)
sensor = np.zeros((507, 676, 3), np.uint8)
times = deque(maxlen=60)
v = cv.VideoCapture("lanes.mp4")


def reset():
    v.set(1, int(args.start * 60))
    return time.monotonic() - args.start, int(args.start * 60) - 1, Tracker(), Tracker()


mode = True
record = []
time.sleep(1)
queue.clear()
zero, index, tracker, reference = reset()
try:
    while True:
        now = time.monotonic()
        pos = now - zero
        if pos >= min(144.8, args.start + args.duration if args.record else 145):
            if args.record:
                break
            zero, index, tracker, reference = reset()
            continue
        while index < int(pos * 60):
            ok, video = v.read()
            if not ok:
                raise RuntimeError("Video ended")
            index += 1
            reference.update(index / 60, video_scores(video))
        while queue:
            stamp, a = queue.popleft()
            times.append(stamp)
            rect = warp(a)
            scores = dvs_scores(rect)
            tracker.update(stamp - zero - 0.106, scores / 15)
            if args.record:
                record.append((stamp - zero, rect))
            sensor = cv.cvtColor(
                np.uint8(np.minimum(np.log1p(a.astype("float32")) * 70, 255))[
                    ::-1, ::-1
                ],
                cv.COLOR_GRAY2BGR,
            )
        connected = bool(times and now - times[-1] < 1)
        fps = (len(times) - 1) / max(0.001, times[-1] - times[0]) if connected else 0
        live = tracker.state(pos)
        ref = reference.state(pos)
        canvas[:] = 18
        panel(
            canvas,
            video,
            sensor,
            live if mode else ref,
            "LIVE   /   USB ETHERNET" if connected else "RECONNECTING",
            "DVS" if mode else "VIDEO REF",
            fps,
            pos,
            len((tracker if mode else reference).events),
        )
        canvas[y : y + h, x : x + w] = cv.resize(video[:375], (w, h))
        label(
            canvas,
            "OPTICAL INPUT     /     SP  +  SCRATCH",
            x,
            y - 32,
            0.76,
            (208, 208, 208),
        )
        if args.record and index % 120 == 0 and live.any():
            cv.imwrite("preview.jpg", cv.resize(canvas, (1280, 540)))
        cv.imshow(name, canvas)
        key = cv.waitKey(1)
        if key == 27 or cv.getWindowProperty(name, cv.WND_PROP_VISIBLE) < 1:
            break
        if key in (86, 118):
            mode = not mode
        if os.path.exists("stop-monitor"):
            break
        time.sleep(max(0, zero + (index + 1) / 60 - time.monotonic() - 0.002))
finally:
    cv.destroyAllWindows()
    cam.close()
    v.release()
    if args.record:
        np.savez(
            args.record,
            t=[u for u, r in record],
            rect=[r for u, r in record],
            events=tracker.events,
            start=args.start,
            end=pos,
        )
        print("buffers:", len(record))
        evaluate(tracker.events, args.start + 0.5, pos - 0.5)
