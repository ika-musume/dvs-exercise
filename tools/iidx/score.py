import numpy as np


def evaluate(events, start, end):
    ref = np.loadtxt("reference.csv", delimiter=",")
    truth = list(ref[(ref[:, 0] >= start) & (ref[:, 0] <= end)])
    n = len(truth)
    hits = []
    m = 0
    for t, k in events:
        if not start <= t <= end:
            continue
        m += 1
        dist, i = min(
            [(abs(t - u), i) for i, (u, j) in enumerate(truth) if k == j] + [(999, -1)]
        )
        if dist <= 0.055:
            hits.append(t - truth.pop(i)[0])
    print(
        "reference",
        n,
        "detected",
        m,
        "matches",
        len(hits),
        "precision",
        round(len(hits) / max(m, 1), 3),
        "recall",
        round(len(hits) / max(n, 1), 3),
        "median offset",
        np.median(hits) if hits else "-",
    )


if __name__ == "__main__":
    import sys

    d = np.load(sys.argv[1])
    evaluate(d["events"], float(d["start"]) + 0.5, float(d["end"]) - 0.5)
