"""Check every ElevenLabs take says its line and nothing else (v3 can read [tags] aloud or add words).
usage: python voice/stt_check.py   -> prints lines whose transcript differs by more than 2 words."""
import json, os, re, difflib, subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
KEY = open(os.path.expanduser("~/.arionro/elevenlabs.key")).read().strip()
words = lambda s: re.findall(r"[a-z']+", s.lower().replace("kai-ro", "kairo").replace("al-da", "alda").replace("kay-lum", "caelum"))
bad = 0
for l in json.load(open(os.path.join(ROOT, "voice/lines.json"))):
    r = subprocess.run(["curl", "-s", "-H", f"xi-api-key: {KEY}", "-F", "model_id=scribe_v1",
                        "-F", f"file=@{os.path.join(ROOT, 'voice/out', l['id'] + '.wav')}",
                        "https://api.elevenlabs.io/v1/speech-to-text"], capture_output=True, text=True)
    got = json.loads(r.stdout).get("text")
    if got is None:
        raise RuntimeError(f"{l['id']}: speech-to-text failed: {r.stdout[:200]}")
    a, b = words(l["text"]), words(got)
    diff = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b).get_opcodes() if op != "equal")
    if diff > 2:
        bad += 1; print(f"{l['id']} ({diff}): want: {l['text']}\n        got:  {got}")
print("lines off:", bad)
