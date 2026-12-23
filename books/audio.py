"""Narrate one chapter to an MP3 audiobook with Kokoro (offline). Run in the lemo-opuscar WSL venv:
  python books/audio.py books/book01/ch01.md
Writes <chapter>.mp3 next to the chapter (mono 64 kbit/s, -16 LUFS, the usual audiobook level).
"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from meta import meta

LIB = "/mnt/c/Users/Toms/Projects/arion-video/lemo-opuscar"
NARR = {"voice": "bm_george", "speed": 0.95, "lang": "en-gb"}
SAY = [(r"\bKairo\b", "Kai-ro"), (r"\bAlda\b", "Al-da"), (r"\bCaelum\b", "Kay-lum")]  # same fixes as ep01/parse.py
GAP, BREAK = 0.45, 1.6  # seconds of silence after a paragraph / at a scene break


def blocks(src):
    for b in re.split(r"\n\s*\n", open(src, encoding="utf-8").read().strip()):
        b = b.strip()
        if b.startswith("[["):
            continue
        if b == "*":
            yield None
            continue
        b = re.sub(r"^# ", "", b).replace("*", "")
        for pat, rep in SAY:
            b = re.sub(pat, rep, b)
        yield b


def main(src):
    work = os.path.splitext(src)[0] + "-audio"
    lines, order = [], []
    M = meta(os.path.dirname(os.path.abspath(src)))
    intro = f'Arion World, Book {M["number"]}. {M["title"]}.'  # plain number: a voice reads "Book I" as "Book eye"
    for i, b in enumerate([intro] + list(blocks(src))):
        if b is None:
            order.append(None)
            continue
        lines.append({"id": f"p{i:04d}", "text": b, **NARR})
        order.append(lines[-1]["id"])
    os.makedirs(work, exist_ok=True)
    json.dump(lines, open(os.path.join(work, "lines.json"), "w", encoding="utf-8"), indent=0)
    # Kokoro runs one CPU thread-ish per process: 4 processes on disjoint chunks, skipping lines already made.
    todo = [L for L in lines if not os.path.exists(os.path.join(work, L["id"] + ".wav"))]
    procs = []
    for n in range(4):
        chunk = todo[n::4]
        if chunk:
            f = os.path.join(work, f"todo{n}.json")
            json.dump(chunk, open(f, "w", encoding="utf-8"))
            procs.append(subprocess.Popen([sys.executable, os.path.join(LIB, "core/tts/tts.py"), f, work],
                                          stdout=subprocess.DEVNULL))
    if any(p.wait() for p in procs):
        sys.exit("tts.py failed in one of the workers")
    missing = [L["id"] for L in lines if not os.path.exists(os.path.join(work, L["id"] + ".wav"))]
    assert not missing, missing
    parts, sr = [], 24000
    for i, pid in enumerate(order):
        if pid is None:
            parts.append(np.zeros(int(BREAK * sr), np.float32))
            continue
        a, sr = sf.read(os.path.join(work, pid + ".wav"), dtype="float32")
        parts += [a, np.zeros(int((1.2 if i == 0 else GAP) * sr), np.float32)]
    wav = os.path.join(work, "all.wav")
    sf.write(wav, np.concatenate(parts), sr)
    mp3 = os.path.splitext(src)[0] + ".mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100",
                    "-ac", "1", "-b:a", "64k", mp3], check=True)
    print(mp3, round(sum(len(p) for p in parts) / sr / 60, 1), "min")


if __name__ == "__main__":
    main(sys.argv[1])
