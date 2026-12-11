# Episode 1: next

- DONE 2026-12-10: 78 shots, ElevenLabs voices (cast = canon/voices.json, picked by library usage), render 10:08, out/ep01.mp4 + out/ep01-phone.mp4 (<30 MB for phone), -14.9 LUFS, peak -1.3.
- Voices: python el_voice.py [--force]; old Kokoro takes kept in voice/kokoro/ (not in git).
- mux (Windows ffmpeg): ffmpeg -i out/video.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/ep01.mp4
- check: g01 ink hand reads as Kairo's LEFT (dark, hard to tell); redraw only if owner sees it.
- 12-10 v5: sound effects OFF (render.py FX_GAIN = 0, owner: music + voices spot on, effects disturbing).
- 12-10 owner round 2 ("effects disturbing", "clock line vs picture", "story a bit rugged", "voices a bit robotic", "animate key moments"):
  - effects ~half (ambience .14, hits .28, ducked under speech); m17 new picture, all clocks one time.
  - story: m05 NARR explains Kairo's Guild file (one incident, three = evaluation) before Tav/Serin use it; d01 line matches its sunset picture.
  - pacing: shots of one scene flow (lead .2 / tail .35), new place = .35 s dip through black.
  - voices: eleven_v3 + [emotion] tags from script stage notes (A/B test voice/ab_sample.py: v3 widest pitch range); v2 takes in voice/v2/.
  - motion: 12 Canva H3 Max clips in clips/ (c02 c03 c06 c10 m01 m03 m17 d01 d07 d11 d14 g01) + test-episode clipA/B (n10, n13). Silent, 1344x768, cropped to 16:9.
  - known: c10 clip relights the guttered candle; d14 still + clip show Serin's hair up (script says loose) - both from approved stills, fix only if owner sees it.
  - clips/ not in git (200 MB); Canva video ids: c02 VAHdW7mHe-c c03 VAHdW6jjJGA c06 VAHdWzCVLrw c10 VAHdWxChpH0 m01 VAHdW7GukiA m03 VAHdWzEFFjA m17 VAHdW42AuCo d01 VAHdW-OWCYU d07 VAHdW9kXquQ d11 VAHdW_iMexA d14 VAHdW3oRiCQ g01 VAHdW7qbH00. v4 render 10.8 min, -14.6 LUFS, peak -1.8, phone 28.3 MB; stt_check: 144/144 lines say their words.
- 12-10 v6 (owner: "still shows the same time on the clocks" at 2:48 = m11): AI image models paint every clock at ~10:10, prompts do not fix it.
  - fix = tools/clock_hands.py: erases each dial's hands (inpaint) and paints new ones at a set time, per face ellipse in tools/m07_faces.json / m11_faces.json (cx, cy, rx, ry, angle, "H:MM"[, "dark"]). tools/clock_fit.py fits a face ellipse from a seed point (good on frontal faces; check the overlay, set loose ones by hand).
  - m07: 23 dials, all different times. m11: own picture now (Canva MAHdXJUyl3Q, Kairo at the dark wooden clock, hands repainted to 3:12, 18 other dials all different); was a reuse of m07 with no stopped clock.
  - rule: any clock in a picture whose time the story names = set the hands with clock_hands.py, then zoom every dial before render.

## Next episode: read docs/viewer-feedback.md first. Part A = Toms' rules (follow). Part B = viewer ideas NOT decided: never apply one without Toms' yes (ask with buttons). Toms 12-11: "we both decide what to take from people's comments".

## Episode length (Toms 12-11): aim for about 20 min. Whole chapters only, no padding. Map: docs/episode-map.md (APPROVED 12-11: Ep02 = ch02+03 ... Ep07 = ch12 finale).

## Shorts per episode (Toms 12-11): 3 Shorts per episode via shorts.py (edit SHORTS list: hook + first/last subtitle line). 9:16, <60 s, hook 0-3 s, big captions below picture, end card "Full episode on the channel". Existing footage only (A0). Upload Private, AI use = Yes, episode link in description; show Toms the clips first, he makes them public. Linking a Short to the episode (Related video) needs one-time YouTube verification: Toms only.

## Publishing (12-11): YouTube = API first, not Chrome. Token ~/.arionro/youtube/token.json (scope youtube.upload, refresh OK 12-11); code src/publish_youtube.py. Unchecked: which channel the token belongs to (upload scope cannot list channels): first API upload = one Private test, check it lands on Arion World. Set status.containsSyntheticMedia=true (AI = Yes). TikTok = no API keys yet (src/publish_tiktok.py needs a TikTok dev app); Ep01 went up by Chrome on the ArionRO TikTok (Toms OK 12-11), file re-encoded crf 26 (108 MB) and sent in 9.5 MB chunks, "AI-generated content" switch ON under Show more.
