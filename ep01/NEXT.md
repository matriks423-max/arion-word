# Episode 1: next

- DONE 2026-12-10: 78 shots, ElevenLabs voices (cast = canon/voices.json, picked by library usage), render 10:08, out/ep01.mp4 + out/ep01-phone.mp4 (<30 MB for phone), -14.9 LUFS, peak -1.3.
- Voices: python el_voice.py [--force]; old Kokoro takes kept in voice/kokoro/ (not in git).
- mux (Windows ffmpeg): ffmpeg -i out/video.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/ep01.mp4
- check: g01 ink hand reads as Kairo's LEFT (dark, hard to tell); redraw only if owner sees it.
