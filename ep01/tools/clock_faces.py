"""Find clock faces (bright ellipses) in a still. usage: clock_faces.py in.png out_overlay.png out.json"""
import cv2, numpy as np, json, sys
im = cv2.imread(sys.argv[1]); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
faces = []
for th in (170, 150, 130, 110):
    b = (cv2.GaussianBlur(g, (5, 5), 0) > th).astype(np.uint8) * 255
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    for c in cs:
        a = cv2.contourArea(c)
        if a < 500 or len(c) < 20: continue
        (x, y), (w, h), ang = cv2.fitEllipse(c)
        ea = np.pi * w * h / 4
        if not (.85 < a / ea < 1.12) or min(w, h) / max(w, h) < .45: continue
        hull = cv2.contourArea(cv2.convexHull(c))
        if a / hull < .93: continue
        if any((x - f[0]) ** 2 + (y - f[1]) ** 2 < (max(w, h) / 2) ** 2 * .5 for f in faces): continue
        faces.append([round(x), round(y), round(w / 2), round(h / 2), round(ang)])
o = im.copy()
for i, (x, y, rx, ry, a) in enumerate(faces):
    cv2.ellipse(o, ((x, y), (rx * 2, ry * 2), a), (0, 0, 255), 2)
    cv2.putText(o, str(i), (x - 8, y + 6), 0, .7, (0, 255, 0), 2)
cv2.imwrite(sys.argv[2], o); json.dump(faces, open(sys.argv[3], 'w'))
print(len(faces), faces)
