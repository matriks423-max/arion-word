# Arion World books: the style rules (strict)

Owner 2026-12-10: everything in the books (buildings, people, clothes, food, pictures) follows one style so nothing goes off.
The look is the **old Baltic**: a Hanseatic trade city on a cold sea, roughly 1600s in feel (no guns or steam in this world), as if Riga, Tallinn and Gdańsk had grown on top of something much older.
If a detail is not in this file, pick the plainest thing a Baltic town of that age would have. Never mix in Japanese, Mediterranean, Victorian-London or modern details.

## 0. One fixed style per era (owner 2026-12-10)

- This file is the style for **Era 1** (Book 1 and on, Caelum now). It is fixed: nothing in it drifts chapter to chapter.
- When the story moves to a new time (a jump into the future, a flashback age) or a new land, write a new fixed style file FIRST, `books/STYLE-<era>.md`, with all the same sections (buildings, light, food, materials, money, clothes, names, character sheets with their new age and wear, picture prompt), before any chapter or picture of that era. Then follow it as strictly as this one.
- Each chapter's plan line names its era file. Things that carry across eras (Founding Age stone, the Voice, faces) are copied into the new file, aged as the story requires.

## 1. The city (Caelum)

- **Inner city**: red-brick Gothic (Hanseatic brick Gothic). Stepped and pointed gables facing the street, tall narrow merchant houses three to five windows wide, hoist beams under the top gable, green copper spires, a cathedral-scale Guild hall. Clean streets and working lamps.
- **Outer districts** (Ashburn Lane, Callery Street, the Dusk Market): timber-framed houses on stone ground floors, grey plaster, wooden houses of dark weathered pine, shutters painted dull red, green or blue, steep roofs of red clay tile or wooden shingle, moss in the gutters. Upper floors lean over the lane. Cellar shops a few steps down.
- **Founding Age stone** (the old dark stone under everything): near-black, smooth, without joints, faintly warm. It shows through the newer cobbles, in the Founding Gate, in walls. It is the only thing in the city that is not brick, timber or plaster.
- **Water and weather**: a wide grey river with wooden quays and moored cogs, the sea beyond it. Fog off the river in the mornings. Long blue dusk in summer, early dark and wet snow in winter. Wind always comes off the water.
- **Light**: resonance lamps are glass tubes in iron brackets, pale amber-white. Indoors: tallow candles, oil lamps, the tile stove. No gas, no electricity.

## 2. Things people have

- **Food**: dark rye bread, grey peas with bacon, smoked fish (sprats, eel), herring, barley porridge, cabbage, mushrooms, lingonberries, honey cake, fried dough with cardamom, small beer, kvass, herb tea, birch sap in spring.
- **Materials**: linen, felted wool, sheepskin, leather, birch bark, pine, oak, iron, pewter, amber (cheap here: buttons, beads, pipe stems).
- **Money**: small copper and silver coins, square holes in the coppers. The two coins in Ch 1 stay as written.
- **Furniture**: tile stoves (green or white glazed), box beds, pine benches, linen-press cupboards, hanging iron lamps.
- **Market**: stalls under striped canvas, baskets of birch bark, barrels, smoked fish on racks, amber trays, knitted mittens with old patterns.

## 3. Clothes

- Working people: undyed or dark linen shirts, wool waistcoats, wool coats to the knee, knitted mittens and socks with patterns, felt or knitted caps, leather boots or bast shoes in the poor wards. Women: long wool skirts, aprons, shawls, headscarves or a linen cap (married) and bare braids (unmarried).
- Guild: slate-grey wool coats cut close, silver thread at the collar, silver buttons. Officers wear no hat.
- Rich inner-city: black and deep-red broadcloth, fur collars, amber and silver.

## 4. Names

- Main cast keeps its names: Kairo Voss, Ren, Serin Alda, Malec Thorne, Tav, Hedda, Elara Marsh (a cover name), Corvel Ash, Mirela Voss, Fael, Tobias Greel, Vesper, Prenn, Asha Vane, Pell, Harro Feld.
- **New side people and small places get Baltic-sounding names**: two syllables, Latvian/Estonian/Lithuanian flavour, made up, never a famous real person. Men: Jurgis, Andris, Mikus, Toivo, Ints, Valdis. Women: Alma, Ilze, Maija, Liene, Daina, Kaija. Surnames: Ozols, Liepa, Kalns, Saar, Vilks, Bērziņš (written Berzins in the book).
- Places: Ashburn Lane, Callery Street and the Dusk Market keep their names. New ones mix both: Tallow Quay, the Linden Steps, Pine Market, Saar's Yard.

## 5. Characters (picture sheets, use word for word)

- **Kairo Voss**: 19, lean and wiry, short messy dark brown hair, amber-brown eyes, angular jaw, small scar above the left eyebrow, ink-stained right hand; dark navy wool coat to the knee, charcoal linen shirt, patched trousers, old boots.
- **Ren**: 17, compact and stocky, curly sandy-brown hair, warm brown eyes, round friendly face; rolled linen sleeves, brown wool waistcoat with many pockets, leather apron in the shop, a brass watch on the left wrist on a leather strap.
- **Serin Alda**: 23, slender and athletic, dark auburn hair in a tight high knot, grey-green eyes, high cheekbones, composed face; slate-grey Guild coat with silver collar thread, a plain silver ring.
- **Malec Thorne**: 58, tall and broad, short silver-white hair, pale grey eyes, weathered face; near-black broadcloth coat, small gold Guild pin, hands behind his back.
- **Hedda**: old, small, many shawls, sharp eyes, knitted fingerless mittens.
- **Tav**: middle-aged, solid, grey Warden coat worn soft, short greying hair.
- **Elara Marsh** (really Dena Croft): 44, plain and neat, brown wool coat, hair under a linen cap, a seamstress's basket.
- **The Voice**: never a face. Gold light around a dark shape.

