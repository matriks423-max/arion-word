"""Build the KDP hardcover interior PDF (5.5 x 8.5 in, no bleed, fonts embedded).

Run in WSL (weasyprint needs Pango):  ~/print-venv/bin/python books/print.py books/book01  (title from <book>/book.json)
Reads ch*.md in order and writes <book>/print/interior.pdf, then prints the page count (the cover spine needs it).
Pictures: `[[plate path.png]]` lines become full-width grayscale plates; old `[[pic ...]]` colour lines are skipped.
"""
import glob, html, os, re, sys
from weasyprint import HTML
from meta import PEN, meta, reading_order

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "books", "fonts")
NUM = ("One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen "
       "Eighteen Nineteen Twenty Twenty-One Twenty-Two Twenty-Three Twenty-Four Twenty-Five Twenty-Six").split()

CSS = f"""
@font-face {{ font-family: Gar; src: url('file://{FONTS}/EBGaramond.ttf'); font-style: normal; }}
@font-face {{ font-family: Gar; src: url('file://{FONTS}/EBGaramond-Italic.ttf'); font-style: italic; }}
@page {{ size: 5.5in 8.5in; margin: 0.7in 0.55in 0.75in 0.55in;
  @bottom-center {{ content: counter(page); font: 9.5pt Gar; }} }}
@page :left {{ margin-left: 0.55in; margin-right: 0.75in; }}
@page :right {{ margin-left: 0.75in; margin-right: 0.55in; }}
@page front {{ @bottom-center {{ content: none; }} }}
@page opener {{ @bottom-center {{ content: none; }} }}
@page :blank {{ @bottom-center {{ content: none; }} }}
html {{ font: 11pt/1.42 Gar; hyphens: auto; }}
body {{ margin: 0; }}
.front {{ page: front; break-after: page; text-align: center; }}
.half {{ padding-top: 2.2in; font-size: 20pt; letter-spacing: .08em; }}
.title {{ padding-top: 1.6in; }}
.title .series {{ font-size: 11pt; letter-spacing: .25em; text-transform: uppercase; }}
.title .book {{ font-size: 26pt; margin: .25in 0; letter-spacing: .05em; }}
.order {{ padding-top: 2.6in; font-size: 11pt; line-height: 1.7; }}
.order p {{ text-align: center; text-indent: 0; }}
.order .h {{ letter-spacing: .2em; text-transform: uppercase; font-size: 9pt; margin-bottom: .8em; }}
.title .pen {{ font-size: 13pt; margin-top: 2.4in; letter-spacing: .15em; }}
.copy {{ padding-top: 3.6in; text-align: left; font-size: 8.5pt; line-height: 1.45; }}
.copy p {{ margin: 0 0 .7em; text-indent: 0; }}
.blank {{ page: front; break-after: page; }}
section {{ break-before: recto; }}
section h1 {{ page: opener; font-weight: normal; text-align: center; margin: 1.3in 0 .45in; }}
h1 .n {{ display: block; font-size: 10pt; letter-spacing: .3em; text-transform: uppercase; margin-bottom: .15in; }}
h1 .t {{ display: block; font-size: 19pt; font-style: italic; }}
p {{ margin: 0; text-align: justify; text-indent: 1.4em; orphans: 2; widows: 2; }}
h1 + p, .br + p, figure + p {{ text-indent: 0; }}
.br {{ text-align: center; margin: .9em 0; text-indent: 0; }}
figure {{ margin: 1em 0; text-align: center; break-inside: avoid; }}
figure img {{ width: 100%; }}
section h1 {{ margin-top: .6in; }}
.plate {{ margin: 0 0 .3in; }}
"""


def num(src):
    return int(os.path.basename(src)[2:4])  # ch13.md -> 13; Book Two goes on from Book One


def curly(t):
    # Opening quote at text start or after space/bracket/opening quote; every other mark closes.
    t = re.sub(r'(^|[\s(\[*‘])"', "\\1“", t)
    t = re.sub(r"(^|[\s(\[*“])'", "\\1‘", t)
    return t.replace('"', "”").replace("'", "’")


def inline(t):
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(curly(t), quote=False))


assert curly('"It\'s fine," he said. "\'Not yet,\' it said."') == "“It’s fine,” he said. “‘Not yet,’ it said.”"


def chapter(src):
    out, i = [], num(src) - 1
    for b in (x.strip() for x in re.split(r"\n\s*\n", open(src, encoding="utf-8").read().strip())):
        if b.startswith("# "):
            title = re.sub(r"^Chapter \d+:\s*", "", b[2:])
            out.append(f'<h1><span class="n">Chapter {NUM[i]}</span><span class="t">{inline(title)}</span></h1>')
            plate = os.path.join(os.path.dirname(os.path.abspath(src)), "plates", os.path.basename(src)[:-3] + ".png")
            if os.path.exists(plate):  # made by books/art.py from plates.txt
                out.append(f'<figure class="plate"><img src="file://{plate}"></figure>')
        elif b == "*":
            out.append('<p class="br">*</p>')
        elif m := re.fullmatch(r"\[\[plate (.+)\]\]", b):
            out.append(f'<figure><img src="file://{os.path.join(ROOT, m.group(1))}"></figure>')
        elif b.startswith("[[pic "):
            continue
        else:
            out.append(f"<p>{inline(b)}</p>")
    return "<section>" + "\n".join(out) + "</section>"


def front(m):
    order = "".join(f"<p>{html.escape(curly(t))}</p>" for t in reading_order())
    return f"""<div class="front half">{m["title"]}</div>
<div class="front order"><p class="h">Read in this order</p>{order}</div>
<div class="front title"><div class="series">{m["label"]}</div><div class="book">{m["title"]}</div>
<div class="pen">{PEN}</div></div>
<div class="front copy">
<p>Copyright &copy; 2026 {PEN}. All rights reserved.</p>
<p>No part of this book may be reproduced in any form without written permission from the author, except for brief quotations in a review.</p>
<p>This is a work of fiction. Names, characters, places and events are the product of the author's imagination. Any resemblance to real persons, living or dead, or to real events is coincidental.</p>
<p>This book was written with the help of AI tools and edited by the author. The illustrations were made with AI image tools and edited by the author.</p>
<p>{m.get("edition", "First edition")}, 2026.</p></div>"""


def main(book_dir):
    chs = sorted(glob.glob(os.path.join(book_dir, "ch[0-9][0-9].md")))
    M = meta(book_dir)
    body = front(M) + "".join(chapter(c) for c in chs)
    doc = f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{body}</body></html>'
    os.makedirs(os.path.join(book_dir, "print"), exist_ok=True)
    dst = os.path.join(book_dir, "print", "interior.pdf")
    pdf = HTML(string=doc, base_url=ROOT).render()
    if len(pdf.pages) % 2:  # KDP cover table wants an even count; one blank last page is allowed
        doc = doc.replace("</body>", '<div class="blank" style="break-before:page"></div></body>')
        pdf = HTML(string=doc, base_url=ROOT).render()
    pdf.write_pdf(dst)
    n = len(pdf.pages)
    assert n % 2 == 0, n
    assert n >= 75, f"KDP hardcover needs 75+ pages, got {n}"
    print(dst, n, "pages", len(chs), "chapters")


if __name__ == "__main__":
    main(sys.argv[1])
