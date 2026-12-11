"""Make vertical YouTube Shorts (1080x1920, <60 s) from the finished episode.

Usage: python shorts.py            (reads out/ep01.mp4 + out/ep01.srt, writes out/shorts/short1..3.mp4)
Each short = one continuous stretch of the episode (no new story, rule A0), blurred fill
background, the 16:9 picture in the middle, big burned-in captions, a hook line for the
first 3 s and a 3 s end card "Full episode on the channel".
"""
import os, re, subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "out", "shorts")
SRC = os.path.join(ROOT, "out", "ep01.mp4")
SRT = os.path.join(ROOT, "out", "ep01.srt")
END = 3.0  # end card seconds

# (name, hook text, first line starts with, last line starts with)
SHORTS = [
    ("short1", "OBJECTS REMEMBER.\nHE CAN FEEL IT.", "The Guild calls it Echo Sight", "It is like standing in two places"),
    ("short2", "HIS HAND JUST\nCAUGHT FIRE", "Kairo. The candle.", "If I told you, you would stop"),
    ("short3", "WHAT IS BEHIND\nTHE WALL?", "The wall again.", "I know. Wake up now."),
]


def ts(s):
    h, m, rest = s.split(":")
    sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def srt():
    out = []
    for b in open(SRT, encoding="utf-8").read().strip().split("\n\n"):
        l = b.split("\n")
        a, z = l[1].split(" --> ")
        out.append((ts(a), ts(z), " ".join(l[2:])))
    return out


def at(t):
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,8,70,70,1250,1
Style: Hook,Arial Black,78,&H0035D4FF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,7,3,8,60,60,300,1
Style: Card,Arial Black,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&HB0000000,0,0,0,0,100,100,0,0,3,24,0,8,80,80,1260,1
Style: Brand,Arial Black,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,2,0,1,4,1,2,60,60,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def make(name, hook, first, last, subs):
    i = next(k for k, s in enumerate(subs) if s[2].startswith(first))
    j = next(k for k, s in enumerate(subs) if k >= i and s[2].startswith(last))
    t0, t1 = subs[i][0] - 0.4, subs[j][1] + 0.6
    dur = t1 - t0
    assert dur + END < 60, f"{name} too long: {dur + END:.1f}s"
    ev = [f"Dialogue: 1,{at(0)},{at(3)},Hook,,0,0,0,,{hook.replace(chr(10), '\\N')}",
          f"Dialogue: 0,{at(0)},{at(dur)},Brand,,0,0,0,,ARION WORLD"]
    for a, z, txt in subs[i:j + 1]:
        ev.append(f"Dialogue: 0,{at(a - t0)},{at(z - t0)},Cap,,0,0,0,,{txt}")
    ev.append(f"Dialogue: 2,{at(dur)},{at(dur + END)},Card,,0,0,0,,Full episode\\Non the channel")
    open(os.path.join(OUT, name + ".ass"), "w", encoding="utf-8", newline="\n").write(HEAD + "\n".join(ev) + "\n")
    vf = ("[0:v]split[a][b];"
          "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.18[bg];"
          "[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2-120,"
          f"tpad=stop_mode=clone:stop_duration={END},ass={name}.ass[v];"
          f"[0:a]apad=pad_dur={END},afade=t=out:st={dur - 0.5}:d={END + 0.5}[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
                    "-filter_complex", vf, "-map", "[v]", "-map", "[a]", "-t", f"{dur + END:.3f}",
                    "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", name + ".mp4"],
                   cwd=OUT, check=True)
    print(f"{name}: {t0:.1f}-{t1:.1f}s in episode, {dur + END:.1f}s long")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    subs = srt()
    for s in SHORTS:
        make(*s, subs)
