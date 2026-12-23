"""Insert [[plate]] lines for the extra (-b/-c) plates after a given line of each chapter.
Run once: python books/book03/plates_insert.py  (skips a plate already in the text)."""
import os

D = os.path.dirname(os.path.abspath(__file__))
# chapter, plate, insert after this 1-based line (end of the paragraph that shows the scene)
SPOTS = [
    (25, "b", 249), (25, "c", 287),
    (26, "b", 55), (26, "c", 177),
    (27, "b", 125), (27, "c", 139),
    (28, "b", 41), (28, "c", 165),
    (29, "b", 85), (29, "c", 145),
    (30, "b", 113), (30, "c", 141),
    (31, "b", 51), (31, "c", 109),
    (32, "b", 59), (32, "c", 163),
    (33, "b", 107), (33, "c", 187),
    (34, "b", 69), (34, "c", 151),
    (35, "b", 71), (35, "c", 113),
    (36, "b", 121), (36, "c", 187),
]

for ch in sorted({c for c, _, _ in SPOTS}):
    path = os.path.join(D, f"ch{ch}.md")
    lines = open(path, encoding="utf-8").read().split("\n")
    # bottom-up so earlier line numbers stay valid
    for c, p, after in sorted((s for s in SPOTS if s[0] == ch), key=lambda s: -s[2]):
        png = f"books/book03/plates/ch{c}-{p}.png"
        assert os.path.exists(os.path.join(D, "plates", f"ch{c}-{p}.png")), png
        tag = f"[[plate {png}]]"
        if tag in lines:
            continue
        assert lines[after - 1].strip(), f"ch{c} line {after} is blank"
        assert after == len(lines) or not lines[after].strip(), f"ch{c} line {after} is not a paragraph end"
        lines[after:after] = ["", tag]
    open(path, "w", encoding="utf-8", newline="").write("\n".join(lines))
    print(f"ch{ch}: {sum(1 for l in lines if l.startswith('[[plate'))} plates")
