"""A/B voice sample (owner 12-10: 'sounds a bit like a robot'). Same cast, three ways, joined into one mp3:
  A = now (multilingual_v2, stability .7, style 0)   B = v2 looser (stability .35, style .35, line-context)
  C = eleven_v3 with emotion tags                     D = eleven_v4 with emotion tags
Out: voice/sample/ab.mp3 (A lines, beep, B lines, beep, C lines, beep, D lines)."""
import json, os, subprocess, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
V = json.load(open(os.path.join(ROOT, "../../canon/voices.json")))
KEY = open(os.path.expanduser("~/.arionro/elevenlabs.key")).read().strip()
OUT = os.path.join(ROOT, "sample/ab"); os.makedirs(OUT, exist_ok=True)
# (who, text, tag for v3/v4, previous line for context)
LINES = [
    ("NARR", "Kairo Voss has drawn places he has never been since he was twelve. He never remembers drawing them.", "[softly]", ""),
    ("KAIRO", "You. You always come when it gets bad. Is it bad tonight?", "[scared]", "Not keeping out, Kairo. Keeping in."),
    ("REN", "You look terrible, by the way. Worse than usual. And usual is quite bad.", "[teasing]", ""),
    ("KAIRO", "Safe? They wrote me down as dangerous. I count my breaths so I don't scare people.", "[angry, close to tears]", "If I told you, you would stop being safe."),
    ("VOICE", "I know. I am sorry. I am more sorry than you can carry.", "[gently]", "Nothing about this is safe."),
]


def tts(who, body):
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{V['cast'][who]['voice_id']}?output_format=mp3_44100_128",
                                 data=json.dumps(body).encode(), headers={"xi-api-key": KEY, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            d = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{body['model_id']} HTTP {e.code}: {e.read()[:300]}")
    if not d: raise RuntimeError(f"{body['model_id']} empty audio")
    return d


def main():
    loose = dict(V["settings"], stability=.35, style=.35)
    ways = {
        "A": lambda w, t, g, p: {"text": t, "model_id": "eleven_multilingual_v2", "voice_settings": V["settings"]},
        "B": lambda w, t, g, p: {"text": t, "model_id": "eleven_multilingual_v2", "voice_settings": loose, "previous_text": p or None},
        "C": lambda w, t, g, p: {"text": f"{g} {t}", "model_id": "eleven_v3", "voice_settings": {"stability": .5}},
        "D": lambda w, t, g, p: {"text": f"{g} {t}", "model_id": "eleven_v4", "voice_settings": {"stability": .5}},
    }
    files = []
    beep = os.path.join(OUT, "beep.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=880:d=0.25", "-af", "volume=0.2,apad=pad_dur=0.8", beep], check=True)
    gap = os.path.join(OUT, "gap.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "0.6", gap], check=True)
    for k, f in ways.items():
        for i, (w, t, g, p) in enumerate(LINES):
            body = {a: b for a, b in f(w, t, g, p).items() if b is not None}
            try:
                d = tts(w, body)
            except RuntimeError as e:
                print("SKIP", k, e); break
            fn = os.path.join(OUT, f"{k}{i}.mp3"); open(fn, "wb").write(d); files += [fn, gap]
            print(k, i, w, len(d))
        files.append(beep)
    lst = os.path.join(OUT, "list.txt")
    open(lst, "w").write("".join(f"file '{x.replace(os.sep, '/')}'\n" for x in files))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-ac", "1", "-ar", "44100",
                    "-b:a", "128k", os.path.join(ROOT, "sample/ab.mp3")], check=True)


if __name__ == "__main__":
    main()
