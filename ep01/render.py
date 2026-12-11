"""Render Episode 1 from shots.json (python parse.py first) + voice/out + sfx/ + music/.
Run: python render.py   (Windows python with Pillow + numpy, ffmpeg on PATH)
Out: out/video.mp4 + out/mix.wav + out/ep01.srt; then mux.sh in WSL adds the sound.
A shot with no picture yet gets a STAND-IN (its place plate) and is listed at the end: never silent."""
import re
import json, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out"); os.makedirs(os.path.join(OUT, "seg"), exist_ok=True)
FPS, W, H, SR = 24, 1920, 1080, 48000
FX_GAIN = 0.0  # owner 12-10: effects off, music + voices only (set 1.0 to bring them back)
LEAD, GAP, TAIL, MIN_SEC, CLIP_SEC = 0.5, 0.45, 0.9, 3.0, 5.0
DUR = json.load(open(os.path.join(ROOT, "voice/out/dur.json")))
REFS = json.load(open(os.path.join(ROOT, "refs.json")))
AMBIENT = {"void_wind", "wall_hum", "stove_tick", "city_hum", "dawn_birds", "market_morning", "clock_wall",
           "dusk_crowd", "night_hum", "wind", "night_wind", "guild_room", "tools"}
PART_MUSIC = {"COLD OPEN": "dark", "PART 1": "warm", "PART 2": "theme", "PART 3": "dark", "PART 4": "theme", "TAG": "warm"}
PLACE_PLATE = {"void": "../test-episode/places/void-v1.png", "room": "../test-episode/places/room-v1.png",
               "lane": "../test-episode/places/lane-v1.png", "rooftop": "../test-episode/places/lane-v1.png",
               "market": "places/market.png", "shop": "places/shop.png", "dusk": "places/dusk.png", "guild": "places/guild.png"}
GRADE = {"clipB.mp4": "curves=all='0/0 0.45/0.18 0.8/0.6 1/1',eq=saturation=0.75,"}  # H3 Max drew the void too blue
FONT_B, FONT = "C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/segoeui.ttf"


def card(kind):
    im = Image.new("RGB", (W, H), "#07060a"); d = ImageDraw.Draw(im)
    def ctext(s, y, f, c):
        d.text(((W - d.textlength(s, font=f)) / 2, y), s, fill=c, font=f)
    if kind == "TITLE":
        ctext("A R I O N   W O R L D", 400, ImageFont.truetype(FONT_B, 150), "#e8b85a")
        ctext("Episode 1  ·  Ashburn Lane", 610, ImageFont.truetype(FONT_B, 54), "#c9c2b4")
    else:
        ctext("Next week: Episode 2", 360, ImageFont.truetype(FONT_B, 72), "#e8b85a")
        ctext("Pictures, motion clips and voices in this episode were made with AI tools.", 560, ImageFont.truetype(FONT, 34), "#8a8478")
        ctext("Story, script and edit: Arion World.", 615, ImageFont.truetype(FONT, 34), "#8a8478")
    p = os.path.join(OUT, f"{kind.lower()}.png"); im.save(p); return p


def source(s):
    sid = s["id"]
    if sid == "t01": return card("TITLE"), False
    if sid == "t02": return card("ENDCARD"), False
    if sid in REFS["reuse"] and os.path.exists(os.path.join(ROOT, REFS["reuse"][sid])):
        return os.path.join(ROOT, REFS["reuse"][sid]), False
    for p in (f"clips/{sid}.mp4", f"shots/{sid}.png"):
        if os.path.exists(os.path.join(ROOT, p)): return os.path.join(ROOT, p), False
    return os.path.join(ROOT, PLACE_PLATE[s["place"]]), True


