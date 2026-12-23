"""Build the Kindle ebook (EPUB 3) and the ebook cover JPG for KDP.

Run:  python books/epub.py books/book01
Writes <book>/ebook/<slug>.epub and <book>/ebook/cover.jpg.
Same text rules as print.py (curly quotes, *em*, `*` breaks, chapter plates); pictures go in as small JPEGs
because KDP charges a delivery fee per MB on 70% royalty.
"""
import glob, html, io, os, re, sys, uuid, zipfile
from datetime import date
from PIL import Image
from cover import ebook_front
from meta import PEN, SERIES, meta, reading_order

NUM = ("One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen "
       "Eighteen Nineteen Twenty Twenty-One Twenty-Two Twenty-Three Twenty-Four Twenty-Five Twenty-Six").split()
CSS = """body{font-family:serif;line-height:1.4;margin:0 .3em}
p{margin:0;text-indent:1.4em;text-align:justify}
h1{font-weight:normal;text-align:center;margin:2em 0 1em;page-break-before:always}
h1 .n{display:block;font-size:.7em;letter-spacing:.3em;text-transform:uppercase;margin-bottom:.4em}
h1 .t{display:block;font-style:italic}
h1+p,.br+p,figure+p,.noind{text-indent:0}
.br{text-align:center;margin:1em 0;text-indent:0}
figure{margin:1em 0;text-align:center}figure img{max-width:100%}
.c{text-align:center;text-indent:0}"""


def num(src):
    return int(os.path.basename(src)[2:4])  # ch13.md -> 13; Book Two goes on from Book One


def curly(t):
    t = re.sub(r'(^|[\s(\[*‘])"', "\\1“", t)
    t = re.sub(r"(^|[\s(\[*“])'", "\\1‘", t)
    return t.replace('"', "”").replace("'", "’")


def inline(t):
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(curly(t), quote=False))


def jpg(src, width, q=78):
    im = (src if isinstance(src, Image.Image) else Image.open(src)).convert("RGB")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q, optimize=True)
    return b.getvalue()


def xhtml(title, body):
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
            f'xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en"><head><meta charset="utf-8"/>'
            f'<title>{html.escape(title)}</title><link rel="stylesheet" href="style.css"/></head><body>{body}</body></html>')


def chapter(src, images):
    out, title, i = [], "", num(src) - 1
    d = os.path.dirname(os.path.abspath(src))
    for b in (x.strip() for x in re.split(r"\n\s*\n", open(src, encoding="utf-8").read().strip())):
        if b.startswith("# "):
            title = re.sub(r"^Chapter \d+:\s*", "", b[2:])
            out.append(f'<h1><span class="n">Chapter {NUM[i]}</span><span class="t">{inline(title)}</span></h1>')
            plate = os.path.join(d, "plates", os.path.basename(src)[:-3] + ".png")
            if os.path.exists(plate):
                name = f"img/plate{i + 1:02d}.jpg"
                images[name] = jpg(plate, 1000)
                out.append(f'<figure><img src="{name}" alt="Chapter {i + 1} illustration"/></figure>')
        elif b == "*":
            out.append('<p class="br">*</p>')
        elif m := re.fullmatch(r"\[\[plate (.+)\]\]", b):
            name = f"img/{os.path.basename(m.group(1))[:-4]}.jpg"
            images[name] = jpg(os.path.join(os.path.dirname(os.path.dirname(d)), m.group(1)), 1000)
            out.append(f'<figure><img src="{name}" alt="Illustration"/></figure>')
        elif b.startswith("[[pic "):
            continue
        else:
            out.append(f"<p>{inline(b)}</p>")
    return title, "\n".join(out)


