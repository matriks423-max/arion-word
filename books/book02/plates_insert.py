"""Insert [[plate]] lines for the extra (-b/-c) plates after a given line of each chapter.
Run once: python books/book02/plates_insert.py  (skips a plate already in the text)."""
import os

D = os.path.dirname(os.path.abspath(__file__))
# chapter, plate, insert after this 1-based line (end of the paragraph that shows the scene)
SPOTS = [
    (13, "b", 137), (13, "c", 217),
    (14, "b", 79), (14, "c", 121),
    (15, "b", 207), (15, "c", 153),
    (16, "b", 21), (16, "c", 177),
    (17, "b", 79), (17, "c", 191),
    (18, "b", 159), (18, "c", 153),
    (19, "b", 141), (19, "c", 169),
    (20, "b", 141), (20, "c", 183),
    (21, "b", 191), (21, "c", 233),
    (22, "b", 247), (22, "c", 23),
    (23, "b", 79), (23, "c", 199),
    (24, "b", 165), (24, "c", 295),
]

for ch in sorted({c for c, _, _ in SPOTS}):
    path = os.path.join(D, f"ch{ch}.md")
    lines = open(path, encoding="utf-8").read().split("\n")
    # bottom-up so earlier line numbers stay valid
    for c, p, after in sorted((s for s in SPOTS if s[0] == ch), key=lambda s: -s[2]):
        png = f"books/book02/plates/ch{c}-{p}.png"
        assert os.path.exists(os.path.join(D, "plates", f"ch{c}-{p}.png")), png
        tag = f"[[plate {png}]]"
        if tag in lines:
            continue
        assert lines[after - 1].strip(), f"ch{c} line {after} is blank"
        assert after == len(lines) or not lines[after].strip(), f"ch{c} line {after} is not a paragraph end"
        lines[after:after] = ["", tag]
    open(path, "w", encoding="utf-8", newline="").write("\n".join(lines))
    print(f"ch{ch}: {sum(1 for l in lines if l.startswith('[[plate'))} plates")
