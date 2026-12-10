# Episode 1: next

- DONE 2026-12-10: all 78 shots have pictures (d01 d02 d03 d07 d11 d14 n06 r07 g01 exported), render 9:50, out/ep01.mp4 + out/ep01-720p.mp4, -14.5 LUFS.
- OPEN: owner picks the voice. el_voice.py redoes all 142 lines with ElevenLabs (~7k characters of 40k/month), then python render.py + the mux line below.
- mux (Windows ffmpeg): ffmpeg -i out/video.mp4 -i out/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/ep01.mp4
- check: g01 ink hand reads as Kairo's LEFT (dark, hard to tell); redraw only if owner sees it.
