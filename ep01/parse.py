"""Parse ep01/script.md into shots.json and voice/lines.json (Kokoro input)."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = {  # who: (kokoro voice, speed, lang)
    "NARR": ("bm_george", 0.92, "en-gb"), "KAIRO": ("am_michael", 0.95, "en-us"),
    "REN": ("am_puck", 1.0, "en-us"), "VOICE": ("bm_lewis", 0.82, "en-gb"),
    "SERIN": ("bf_isabella", 0.95, "en-gb"), "HEDDA": ("bf_emma", 0.95, "en-gb"),
    "TAV": ("bf_alice", 0.95, "en-gb"),
}
SAY = [(r"\bKairo\b", "Kai-ro"), (r"\bAlda\b", "Al-da"), (r"\bCaelum\b", "Kay-lum")]  # Kokoro pronunciation


def parse(text):
    shots, part = [], ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("## "):
            part = line[3:]
        elif line.startswith("@"):
            head = line[1:].split()
            kv = dict(t.split("=", 1) for t in head[1:] if "=" in t)
            shots.append({"id": head[0], "part": part, "place": kv.get("place", ""),
                          "chars": [c for c in kv.get("chars", "").split(",") if c],
                          "move": kv.get("move", "in"), "sfx": [s for s in kv.get("sfx", "").split(",") if s],
                          "clip": "clip" in head[1:], "prompt": "", "lines": []})
        elif shots and line.startswith("> "):
            shots[-1]["prompt"] = line[2:]
        elif shots and re.match(r"^[A-Z]+: ", line):
            who, said = line.split(": ", 1)
            assert who in VOICES, f"unknown speaker {who} in {shots[-1]['id']}"
            note = " ".join(re.findall(r"\(([^)]*)\)", said))
            said = re.sub(r"\([^)]*\)\s*", "", said).strip()
            shots[-1]["lines"].append({"id": f"{shots[-1]['id']}_{len(shots[-1]['lines']) + 1}",
                                       "who": who, "text": said, "note": note})
    return shots


def main():
    shots = parse(open(os.path.join(HERE, "script.md"), encoding="utf-8").read())
    ids = [s["id"] for s in shots]
    assert len(ids) == len(set(ids)), "duplicate shot id"
    json.dump(shots, open(os.path.join(HERE, "shots.json"), "w", encoding="utf-8"), indent=1)
    lines = []
    for s in shots:
        for l in s["lines"]:
            v, sp, lang = VOICES[l["who"]]
            t = l["text"]
            for a, b in SAY:
                t = re.sub(a, b, t)
            if "whisper" in l["note"] or "quietly" in l["note"]:
                sp = round(sp * 0.94, 2)
            lines.append({"id": l["id"], "text": t, "voice": v, "speed": sp, "lang": lang, "note": l["note"]})
    os.makedirs(os.path.join(HERE, "voice"), exist_ok=True)
    json.dump(lines, open(os.path.join(HERE, "voice/lines.json"), "w", encoding="utf-8"), indent=1)
    words = sum(len(l["text"].split()) for l in lines)
    print(f"{len(shots)} shots, {len(lines)} lines, {words} words, {sum(s['clip'] for s in shots)} clips")


if __name__ == "__main__":
    main()
