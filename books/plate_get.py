"""Save one Canva export as a book plate: color copy for the phone pages, greyscale for print.

usage: python books/plate_get.py <book dir> <name> <export url | local png>
writes <book>/plates/color/<name>.png and <book>/plates/<name>.png (1600 wide, 300 dpi, greyscale)
"""
import io
import os
import sys
import urllib.request

from PIL import Image, ImageOps

book, name, src = sys.argv[1:4]
data = urllib.request.urlopen(src, timeout=60).read() if src.startswith("http") else open(src, "rb").read()
im = Image.open(io.BytesIO(data)).convert("RGB")
os.makedirs(os.path.join(book, "plates", "color"), exist_ok=True)
im.save(os.path.join(book, "plates", "color", name + ".png"))
g = ImageOps.autocontrast(im.convert("L"), cutoff=0.3)
g = g.resize((1600, round(1600 * g.height / g.width)), Image.LANCZOS)
g.save(os.path.join(book, "plates", name + ".png"), dpi=(300, 300))
print(name, im.size, "->", g.size)