def seg_still(src, sec, move, out, fx=""):
    n = int(round(sec * FPS))
    z = {"in": f"1+0.10*on/{n}", "out": f"1.10-0.10*on/{n}", "up": "1.10", "down": "1.10", "hold": f"1+0.03*on/{n}"}.get(move, "1.08")
    x = {"left": f"(iw-iw/zoom)*(1-on/{n})", "right": f"(iw-iw/zoom)*on/{n}"}.get(move, "(iw-iw/zoom)/2")
    y = {"up": f"(ih-ih/zoom)*(1-on/{n})", "down": f"(ih-ih/zoom)*on/{n}"}.get(move, "(ih-ih/zoom)/2")
    vf = (f"scale=3840:2160:flags=lanczos,zoompan=z='{z}':x='{x}':y='{y}':d={n}:s={W}x{H}:fps={FPS}{fx},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", out], check=True)


def seg_clip(src, sec, out, fx=""):
    n = int(round(sec * FPS))
    vf = f"{GRADE.get(os.path.basename(src), '')}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=8{fx},format=yuv420p"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-an", "-vf", vf, "-frames:v", str(n),
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", out], check=True)


def read_wav(p):
    """Mono float at SR (voices are 24 kHz -> linear upsample; sfx are already 48 kHz)."""
    with wave.open(p) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth(); raw = w.readframes(w.getnframes())
    a = (np.frombuffer(raw, np.int16).astype(np.float32) / 32768) if sw == 2 else np.frombuffer(raw, np.float32).copy()
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    return a


def read_any(p):
    """sound.py writes float32 wavs, which the wave module can't open: let ffmpeg convert."""
    tmp = os.path.join(OUT, "tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", tmp], check=True)
    return read_wav(tmp)


def place(buf, a, t, g=1.0):
    i = max(0, int(t * SR)); n = min(len(a), len(buf) - i)
    if n > 0: buf[i:i + n] += a[:n] * g