## 6. Pictures (owner 2026-12-10: "Art work still needs to be close to anime")

- **Look**: anime / manga illustration. Clean confident line art, anime faces and eyes, expressive poses, the old Baltic world of sections 1-3 drawn in that style (brick gables, timber houses, fog, river). Never a Japanese setting: no pagodas, kimonos, shoji, torii, katana.
- **Every chapter gets art.** Print: at least one plate per chapter, at the chapter start. Phone pages: the same plates (more may be added).
- **Book art = the episode look (owner 2026-12-10: "use what the other session created and the way they did it")**: one color 16:9 picture per chapter, made like the episode shots; the print plate is that picture turned greyscale by `books/plate_get.py` (autocontrast, 1600 px wide, 300 dpi). No separate ink/manga version.
- **Prompt template** (Canva generate-image, aspectRatio LANDSCAPE_16_9, refs = the Canva character + place sheets in books/refs/):
  `Dark fantasy anime illustration, highly detailed, sharp linework, cel shading, cinematic composition, professional anime key visual; dramatic lighting, deep shadow contrast, <light of the scene>, rich detailed background, atmospheric depth.` + scene with every MUST SHOW item (6.x) + `Whole figure(s) in frame.` + `Old Hanseatic Baltic city, Northern European, no Japanese elements, no text.` For a tall thing (the Gate) ask for a very wide shot with sky above it.
- **Export route** (keeps 16:9 uncropped): Canva scratch design DAHY4Mkxevw page 72 (1920x1080). read-design open_transaction -> edit-design update_fill on PBqQnSFndzmbwFgt-LBqp8r0HYxvvyRG8 with the new asset -> check the thumbnail against the chapter -> commit -> export png page 72 width 1920 -> `python books/plate_get.py books/book01 chNN "<url>"` (writes plates/color/chNN.png + plates/chNN.png). print.py puts plates/chNN.png under the chapter title by itself.
- Do not show a chapter's last-page twist in its picture: pick a scene from inside the chapter.
- Before a picture goes into the book: look at it at full size. Check the brick/timber/tile look, that nothing modern or Japanese crept in, that faces match section 5, and (print) that it reads in black and white. Redo it if any check fails.
- Every picture is AI-made: the book says so on the copyright page, and the KDP form says so.

### 6.z Covers and names (owner 2026-12-23)
- Every book is named **Arion World Book N: Title**, N in Roman numerals (I, II, III; owner 2026-12-23), while the KDP series number stays 1, 2, 3: KDP title field, cover, spine, title page, ebook. The one source is `books/meta.py`; never type a name by hand in a script. Set the title right BEFORE the first publish: a hardcover title locks after 72 hours.
- Every cover is Book 1's layout: ONE main figure, large, whole, centred, body turned away and face looking over the shoulder; wet cobbles, brick gables, warm lamps low, pale-blue misty sky with the spiral tower upper left; top third calm for the title. No small figures, no black sky. Use Book 1's cover-front.png as the Canva reference.
- Before any upload: rebuild (epub.py and cover.py on Windows; print.py in WSL with ~/print-venv/bin/python; then shrink.py), then `python books/check.py` must PASS, then look at both covers side by side.

## 7. Prose

- The book rules from `book01/plan.md` (voice rules) stand. Describe the city with things from sections 1-3 only.
- Small touches, never a tour: one concrete Baltic thing per scene beats a paragraph of description.

### 6.x Pictures follow the text (owner 2026-12-10)
Before any chapter picture: grep the chapter for every visible detail (body marks like Kairo's ink-stained right
knuckles and hand side, clothes, time of day, weather, objects named in the scene) and list them as MUST SHOW.
The prompt carries every MUST SHOW item; the result is checked against the list before the owner sees it.
Book art = Canva generate-image with the Canva character + place sheets as references (local GPU art rejected).
One picture approved by the owner before any batch.

### 6.y Picture mistakes we made (owner 2026-12-10: "We need to be more careful about small details!")
Owner found 6 of 12 book plates wrong; all redone 12-10 (plates-check.md has each row). What went wrong, and the rule now:
- **Remade instead of reused.** A new look broke the YouTube story. Rule: start from the episode pictures and refs; never restyle a character.
- **Small detail missing** (ch03 no ink on Kairo's hand, ch09 no pen behind each ear, ch05 copper teapot instead of brown). Rule: write the MUST SHOW list from the chapter text first, make each item LARGE in the frame, and zoom-crop to check each item at full size (PIL crop) before saving. A thumbnail check is not a check.
- **Ren in his apron outside the shop** (ch04). Rule: write "NO apron, no bib, no straps" when he is not at the bench; the model adds it from his sheet.
- **Extra hand** (ch10: Kairo had three hands). Rule: add "each person has exactly two arms and two hands" and count hands, fingers, ears in the zoom crop.
- **Left/right.** Ren's watch is on his LEFT wrist (screen right when he faces us); Kairo's ink is on his RIGHT knuckles. Check the side.
- **Canva tool trap:** edit-design cannot apply and commit in one call: apply with keep_open, then commit with empty operations.
- A missing detail is fixed by a new Canva picture, not by painting over it: hand edits in another style show in print.
