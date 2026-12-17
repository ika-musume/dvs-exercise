import cv2 as c

ink = (49, 37, 25)
red = (52, 43, 234)
paper = (244, 247, 249)
blue = (155, 95, 12)


def label(im, text, x, y, size=0.75, color=ink, thick=2):
    c.putText(im, text, (x, y), c.FONT_HERSHEY_SIMPLEX, size, color, thick, c.LINE_AA)


def panel(im, video, sensor, on, status, mode, fps, pos, count):
    im[:, :1320] = paper
    label(im, "E850   /   DVS", 54, 70, 0.85, blue)
    label(im, "Note monitor", 50, 147, 1.8, ink, 3)
    label(im, "IIDX 34    /    Cosmic ERA     +     SP ANOTHER", 54, 194, 0.75)
    label(im, "01     VIDEO", 55, 260, 0.65, blue)
    label(im, "02     SENSOR    /    S5KRC1S", 530, 260, 0.65, blue)
    im[288:795, 54:492] = c.resize(video, (438, 507))
    im[288:795, 530:1206] = c.resize(sensor, (676, 507))
    label(im, "%05.1f s" % pos, 55, 832, 0.7)
    label(im, status, 530, 832, 0.65, blue)
    label(im, "%4.1f buffers/s" % fps, 997, 832, 0.65)
    label(im, "03     " + mode, 55, 899, 0.63, blue)
    label(im, "ESC   exit", 55, 989, 0.6)
    label(im, "V   switch input", 55, 1028, 0.6)
    label(im, "%d cues" % count, 55, 949, 0.72)
    c.circle(im, (432, 958), 93, ink, -1, c.LINE_AA)
    c.circle(im, (432, 958), 80, red if on[0] else (95, 84, 70), -1, c.LINE_AA)
    c.circle(im, (432, 958), 55, ink, 3, c.LINE_AA)
    label(im, "SCR", 404, 966, 0.65, paper)
    for k in range(1, 8):
        x = 548 + 83 * k
        y = 944 if k % 2 else 851
        c.rectangle(im, (x - 41, y), (x + 41, y + 114), ink, -1)
        c.rectangle(
            im,
            (x - 37, y + 4),
            (x + 37, y + 110),
            red if on[k] else ((255, 255, 255) if k % 2 else (79, 65, 48)),
            -1,
        )
        label(im, str(k), x - 10, y + 68, 0.95, ink if k % 2 and not on[k] else paper)
