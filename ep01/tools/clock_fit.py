"""Fit a face ellipse around each seed point. usage: clock_fit.py in.png seeds.json overlay.png out.json
seeds: [[x, y, r_guess], ...]"""
import cv2, numpy as np, json, sys
im = cv2.imread(sys.argv[1]); g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (5, 5), 0)
faces = []
for x, y, r in json.load(open(sys.argv[2])):
    R = int(r * 1.6); x0, y0 = max(x - R, 0), max(y - R, 0)
    w = g[y0:y + R, x0:x + R]
    t, b = cv2.threshold(w, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((max(3, r // 5),) * 2, np.uint8))
    n, lab = cv2.connectedComponents(b)
    l = lab[y - y0, x - x0]
    if l == 0: print('miss', x, y); faces.append([x, y, r, r, 0, 0]); continue
    m = (lab == l).astype(np.uint8) * 255
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    (cx, cy), (ew, eh), a = cv2.fitEllipse(cv2.convexHull(c))
    faces.append([round(cx + x0), round(cy + y0), round(ew / 2), round(eh / 2), round(a), 1])
o = im.copy()
for i, (x, y, rx, ry, a, ok) in enumerate(faces):
    cv2.ellipse(o, ((x, y), (rx * 2, ry * 2), a), (0, 0, 255) if ok else (255, 0, 0), 2)
    cv2.putText(o, str(i), (x - 8, y + 6), 0, .7, (0, 255, 0), 2)
cv2.imwrite(sys.argv[3], o); json.dump(faces, open(sys.argv[4], 'w')); print(faces)
