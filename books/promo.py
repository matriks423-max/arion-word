"""Promo pictures from the real Kindle covers (never cropped). usage: python books/promo.py -> books/promo/*.jpg"""
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from cover import INK, font, spaced, text_w

ROOT = os.path.dirname(os.path.abspath(__file__))
COVERS = [Image.open(os.path.join(ROOT, f"book0{n}", "ebook", "cover.jpg")).convert("RGB") for n in (1, 2, 3)]


def make(name, size, covers, cover_h, lines):
    """Blurred cover behind, whole covers in a row at the bottom, centred text lines (text, size, y) above."""
    W, H = size
    bg = COVERS[0].resize((W, W * 3 // 2)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    d = ImageDraw.Draw(bg)
    w, gap = cover_h * 2 // 3, 40
    total = w * len(covers) + gap * (len(covers) - 1)
    assert total <= W - 80, f"{name}: covers too wide"
    top = H - cover_h - 50
    for i, c in enumerate(covers):
        bg.paste(c.resize((w, cover_h), Image.LANCZOS), ((W - total) // 2 + i * (w + gap), top))
    for text, s, y in lines:
        assert text_w(d, text, font(s), 4) <= W - 80 and y + s * 1.25 <= top, f"{name}: text does not fit: {text}"
        spaced(d, (W // 2, y), text, font(s), INK, 4)
    bg.save(os.path.join(ROOT, "promo", name + ".jpg"), quality=90)


FREE = "BOOK I FREE ON KINDLE, 2 TO 6 JANUARY"
make("series-wide", (1600, 900), COVERS, 640, [("ARION WORLD", 90, 30), ("THREE DARK FANTASY NOVELS BY A. R. LINDEN", 40, 145)])
make("free-wide", (1600, 900), COVERS, 640, [("ARION WORLD", 90, 30), (FREE, 46, 143)])
make("free-tall", (1080, 1350), COVERS[:1], 1050, [("ARION WORLD", 100, 40), (FREE, 42, 180)])
