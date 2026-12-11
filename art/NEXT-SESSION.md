# Art reels: what to do next

Page: @artdxb1975 only. No skincare, no @shadibeautyy. Rules and facts: art/iranian-artists-daily-series.md

## Why the videos are not rebuilt yet (10 Dec 2026, second session)
That session ran on the "MARKETING SKILL IN CLAUDE" environment, which blocks christies.com and
wikimedia.org, and the request to open them was refused. Start the next session on the
**"shadibeauty-privacy"** environment (open internet). Everything else is ready.

## Fourth run (10 Dec 2026, same day): images fetched, videos built
- Christie's answered later the same day with a plain download (curl, no custom user agent). Python with the
  custom user agent still hung, so fetch Christie's images with curl if this happens again.
- All 48 images checked by eye. Changes: Monir shot 2 = Shadi's own photo of Monir (cut from the old Day 3 reel; keep original
  photos Shadi sends in the bio folder so they are not lost); Grigorian shot 2 = his Self-Portrait, shot 4 = The Time Machine (2008); Zenderoudi shot 7
  link fixed; Behjat Sadr shot 8 = Pompidou image (only 800 px wide, a little soft on screen).
- Built: reels/dayNN-<artist>-bio.mp4 + -bio-cover.jpg + -bio-caption.txt. Sepehri uses her voice; the other
  five are timed from the words, so they are timing guides: record the voice and rebuild with --voice.

## Third session (10 Dec 2026, "shadibeauty-privacy" environment): what happened
- Christie's still does not send its lot images to cloud sessions: the image server drops the connection
  (python, curl and a real Chromium all fail; the christies.com home page itself loads). It is the site
  refusing cloud addresses, not our network settings. Wikimedia also rate-limits its API from cloud addresses.
- Done anyway:
  - Portraits downloaded and checked by eye (right person, licence written into each manifest):
    Tanavoli (John Gordon, CC BY-SA 4.0), Behjat Sadr (Mitra Goberville, CC BY-SA 4.0),
    Sepehri 1975 (public domain), Zenderoudi 1969 (public domain, Ettelaat). Credit lines updated.
  - No free photo exists on Commons for Monir (shot 2 is now a "todo": ask the Monir Museum, Haines
    Gallery or The Third Line for a press portrait) or for Grigorian (shot 2 now uses his Untitled
    Self-Portrait from Christie's).
  - Christie's lot titles in the Tanavoli manifest checked against Christie's own records: all match.
  - Fact-check: Tanavoli line 3 and Monir line 3 are correct (sources in the series file).
  - fetch-images.py fixed: a failed download used to leave an empty file that blocked the next try;
    Commons images now use the standard 1280 px size (other sizes are refused).

## How to get the Christie's images (pick one)
1. Best: run it on Shadi's own laptop (home internet, Christie's answers there). In Claude Code on the
   laptop, open this project and say "run the art reels image fetch and build the bio reels".
   The laptop folders in Remote Control are not offered to cloud sessions yet; updating the Claude app
   on the laptop may fix that, then a cloud session can use it.
2. Or Shadi saves the images from each Christie's lot page by hand into bio/<day-artist>/img/ with the
   names in the manifest (01.jpg ... 08.jpg), then the build runs here.
Then: LOOK at each image, build with build-bio-reel.py, frame strip, cover, caption with the credit line.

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

## Voice rule (Shadi, 2026-12-11)
Never make an AI voice for her reels. Shadi always records the voice herself.
Give her the English voiceover script only, then cut the video on her recording
(`build-doc-reel.py DIR --voice her.mp3`).