def fades(a, f):
    f = min(int(f * SR), len(a) // 2)
    if f: a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a


def smooth(a, n):
    """Moving average via cumsum: O(N). np.convolve with a long kernel is O(N*n) and hung on 20 min of audio."""
    c = np.cumsum(np.concatenate([[0.0], np.pad(a, (n // 2, n - 1 - n // 2))]))
    return ((c[n:] - c[:-n]) / n).astype(np.float32)


def srt_time(t):
    ms = int(round(t * 1000)); return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    shots = json.load(open(os.path.join(ROOT, "shots.json"), encoding="utf-8"))
    segs, t, cues, hits, amb, parts, standins = [], 0.0, [], [], [], [], []
    for i, s in enumerate(shots):
        src, stand = source(s)
        # owner 12-10 "rugged": one conversation flows across its shots (short gaps), a new place dips through black
        new_in = i == 0 or shots[i - 1]["place"] != s["place"]
        new_out = i == len(shots) - 1 or shots[i + 1]["place"] != s["place"]
        lead, tail = (LEAD if new_in else .2), (TAIL if new_out else .35)
        if stand: standins.append(s["id"])
        is_clip = src.endswith(".mp4")
        sec = lead + sum(DUR[l["id"]] for l in s["lines"]) + GAP * max(0, len(s["lines"]) - 1) + tail if s["lines"] else 0
        sec = round(max(sec, CLIP_SEC if is_clip else MIN_SEC) * FPS) / FPS
        out = os.path.join(OUT, "seg", f"{s['id']}.mp4")
        fx = (",fade=t=in:st=0:d=0.35" if new_in else "") + (f",fade=t=out:st={sec - .35:.3f}:d=0.35" if new_out else "")
        st = os.stat(src); key = f"{src}|{st.st_mtime_ns}|{st.st_size}|{sec}|{s['move']}|{fx}"  # file stamp: a replaced picture re-renders
        stamp = out + ".key"
        if not (os.path.exists(out) and os.path.exists(stamp) and open(stamp).read() == key):
            (seg_clip(src, sec, out, fx) if is_clip else seg_still(src, sec, s["move"], out, fx)); open(stamp, "w").write(key)
        lt = t + lead
        for l in s["lines"]:
            cues.append((lt, l["id"], l["who"], l["text"])); lt += DUR[l["id"]] + GAP
        for tag in s["sfx"]:
            (amb if tag in AMBIENT else hits).append((t, sec, tag))
        parts.append((t, sec, next(v for k, v in PART_MUSIC.items() if s["part"].startswith(k))))
        segs.append(out); t += sec
    lst = os.path.join(OUT, "segs.txt")
    open(lst, "w").write("".join(f"file '{p.replace(os.sep, '/')}'\n" for p in segs))
    video = os.path.join(OUT, "video.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"fade=in:st=0:d=1,fade=out:st={t - 1.5:.2f}:d=1.5", "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", video], check=True)

    n = int(t * SR) + SR
    voice, fx, mus = (np.zeros(n, np.float32) for _ in range(3))
    for at, lid, _, _ in cues:
        place(voice, read_wav(os.path.join(ROOT, f"voice/out/{lid}.wav")), at)
    cache = {}
    def snd(tag):
        if tag not in cache: cache[tag] = read_any(os.path.join(ROOT, "sfx", f"{tag}.wav"))
        return cache[tag]
    for st, sec, tag in amb:  # tile on absolute time so a tag running over several shots stays one seamless loop
        loop = snd(tag); i0, i1 = int(st * SR), int((st + sec) * SR)
        idx = np.arange(i0, i1) % len(loop); place(fx, fades(loop[idx].copy(), .35), st, .14)  # owner 12-10: effects were disturbing
    for st, sec, tag in hits:
        place(fx, snd(tag), st + .12, .28)
    # music: one cue per part, faded at part edges
    runs = []
    for st, sec, cue in parts:
        if runs and runs[-1][2] == cue and abs(runs[-1][0] + runs[-1][1] - st) < 1e-6: runs[-1][1] += sec
        else: runs.append([st, sec, cue])
    for st, sec, cue in runs:
        loop = read_any(os.path.join(ROOT, "music", f"{cue}.wav"))
        idx = np.arange(int(sec * SR)) % len(loop); place(mus, fades(loop[idx].copy(), 2.0), st, .22)
    # duck music + ambience under dialogue
    env = smooth(np.abs(voice), SR // 10)
    duck = 1 - .55 * np.clip(env / .02, 0, 1)
    duck = smooth(duck, SR // 4)
    mix = voice + FX_GAIN * fx * (.25 + .75 * duck) + mus * duck
    raw = os.path.join(OUT, "mix-raw.wav")
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
    comp = os.path.join(OUT, "mix-comp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af",
                    "acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2", comp], check=True)
    # gain to ~-14 LUFS, then limit at 4x oversampling so true peaks stay under -2 dB (mux.sh wants <= -1.2)
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", comp, "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    loud = float(re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", meas, re.M)[-1])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", comp, "-af",
                    f"volume={-13.6 - loud:.2f}dB,aresample=192000,alimiter=limit=0.7:level=false:attack=1:release=50,aresample=48000",
                    os.path.join(OUT, "mix.wav")], check=True)
    with open(os.path.join(OUT, "ep01.srt"), "w", encoding="utf-8") as f:
        for k, (at, lid, who, text) in enumerate(cues, 1):
            f.write(f"{k}\n{srt_time(at)} --> {srt_time(at + DUR[lid])}\n{text}\n\n")
    json.dump({"length": round(t, 2), "cues": [c[:3] for c in cues], "standins": standins},
              open(os.path.join(OUT, "cues.json"), "w"), indent=1)
    print(f"length {t / 60:.1f} min, {len(segs)} shots, {len(cues)} lines, {len(amb)} ambience + {len(hits)} hits")
    if standins: print(f"STAND-IN pictures ({len(standins)}): {' '.join(standins)}")


if __name__ == "__main__":
    main()