def main(book_dir):
    chs = sorted(glob.glob(os.path.join(book_dir, "ch[0-9][0-9].md")))
    M = meta(book_dir)
    TITLE = M["title"]
    dst = os.path.join(book_dir, "ebook")
    os.makedirs(dst, exist_ok=True)
    front = ebook_front(book_dir)  # the art WITH title, series + number and author (was the bare art: owner bug 12-23)
    cover = jpg(front, 1600, 90)
    open(os.path.join(dst, "cover.jpg"), "wb").write(cover)  # separate KDP ebook cover upload

    order = "".join(f'<p class="c">{html.escape(curly(t))}</p>' for t in reading_order())
    images = {"img/cover.jpg": jpg(front, 1000, 80)}
    pages = [("cover.xhtml", "Cover", '<div class="c"><img src="img/cover.jpg" alt="Cover"/></div>'),
             ("title.xhtml", "Title Page",
              f'<p class="c" style="margin-top:3em;letter-spacing:.25em">{M["label"].upper()}</p><h1 style="page-break-before:auto">'
              f'<span class="t">{TITLE}</span></h1><p class="c" style="margin-top:3em">{PEN}</p>'),
             ("order.xhtml", "Reading order", f'<p class="c" style="margin-top:3em">Read in this order</p><p class="noind">&#160;</p>{order}'),
             ("copyright.xhtml", "Copyright",
              f'<p class="noind">Copyright &#169; 2026 {PEN}. All rights reserved.</p><p class="noind">&#160;</p>'
              '<p class="noind">No part of this book may be reproduced in any form without written permission from the author, except for brief quotations in a review.</p><p class="noind">&#160;</p>'
              "<p class=\"noind\">This is a work of fiction. Names, characters, places and events are the product of the author's imagination. Any resemblance to real persons, living or dead, or to real events is coincidental.</p><p class=\"noind\">&#160;</p>"
              '<p class="noind">This book was written with the help of AI tools and edited by the author. The illustrations were made with AI image tools and edited by the author.</p>')]
    toc = []
    for c in chs:
        t, body = chapter(c, images)
        f, n = f"ch{num(c):02d}.xhtml", NUM[num(c) - 1]
        pages.append((f, f"Chapter {n}: {t}", body))
        toc.append((f, f"Chapter {n}: {t}"))

    nav = xhtml("Contents", '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>' +
                "".join(f'<li><a href="{f}">{html.escape(t)}</a></li>' for f, t in toc) + "</ol></nav>"
                '<nav epub:type="landmarks" hidden=""><ol><li><a epub:type="cover" href="cover.xhtml">Cover</a></li>'
                f'<li><a epub:type="toc" href="nav.xhtml">Contents</a></li><li><a epub:type="bodymatter" href="{toc[0][0]}">Start</a></li></ol></nav>')
    uid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, f"arion-world/{M['slug']}/ebook"))
    manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                '<item id="css" href="style.css" media-type="text/css"/>']
    manifest += [f'<item id="p{n}" href="{f}" media-type="application/xhtml+xml"/>' for n, (f, _, _) in enumerate(pages)]
    manifest += [f'<item id="i{n}" href="{k}" media-type="image/jpeg"{" properties=\"cover-image\"" if k == "img/cover.jpg" else ""}/>'
                 for n, k in enumerate(images)]
    spine = "".join(f'<itemref idref="p{n}"/>' for n in range(len(pages)))
    opf = f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid" xml:lang="en">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">{uid}</dc:identifier>
<dc:title>{html.escape(M["full"])}</dc:title><meta property="belongs-to-collection" id="series">{SERIES}</meta><meta refines="#series" property="collection-type">series</meta><meta refines="#series" property="group-position">{M["number"]}</meta><dc:creator>{PEN}</dc:creator><dc:language>en</dc:language>
<meta property="dcterms:modified">{date.today()}T00:00:00Z</meta><meta name="cover" content="i0"/></metadata>
<manifest>{"".join(manifest)}</manifest><spine>{spine}</spine></package>"""

    out = os.path.join(dst, M["slug"] + ".epub")
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)  # must be first, stored
        z.writestr("META-INF/container.xml", '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                   '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',
                   compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS, compress_type=zipfile.ZIP_DEFLATED)
        for f, t, body in pages:
            z.writestr(f"OEBPS/{f}", xhtml(t, body), compress_type=zipfile.ZIP_DEFLATED)
        for k, data in images.items():
            z.writestr(f"OEBPS/{k}", data, compress_type=zipfile.ZIP_STORED)

    # self-check: every xhtml parses, chapter count right
    import xml.dom.minidom as md
    with zipfile.ZipFile(out) as z:
        assert z.namelist()[0] == "mimetype"
        for n in z.namelist():
            if n.endswith((".xhtml", ".opf")):
                md.parseString(z.read(n))
    assert len(toc) == len(chs) == 12, len(toc)  # both books have twelve chapters
    print(out, round(os.path.getsize(out) / 1e6, 2), "MB,", len(toc), "chapters,", len(images), "images")


if __name__ == "__main__":
    main(sys.argv[1])
