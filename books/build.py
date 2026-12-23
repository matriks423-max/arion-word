"""Build chapters into self-contained HTML pages (pictures inlined) for phone reading.

Usage: python books/build.py books/book01/ch01.md [ch02.md ...]
  one chapter  -> <chapter>.html next to it
  several      -> index.html in the chapters' folder: the whole book so far, a chapter list at the top,
                  and an audio player under each chapter that has <chapter>.mp3 next to it (served beside the page).
Pictures: a line `[[pic path/to.png]]` or `[[plate path/to.png]]` in the chapter (path relative to the repo root).
"""
import base64, html, os, re, subprocess, sys
from meta import meta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOTE = "Pictures made with AI (Canva) and edited by the author. Audio read by an AI voice."


def pic(path):
    # 1280 px JPEG keeps a chapter small enough to send to a phone.
    jpg = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, path), "-vf", "scale=1280:-2",
                          "-q:v", "4", "-f", "mjpeg", "-"], capture_output=True, check=True).stdout
    return f'<figure><img src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}" alt=""></figure>'


def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)


def chapter(src, anchor=""):
    out, mp3 = [], os.path.splitext(os.path.basename(src))[0] + ".mp3"
    for block in re.split(r"\n\s*\n", open(src, encoding="utf-8").read().strip()):
        b = block.strip()
        if b.startswith("# "):
            out.append(f'<h1 id="{anchor}">{inline(b[2:])}</h1>' if anchor else f"<h1>{inline(b[2:])}</h1>")
            if anchor and os.path.exists(os.path.join(os.path.dirname(src), mp3)):
                out.append(f'<p class="note">Listen: <audio controls preload="none" src="{mp3}"></audio></p>')
        elif b == "*":
            out.append('<p class="br">*</p>')
        elif m := re.fullmatch(r"\[\[(?:pic|plate) (.+)\]\]", b):
            out.append(pic(m.group(1)))
        else:
            out.append(f"<p>{inline(b)}</p>")
    return re.sub(r"<[^>]+>", "", out[0]), out


def page(title, body, book):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>
<meta name="claude:search" content="Chapters of an illustrated dark fantasy novel, read top to bottom on a dark page with full-width anime-style pictures between the scenes, with an audio player to listen. Also: web novel, light novel, serial fiction, audiobook.">
<style>body{{max-width:38em;margin:0 auto;padding:1.2em;background:#111;color:#e8e2d6;font:1.08em/1.65 Georgia,serif}}
h1{{text-align:center;font-weight:normal;margin:2em 0 1em}} p{{margin:0 0 .9em}} .br{{text-align:center;margin:1.6em 0}}
figure{{margin:1.8em -1.2em}} img{{width:100%;display:block}} .note{{font-size:.8em;color:#999;text-align:center}}
audio{{width:100%;margin-top:.5em}} nav a{{display:block;color:#d9b36a;padding:.4em 0;min-height:44px}} hr{{border:0;border-top:1px solid #333;margin:3em 0}}</style></head><body>
<p class="note">{html.escape(book)}. {NOTE}</p>
{body}
</body></html>"""


def main(srcs):
    full = meta(os.path.dirname(os.path.abspath(srcs[0])))["full"]
    if len(srcs) == 1:
        t, out = chapter(srcs[0])
        dst = os.path.splitext(srcs[0])[0] + ".html"
        open(dst, "w", encoding="utf-8", newline="").write(page(full + ", " + t, "\n".join(out), full))
        return dst
    parts, nav = [], []
    for s in srcs:
        a = os.path.splitext(os.path.basename(s))[0]
        t, out = chapter(s, a)
        nav.append(f'<a href="#{a}">{html.escape(t)}</a>')
        parts.append("\n".join(out))
    body = "<h1>" + html.escape(full).replace(": ", "<br>", 1) + "</h1><nav>" + "".join(nav) + "</nav>" + "<hr>".join(parts)
    dst = os.path.join(os.path.dirname(srcs[0]), "index.html")
    open(dst, "w", encoding="utf-8", newline="").write(page(full, body, full))
    return dst


if __name__ == "__main__":
    d = main(sys.argv[1:])
    text = open(d, encoding="utf-8").read()
    assert text.count("<figure>") == sum(open(s, encoding="utf-8").read().count("\n[[p") for s in sys.argv[1:])
    print(d, os.path.getsize(d) // 1024, "KB")
