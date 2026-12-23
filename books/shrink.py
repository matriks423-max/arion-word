"""Make print/interior-upload.pdf: same pages, pictures as JPEG, so it fits the 10 MB browser upload limit.
  python books/shrink.py books/book02"""
import io, os, sys

import fitz
from PIL import Image

src = os.path.join(sys.argv[1], "print", "interior.pdf")
dst = src.replace("interior.pdf", "interior-upload.pdf")
d = fitz.open(src)
for x in {i[0] for p in d for i in p.get_images()}:
    pix = fitz.Pixmap(d, x)
    assert pix.n == 1, f"image {x} is not plain greyscale"
    b = io.BytesIO()
    Image.frombytes("L", (pix.width, pix.height), pix.samples).save(b, "JPEG", quality=90)
    d.update_stream(x, b.getvalue(), compress=False)
    d.xref_set_key(x, "Filter", "/DCTDecode")
    d.xref_set_key(x, "DecodeParms", "null")
d.save(dst, garbage=3, deflate=True)
a, b = fitz.open(src), fitz.open(dst)
assert len(a) == len(b) and all(p.get_text() == q.get_text() for p, q in zip(a, b))
mb = os.path.getsize(dst) / 1e6
assert mb < 10, f"still {mb:.1f} MB"
print(dst, len(b), "pages", round(mb, 1), "MB")
