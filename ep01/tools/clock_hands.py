"""Repaint clock hands so each face shows its own time.
usage: clock_hands.py in.png faces.json out.png
faces.json: [[cx, cy, rx, ry, angle_deg, "H:MM"(, "dark")], ...]  (ellipse as from cv2.fitEllipse: rx along angle, ry across)"""
import cv2, numpy as np, json, sys, math

def pt(f, r, theta):  # theta: clock angle in radians, 0 = 12 o'clock, clockwise
    cx, cy, rx, ry, a = f[:5]
    u, v = r * math.sin(theta) * rx, -r * math.cos(theta) * ry
    a = math.radians(a)
    return cx + u * math.cos(a) - v * math.sin(a), cy + u * math.sin(a) + v * math.cos(a)

def repaint(img, f):
    cx, cy, rx, ry, a, t = f[:6]
    dark = len(f) > 6 and f[6] == "dark"  # dark dial with light (gold) hands
    h, m = map(int, t.split(':'))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    # face-normalized radius for every pixel near the face
    Y, X = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    ar = math.radians(a); dx, dy = X - cx, Y - cy
    u = (dx * math.cos(ar) + dy * math.sin(ar)) / rx
    v = (-dx * math.sin(ar) + dy * math.cos(ar)) / ry
    rr = np.sqrt(u * u + v * v)
    face = rr < .9
    ref = np.median(gray[(rr > .3) & (rr < .6)])
    inner = rr < .64
    mask = (inner & ((gray > ref + 40) if dark else (gray < ref * .72))).astype(np.uint8) * 255
    k = max(3, int(min(rx, ry) / 12)) | 1
    mask = cv2.dilate(mask, np.ones((k, k), np.uint8))
    mask[rr > .7] = 0
    hand_col = np.percentile(img[(mask > 0)].reshape(-1, 3), 92 if dark else 8, axis=0) if mask.any() else np.array([18, 24, 34])  # BGR warm near-black
    print(t, round(float(ref)), dark, hand_col.round()) if "-v" in sys.argv else None
    out = cv2.inpaint(img, mask, max(3, int(min(rx, ry) / 6)), cv2.INPAINT_TELEA)
    # draw new hands on a supersampled layer
    S = 4; w = max(2.0, min(rx, ry) / 11)
    lay = np.zeros((img.shape[0] * S, img.shape[1] * S), np.uint8)
    def hand(length, theta, width):
        p0 = pt(f, -.12, theta); p1 = pt(f, length, theta)
        cv2.line(lay, (int(p0[0] * S), int(p0[1] * S)), (int(p1[0] * S), int(p1[1] * S)), 255, max(1, int(width * S)), cv2.LINE_AA)
    hand(.47, 2 * math.pi * ((h % 12) + m / 60) / 12, w * 1.25)
    hand(.70, 2 * math.pi * m / 60, w * .85)
    cv2.circle(lay, (int(cx * S), int(cy * S)), int(w * 1.3 * S), 255, -1, cv2.LINE_AA)
    al = cv2.resize(lay, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    al = cv2.GaussianBlur(al, (3, 3), .6)[..., None] * face[..., None]
    return (out * (1 - al) + hand_col * al).astype(np.uint8)

img = cv2.imread(sys.argv[1])
for f in json.load(open(sys.argv[2])):
    img = repaint(img, f)
cv2.imwrite(sys.argv[3], img)
