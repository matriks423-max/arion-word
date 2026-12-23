"""One source for how every Arion World book is named (owner 2026-12-23: the title must say the series and number,
so readers see at once what to read and in what order). Cover, spine, title page, epub, listing all use this.
KDP rule: the title on the form must match the cover word for word."""
import glob, json, os

SERIES, PEN = "Arion World", "A. R. Linden"
ROOT = os.path.dirname(os.path.abspath(__file__))


def roman(n):
    """Owner 2026-12-23: Roman numerals on covers and titles. book.json and Amazon's series number stay 1, 2, 3."""
    out = ""
    for v, r in ((50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        out += r * (n // v)
        n %= v
    return out


assert [roman(n) for n in (1, 2, 4, 9, 14, 48)] == ["I", "II", "IV", "IX", "XIV", "XLVIII"]


def meta(book_dir):
    """<book>/book.json: title, number, slug. Adds label "Arion World Book I" and full "Arion World Book I: Ashburn Lane"."""
    m = json.load(open(os.path.join(book_dir, "book.json"), encoding="utf-8"))
    m["label"] = f'{SERIES} Book {roman(m["number"])}'
    m["full"] = f'{m["label"]}: {m["title"]}'
    return m


def reading_order():
    """Full titles of all books that exist, in reading order (printed at the front of every book)."""
    ms = [meta(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "book*", "book.json"))]
    return [m["full"] for m in sorted(ms, key=lambda m: m["number"])]
