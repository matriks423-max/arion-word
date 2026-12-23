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


def words(n):
    """Chapter number in words, 1 to 199 (the series counts chapters straight through all books)."""
    ones = ("", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen",
            "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen")
    tens = ("", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety")
    if n >= 100:
        return "One Hundred" + (" and " + words(n - 100) if n > 100 else "")
    return ones[n] if n < 20 else tens[n // 10] + ("-" + ones[n % 10] if n % 10 else "")


assert [words(n) for n in (1, 12, 20, 24, 36, 100, 165)] == ["One", "Twelve", "Twenty", "Twenty-Four", "Thirty-Six", "One Hundred", "One Hundred and Sixty-Five"]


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
