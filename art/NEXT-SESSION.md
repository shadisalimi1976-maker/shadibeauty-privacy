# Art reels: what to do next

Page: @artdxb1975 only. No skincare, no @shadibeautyy. Rules and facts: art/iranian-artists-daily-series.md

## Why the videos are not rebuilt yet (10 Dec 2026, second session)
That session ran on the "MARKETING SKILL IN CLAUDE" environment, which blocks christies.com and
wikimedia.org, and the request to open them was refused. Start the next session on the
**"shadibeauty-privacy"** environment (open internet). Everything else is ready.

## What is ready
- `art/reels/bio/<day-artist>/manifest.json` for Tanavoli, Monir, Grigorian, Behjat Sadr, Sepehri, Zenderoudi:
  8 shots each, the real image source (Christie's lot image, Wikimedia Commons file or search,
  one Pompidou page), what the picture is, the voiceover line it goes with, and the camera move.
- `art/reels/fetch-images.py bio/<day-artist>`: downloads the images into `bio/<day-artist>/img/`.
- `art/reels/build-bio-reel.py bio/<day-artist>/manifest.json OUT.mp4 [--voice her.m4a] [--music m.mp3]`:
  Shadi's new edit. Every image full screen, slow eased pan across the whole work
  (wide: left to right, tall: top to bottom, square: slow push-in), 0.6 s dissolves,
  name + years only on the portrait shot. With `--voice` it cuts one shot per spoken line,
  from the pauses in her recording. Without a voice it times shots from the words (a guide to record over).
- Sepehri: her recorded voice (mixed with music) is in `art/reels/voice/`, shot lengths fixed in the manifest.

## Steps
1. `cd art/reels && for d in bio/*; do python3 fetch-images.py $d; done`
2. LOOK at every downloaded image. Christie's file names are sometimes wrong (a Tanavoli lot named
   after another artist). Check each Commons portrait really is the artist and note its licence.
   Behjat Sadr shot 8 needs the Pompidou image link put in by hand.
3. Build: `python3 build-bio-reel.py bio/day08-hossein-zenderoudi/manifest.json day08-hossein-zenderoudi-bio.mp4`
   (add `--voice` when Shadi sends her recording). Check a frame strip of each video.
4. Cover = the hook frame. Caption txt with the credit line from the manifest ("credit").
5. Commit, push, send the files to Shadi.

In-copyright works: camera and light motion only, never AI-altered. The script only moves the camera.
