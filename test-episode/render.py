"""Render the Ashburn Lane test episode: stills with slow camera moves + 2 clips + Kokoro lines.
Run: python render.py  (Windows python with Pillow + numpy, ffmpeg on PATH). Output: out/ashburn-lane-test.mp4
"""
import json, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out"); os.makedirs(OUT, exist_ok=True)
FPS, W, H, SR = 24, 1920, 1080, 24000
DUR = json.load(open(os.path.join(ROOT, "voice/out/dur.json")))

# (shot, source, line id or None, min seconds, move)  move: in / out / left / right / clip
SHOTS = [
    (1, "places/lane-v1.png", "n01", 3, "right"),
    (2, "WINDOW", "n02", 3, "in"),
    (3, "shots/s03.png", None, 3, "in"),
    (4, "shots/s04.png", "n04", 3, "left"),
    (5, "shots/s05.png", "n05", 3, "in"),
    (6, "shots/s06.png", "r06", 3, "out"),
    (7, "shots/s07.png", "r07", 3, "right"),
    (8, "shots/s08.png", "k08", 2.8, "in"),
    (9, "shots/s09.png", "r09", 2.5, "in"),
    (10, "shots/s10.png", None, 2.5, "in"),
    (11, "clips/clipA.mp4", None, 5, "clip"),
    (12, "shots/s12.png", "r12", 2.5, "out"),
    (13, "places/void-v1.png", None, 2.5, "in"),
    (14, "shots/s14.png", None, 3, "out"),
    (15, "clips/clipB.mp4", "v15", 5, "clip"),
    (16, "shots/s16.png", "k16", 2.5, "in"),
    (17, "shots/s17.png", "v17", 3, "in"),
    (18, "shots/s18.png", "r18", 2.5, "left"),
    (19, "shots/s19.png", None, 2.5, "in"),
    (20, "shots/s20.png", "n20", 3, "right"),
    (21, "shots/s21.png", "s21", 3, "in"),
    (22, "shots/s22.png", "n22", 3, "out"),
    (23, "TITLE", None, 5, "in"),
]
LEAD, TAIL = 0.4, 0.8  # silence before / after each line inside its shot


def window_crop():
    im = Image.open(os.path.join(ROOT, "places/lane-v1.png")).convert("RGB")
    w, h = im.size
    cw = int(w * .40); ch = cw * 9 // 16
    x0, y0 = int(w * .55), int(h * .05)
    p = os.path.join(OUT, "s02.png"); im.crop((x0, y0, x0 + cw, y0 + ch)).save(p); return p


def title_card():
    im = Image.new("RGB", (W, H), "#07060a"); d = ImageDraw.Draw(im)
    big = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", 150)
    small = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 30)
    t = "A R I O N   W O R L D"
    bw = d.textlength(t, font=big); d.text(((W - bw) / 2, 420), t, fill="#e8b85a", font=big)
    s = "Test episode  ·  Ashburn Lane  ·  made with AI pictures, clips and voices"
    sw = d.textlength(s, font=small); d.text(((W - sw) / 2, 640), s, fill="#8a8478", font=small)
    p = os.path.join(OUT, "s23.png"); im.save(p); return p


def seg_still(src, sec, move, out):
    n = int(round(sec * FPS))
    z = {"in": f"1+0.10*on/{n}", "out": f"1.10-0.10*on/{n}"}.get(move, "1.08")
    x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(move, "(iw-iw/zoom)/2")
    vf = (f"scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='{x}':y='(ih-ih/zoom)/2':d={n}:s={W}x{H}:fps={FPS},"
          "format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", out], check=True)


GRADE = {"clipB.mp4": "curves=all='0/0 0.45/0.18 0.8/0.6 1/1',eq=saturation=0.75,"}  # H3 Max drew the void too blue


def seg_clip(src, sec, out):
    n = int(round(sec * FPS))
    vf = f"{GRADE.get(os.path.basename(src), '')}scale={W}:{H}:flags=lanczos,fps={FPS},tpad=stop_mode=clone:stop_duration=5,format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-crf", "16", "-preset", "medium", out], check=True)


def read_wav(p):
    with wave.open(p) as w:
        assert w.getframerate() == SR and w.getnchannels() == 1, p
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def main():
    segs, t, cues = [], 0.0, []
    for shot, src, line, mn, move in SHOTS:
        sec = max(mn, LEAD + DUR[line] + TAIL) if line else mn
        sec = round(sec * FPS) / FPS
        out = os.path.join(OUT, f"seg{shot:02d}.mp4")
        if src == "WINDOW": src = window_crop()
        elif src == "TITLE": src = title_card()
        else: src = os.path.join(ROOT, src)
        (seg_clip if move == "clip" else lambda s, d, o: seg_still(s, d, move, o))(src, sec, out)
        if line: cues.append((t + LEAD, line))
        segs.append(out); t += sec
    lst = os.path.join(OUT, "segs.txt")
    open(lst, "w").write("".join(f"file '{s.replace(os.sep, '/')}'\n" for s in segs))
    video = os.path.join(OUT, "video.mp4")
    fo = t - 1.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"fade=in:st=0:d=1,fade=out:st={fo:.2f}:d=1", "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", video], check=True)
    mix = np.zeros(int(t * SR) + SR, np.float32)
    for at, line in cues:
        a = read_wav(os.path.join(ROOT, f"voice/out/{line}.wav")); i = int(at * SR); mix[i:i + len(a)] += a
    raw = os.path.join(OUT, "mix-raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    # dialogue bus: even out the Kokoro peaks so mux.sh loudnorm hits -14 LUFS under -1.2 dB true peak
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    "acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,alimiter=limit=0.6:level=false",
                    os.path.join(OUT, "mix.wav")], check=True)
    json.dump([{"t": round(a, 2), "line": l} for a, l in cues], open(os.path.join(OUT, "cues.json"), "w"), indent=1)
    print(f"length {t:.1f}s, {len(segs)} shots, {len(cues)} lines")


if __name__ == "__main__":
    main()
