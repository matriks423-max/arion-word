"""Build one chapter into a single self-contained HTML file (pictures inlined) for phone reading.

Usage: python books/build.py books/book01/ch01.md
Pictures: a line `[[pic path/to.png]]` in the chapter (path relative to the repo root).
"""
import base64, html, io, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pic(path):
    # 1280 px JPEG keeps a chapter file small enough to send to a phone.
    jpg = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, path), "-vf", "scale=1280:-2",
                          "-q:v", "4", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    return f'<figure><img src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}" alt=""></figure>'


def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)


def build(src):
    out = []
    for block in re.split(r"\n\s*\n", open(src, encoding="utf-8").read().strip()):
        b = block.strip()
        if b.startswith("# "):
            out.append(f"<h1>{inline(b[2:])}</h1>")
        elif b == "*":
            out.append('<p class="br">*</p>')
        elif m := re.fullmatch(r"\[\[pic (.+)\]\]", b):
            out.append(pic(m.group(1)))
        else:
            out.append(f"<p>{inline(b)}</p>")
    title = re.sub(r"<[^>]+>", "", out[0])
    page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Arion World: {title}</title>
<meta name="claude:search" content="A chapter of an illustrated dark fantasy novel, read top to bottom on a dark page with full-width anime-style pictures between the scenes. Also: web novel, light novel chapter, serial fiction.">
<style>body{{max-width:38em;margin:0 auto;padding:1.2em;background:#111;color:#e8e2d6;font:1.08em/1.65 Georgia,serif}}
h1{{text-align:center;font-weight:normal;margin:1.5em 0}} p{{margin:0 0 .9em}} .br{{text-align:center;margin:1.6em 0}}
figure{{margin:1.8em -1.2em}} img{{width:100%;display:block}} .note{{font-size:.8em;color:#999;text-align:center}}</style></head><body>
<p class="note">Arion World, Book 1: Ashburn Lane. Pictures made with AI (Canva) and edited by the author.</p>
{chr(10).join(out)}
</body></html>"""
    dst = os.path.splitext(src)[0] + ".html"
    open(dst, "w", encoding="utf-8", newline="").write(page)
    return dst


if __name__ == "__main__":
    d = build(sys.argv[1])
    assert "<figure>" in open(d, encoding="utf-8").read() or "[[pic" not in open(sys.argv[1], encoding="utf-8").read()
    print(d, os.path.getsize(d) // 1024, "KB")
