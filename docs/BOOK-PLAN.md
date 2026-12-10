# Arion World: the book series (plan, 2026-12-10)

Owner pick (2026-12-10): **book first**. The story is written in full as an **illustrated novel**: prose
chapters with full-page anime pictures. The animated episodes come later and are cut from the finished chapters.
The Episode 1 video is paused as it is (commit b94ede7); its script and ~20 pictures become Book 1, Chapter 1.

## Why book first

- One story, written once. Each video episode is then a cut of a finished chapter, not a fresh invention every week.
- Continuity is checked across the whole run before anything is drawn or voiced.
- Pictures made for the book are the locked shots the motion comic reuses (same faces, same places).

## Shape

- **1 chapter = 1 future episode.** The story bible plans 200 episodes (hook payoffs run to Ep 200).
- **1 book = 12 chapters** (the last book 20), about 50,000-60,000 words, a normal novel length.
- **Chapter:** about 4,000-5,000 words, English, past tense, close third person.
  Kairo carries most chapters. Other characters get their own chapters when the story needs them
  (story philosophy: multi-protagonist rule).
- **Pictures:** 3-6 full-page pictures per chapter, plus 1 cover per book. The same Canva method as the
  test episode: character sheets and place plates as references, so faces stay the same.
- **Rules from the bible stay:** nobody is safe (mortality rule), every power has a price (equivalent exchange),
  the ending is earned, not forced.

## The run: 16 books, each built around the hook it pays off

| Book | Chapters | Pays off | Core of the book |
|---|---|---|---|
| 1 Ashburn Lane | 1-12 | (plants 001-018) | Kairo's ordinary life cracks. Serin watches, then meets him (Ch 3). Corvel Ash, the Founding Gate tone, the Voice's "Not yet". Malec's stack closes in: 13 files, then none. |
| 2 The Seamstress | 13-24 | 015 (Ch 22) | Hunted, Kairo learns the woman 90 m from his door, "E. Marsh", is Dena Croft, who read Erian's fourth document and can tell him what he is. |
| 3 The Count | 25-36 | (build) | Kairo learns to use Echo Sight on purpose and what it costs. Serin's loyalty starts to split. |
| 4 The Spiral Tower | 37-48 | 002 (Ch 45) | Lyra arrives from the Echo Timeline and knows the tower in his drawings. The other city is real. |
| 5 The Gate | 49-60 | 013 (Ch 55) | The Gate's tone is a Fracture frequency; Kairo is Shattered-sensitive. |
| 6 The Left Temple | 61-72 | 004 (Ch 67) | Serin's habit is the Guild compulsion chip. When the trigger word is spoken she cannot act against the Guild. |
| 7 Every Word Survives | 73-84 | 008 (Ch 78), 010 (Ch 82) | Vesper is a Mirror who holds the second document. Ren's two-coin pamphlet shows the real Undercity entrance. |
| 8 Three Twelve | 85-96 | 001 (Ch 88), 009 (Ch 95) | Ren learns his clocks mark Fracture events: he is Shattered. Corvel's stone is the marker Kairo once read for Hedda. |
| 9 The Ring | 97-108 | 017 (Ch 98) | The ring's script is Founding Age writing; what Serin's mother gave her. |
| 10 Alda | 109-120 | 007 (Ch 112), 003 (Ch 120) | "Alda" is Erian's family name. Malec's 13-hour clock and his Veilkeeper blood. |
| 11 The Brown Coat | 121-132 | 011 (Ch 130) | Dena has circled Malec's building for three years. Why. |
| 12 Outer District Registration | 133-144 | 012 (Ch 140) | Serin's mother is a high Veilkeeper; Serin was placed in the Guild as an asset. |
| 13 Arion Remembers | 145-156 | 006 (Ch 150) | The graffiti is the Shattered signal. There is a network, and it is in Ren's building. |
| 14 Not Yet | 157-168 | 014 (Ch 165) | The Voice stopped because it was about to say "Varos". Kairo knowing would trigger the containment protocol. |
| 15 What Could Not Burn | 169-180 | 016 (Ch 180) | Fael, the Unnamed One, kept the three documents for 847 years and placed them where they would be found. |
| 16 The Third Time | 181-200 | 005 + 018 (Ch 200) | The same choice, the third time, across three timelines. Fael's watch ends. The ending is earned. |

Books 3 and later are a frame, not fixed plot: each book gets its own chapter plan before it is written,
and earlier books can move a payoff by a chapter or two if the story needs it.

## How each book is made

1. **Chapter plan** for the book (one paragraph per chapter: whose chapter, place, what changes, which hooks).
   **No owner OK** (owner 2026-12-10: the story must surprise him too). Plans stay in the repo; he reads finished chapters only.
2. **Write** the chapters in order. Each chapter is checked against canon (`canon/`, `story_bible/`) for
   positions, who knows what, and hooks. The engine's critic panel can do this check.
3. **Pictures** for each chapter: 3-6 key moments, drawn from the sheets.
4. **Book file:** an EPUB and a print PDF (picture pages full bleed), cover, AI-art notice in the front matter.
5. **Later:** the chapter is cut into an episode script; its pictures plus new in-between shots make the motion comic.

## Where it lives

`books/book01/` : `plan.md`, `ch01.md` ... `ch12.md`, `pictures/`, `book.epub`, `book.pdf`.

## Open (owner)

- Where the books go out (free on the site, Kindle/KDP, Wattpad/Royal Road style weekly chapters). Not needed yet.
