"""Episode voices with ElevenLabs (owner 2026-12-10). Cast + settings come ONLY from canon/voices.json.

usage: python el_voice.py [--only id,id] [--out DIR] [--force] [--dry]
Reads voice/lines.json (text) + shots.json (who), writes DIR/<id>.wav (24 kHz mono 16-bit, what render.py reads)
and DIR/dur.json. Key: ~/.arionro/elevenlabs.key. Starter plan = 40,000 characters a month: --dry prints the cost.
"""
import json, os, sys, time, wave, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.abspath(__file__))
VOICES = json.load(open(os.path.join(ROOT, "../canon/voices.json")))  # the one fixed cast for every episode


def tts(key, who, text):
    voice = VOICES["cast"][who]["voice_id"]
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}?output_format=pcm_24000",
        data=json.dumps({"text": text, "model_id": VOICES["model_id"], "voice_settings": VOICES["settings"]}).encode(),
        headers={"xi-api-key": key, "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            if not data:
                raise RuntimeError(f"empty audio for voice {voice}")
            return data
        except urllib.error.HTTPError as e:
            body = e.read()[:300]
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                print(f"  HTTP {e.code}, retry in {5 * 2 ** attempt}s: {body}"); time.sleep(5 * 2 ** attempt); continue
            raise RuntimeError(f"ElevenLabs HTTP {e.code} voice {voice}: {body}")


def main():
    a = sys.argv[1:]
    only = set(a[a.index("--only") + 1].split(",")) if "--only" in a else None
    out = os.path.join(ROOT, a[a.index("--out") + 1] if "--out" in a else "voice/out")
    who = {l["id"]: l["who"] for s in json.load(open(os.path.join(ROOT, "shots.json"))) for l in s["lines"]}
    lines = [l for l in json.load(open(os.path.join(ROOT, "voice/lines.json"))) if not only or l["id"] in only]
    todo = [l for l in lines if "--force" in a or not os.path.exists(os.path.join(out, l["id"] + ".el"))]
    print(f"{len(todo)} lines, {sum(len(l['text']) for l in todo)} characters")
    if "--dry" in a:
        return
    key = open(os.path.expanduser("~/.arionro/elevenlabs.key")).read().strip()
    os.makedirs(out, exist_ok=True)
    dp = os.path.join(out, "dur.json")
    dur = json.load(open(dp)) if os.path.exists(dp) else {}
    for l in todo:
        note = l.get("note", "").replace("to himself", "quietly").replace("to herself", "quietly").replace("a beat too late", "hesitates")
        text = f"[{note}] {l['text']}" if note and VOICES["model_id"].startswith("eleven_v3") else l["text"]  # v3 acts on [tags]
        pcm = tts(key, who[l["id"]], text)
        with wave.open(os.path.join(out, l["id"] + ".wav"), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm)
        open(os.path.join(out, l["id"] + ".el"), "w").close()  # marks an ElevenLabs take (resume safe)
        dur[l["id"]] = round(len(pcm) / 2 / 24000, 3)
        json.dump(dur, open(dp, "w"), indent=1)
        print(l["id"], who[l["id"]], dur[l["id"]], "s")


if __name__ == "__main__":
    main()
