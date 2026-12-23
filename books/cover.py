"""Build the KDP hardcover (case laminate) cover.pdf from one front picture.

usage: python books/cover.py books/book01 <front.png> <pages>
Layout left to right: wrap | back | spine | front | wrap; wrap also top + bottom.
Numbers from books/book01/print/kdp-hardcover-cover-spec.md (cream paper).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, JpegImagePlugin  # Jpeg: PDF saving needs it loaded
from meta import PEN, meta

DPI = 300
WRAP, PANEL_W, PANEL_H, HINGE, SAFE = 0.591, 5.697, 8.736, 0.394, 0.125
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(ROOT, "fonts", "EBGaramond.ttf")
FONT_I = os.path.join(ROOT, "fonts", "EBGaramond-Italic.ttf")
INK = (236, 228, 212)       # warm paper white
DARK = (18, 20, 24)

px = lambda inch: round(inch * DPI)
font = lambda size, italic=False: ImageFont.truetype(FONT_I if italic else FONT, size)


def text_w(draw, text, f, track):
    return sum(draw.textlength(c, font=f) for c in text) + track * (len(text) - 1)


def wrap(draw, text, f, width):
    lines, cur = [], ""
    for word in text.split():
        t = (cur + " " + word).strip()
        if cur and draw.textlength(t, font=f) > width:
            lines.append(cur); cur = word
        else:
            cur = t
    return lines + [cur]


def spaced(draw, xy, text, f, fill, track, anchor_center=True):
    """Draw letter-spaced text centred on xy[0]."""
    widths = [draw.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x = xy[0] - total / 2 if anchor_center else xy[0]
    for c, w in zip(text, widths):
        draw.text((x, xy[1]), c, font=f, fill=fill)
        x += w + track


def front_text(d, M, x0, x1, top, k=1.0):
    """Title block in the sky, the same on every book: series + number, title, author. k scales it. Returns its bottom y."""
    def line(text, size, y, track):
        size, track = round(size * k), round(track * k)
        while text_w(d, text, font(size), track) > (x1 - x0) * 0.94:
            size -= 2
        spaced(d, ((x0 + x1) // 2, y), text, font(size), INK, track)
        return y + round(size * 1.25)
    y = line(M["label"].upper(), 104, top, 12)
    y = line(M["title"].upper(), 190, y + px(0.04 * k), 12)
    return line(PEN.upper(), 64, y + px(0.06 * k), 14)


def ebook_front(book):
    """Ebook cover: the front art, uncropped, with the same title block as the print book."""
    im = Image.open(os.path.join(book, "print", "cover-front.png")).convert("RGB")
    im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    y = front_text(ImageDraw.Draw(im), meta(book), 60, 1540, 90, k=0.95)
    assert y < im.height * 0.33, f"title block reaches the figure: {y}"
    return im


def build(book, front_png, pages):
    M = meta(book)
    T = M["title"].upper()
    spine = pages * 0.0025 + 0.189
    W, H = int((WRAP * 2 + PANEL_W * 2 + spine) * DPI), px(WRAP * 2 + PANEL_H)  # int: never wider than KDP's size
    back_x0, spine_x0 = px(WRAP), px(WRAP + PANEL_W)
    front_x0 = px(WRAP + PANEL_W + spine)
    top, bot = px(WRAP), px(WRAP + PANEL_H)

    art = Image.open(front_png).convert("RGB")
    # front art covers front panel + right wrap + top/bottom wrap (scale to height, trim sides evenly)
    fw, fh = W - front_x0, H
    s = max(fw / art.width, fh / art.height)
    big = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    ox = (big.width - fw) // 2
    cover = Image.new("RGB", (W, H), DARK)
    cover.paste(big.crop((ox, 0, ox + fw, fh)), (front_x0, 0))

    # back: same art, mirrored, blurred and darkened so the text reads
    bw = spine_x0
    back = big.crop((ox, 0, ox + fw, fh)).transpose(Image.FLIP_LEFT_RIGHT)
    back = back.resize((round(back.width * H / back.height), H)).crop((0, 0, bw, H))
    back = ImageEnhance.Brightness(back.filter(ImageFilter.GaussianBlur(18))).enhance(0.35)
    cover.paste(back, (0, 0))
    ImageDraw.Draw(cover).rectangle((spine_x0, 0, front_x0 - 1, H), fill=DARK)

    d = ImageDraw.Draw(cover)
    # front text: all in the sky above Kairo's head, inside the safe area (hinge side + outer SAFE kept clear)
    fx0, fx1 = front_x0 + px(HINGE), front_x0 + px(PANEL_W) - px(SAFE)
    y = front_text(d, M, fx0, fx1, top + px(0.4))
    assert y < px(3.2), f"front text reaches Kairo's head: {y}"

    # spine: title top-down, author at the foot (KDP spine reads top to bottom)
    sp = Image.new("RGB", (H, front_x0 - spine_x0), DARK)
    sd = ImageDraw.Draw(sp)
    mid = sp.height // 2 - 34
    spaced(sd, (top + px(0.4), mid), f'{M["label"].upper()}  ·  {T}', font(52), INK, 6, anchor_center=False)
    spaced(sd, (bot - px(2.0), mid), PEN.upper(), font(50), INK, 8, anchor_center=False)
    cover.paste(sp.rotate(-90, expand=True), (spine_x0, 0))

    # back text: blurb in the safe area, clear of the hinge and KDP's barcode box (bottom right)
    blurb = open(os.path.join(book, "print", "back-blurb.txt"), encoding="utf-8").read().split("\n\n")
    bx0, bx1 = back_x0 + px(SAFE + 0.3), spine_x0 - px(HINGE + 0.3)
    y = top + px(0.7)
    for i, para in enumerate(blurb):
        f = font(62 if i == 0 else 50, italic=(i == 0))
        for ln in wrap(d, para, f, bx1 - bx0):
            d.text((bx0, y), ln, font=f, fill=INK)
            y += round(f.size * 1.32)
        y += round(f.size * 0.7)
    d.text((bx0, bot - px(0.9)), "Cover and interior art made with AI.", font=font(34, True), fill=(170, 165, 155))
    assert y < bot - px(1.8), f"blurb runs into the barcode zone: {y}"

    out = os.path.join(book, "print", "cover.pdf")
    cover.save(out, resolution=DPI, quality=95)
    cover.save(os.path.join(book, "print", "cover-preview.png"))
    print(out, f"{W}x{H}px = {W/DPI:.3f}x{H/DPI:.3f} in, spine {spine:.3f} in")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], int(sys.argv[3]))
