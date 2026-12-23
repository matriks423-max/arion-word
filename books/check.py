"""Release check: run before any upload. python books/check.py [books/book0X ...]   (default: every book with a book.json)
Fails when a book does not say "Arion World Book N: Title" everywhere, or a file is older than its source.
The cover TEXT is drawn from meta.py, so this checks the ebook cover is not the bare art and nothing is stale;
whether each picture fits the story still needs eyes (plates-check.md)."""
import glob, os, re, sys, zipfile

import fitz
from PIL import Image, ImageChops

from meta import ROOT, meta, reading_order


def check(book):
    M, bad = meta(book), []
    p = lambda *a: os.path.join(book, *a)
    norm = lambda s: re.sub(r"\s+", " ", s).lower()
    def need(ok, msg):
        if not ok:
            bad.append(msg)

    L = open(p("print", "listing.md"), encoding="utf-8").read()
    need(f'- **Title:** {M["full"]}\n' in L, "listing.md title is not: " + M["full"])
    need(f'- **Series:** Arion World, number {M["number"]}\n' in L, "listing.md series line")

    with zipfile.ZipFile(p("ebook", M["slug"] + ".epub")) as z:
        need(f'<dc:title>{M["full"]}</dc:title>' in z.read("OEBPS/content.opf").decode(), "epub title")
        names = z.namelist()
        need("OEBPS/order.xhtml" in names and all(t in z.read("OEBPS/order.xhtml").decode() for t in reading_order()), "epub reading order")
        n_pics = sum("/img/" in n for n in names) - 1

    pdf = fitz.open(p("print", "interior.pdf"))
    front = norm(" ".join(pdf[i].get_text() for i in range(4)))
    need(norm(M["label"]) in front, "print title page lacks " + M["label"])
    need(all(norm(t) in front for t in reading_order()), "print reading order")
    m = re.search(r"\*\*Pages:\*\* (\d+)", L)
    need(m and int(m[1]) == len(pdf), f"listing pages {m and m[1]} != pdf {len(pdf)}")

    # the ebook cover must be the art PLUS the title block: clearly different in the top third, same below it
    art = Image.open(p("print", "cover-front.png")).convert("L").resize((400, 600))
    cov = Image.open(p("ebook", "cover.jpg")).convert("L").resize((400, 600))
    diff = ImageChops.difference(art, cov)
    ink = lambda box: sum(diff.crop(box).histogram()[60:])
    need(ink((0, 0, 400, 200)) > 1000, "ebook cover has no title text on it")
    need(ink((0, 210, 400, 600)) < 200, "ebook cover does not match cover-front.png")

    used = []
    for c in sorted(glob.glob(p("ch[0-9][0-9].md"))):
        t = open(c, encoding="utf-8").read()
        used += re.findall(r"\[\[plate (.+?)\]\]", t)
        used.append(f'{os.path.relpath(book, os.path.dirname(ROOT))}/plates/{os.path.basename(c)[:-3]}.png'.replace("\\", "/"))
    for u in used:
        need(os.path.exists(os.path.join(os.path.dirname(ROOT), u)), "missing plate " + u)
    need(n_pics == len(used), f"epub has {n_pics} plates, chapters use {len(used)}")

    src = glob.glob(p("ch*.md")) + glob.glob(p("plates", "*.png")) + [p("book.json"), os.path.join(ROOT, "meta.py")]
    newest = max(map(os.path.getmtime, src))
    for f in (p("print", "interior.pdf"), p("print", "interior-upload.pdf"), p("print", "cover.pdf"), p("ebook", M["slug"] + ".epub"), p("ebook", "cover.jpg")):
        need(os.path.getmtime(f) >= newest, "stale, rebuild: " + f)
    need(os.path.getmtime(p("print", "cover.pdf")) >= os.path.getmtime(p("print", "cover-front.png")), "stale, rebuild: cover.pdf")

    print(("FAIL " if bad else "PASS ") + M["full"], *bad, sep="\n  ")
    return not bad


if __name__ == "__main__":
    books = sys.argv[1:] or sorted(os.path.dirname(p) for p in glob.glob(os.path.join(ROOT, "book[0-9][0-9]", "book.json")))
    sys.exit(0 if all([check(b) for b in books]) else 1)
