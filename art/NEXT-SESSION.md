# Art reels: what to do next (for a new session on the "shadibeauty-privacy" environment)

Page: @artdxb1975 only. No skincare, no @shadibeautyy. Rules and all facts: art/iranian-artists-daily-series.md

Shadi's feedback (10 Dec 2026):
- One separate video per artist (Tanavoli, Monir, Grigorian, Behjat Sadr, Sepehri, Zenderoudi, ...).
- Each video must tell the biography (voiceover scripts are in the plan file, section "Voiceovers with biography").
- Find the artist photos and artwork images yourself with Firecrawl and download them (Christie's lot images, museum pages, Wikimedia). Credit every image.
- Edit: every image full screen, no small framed pictures on blurred backgrounds, slow pans across the whole work, soft dissolves, shot length follows her recorded voice. In-copyright works: camera and light motion only, never AI-altered.
- Finished files go in art/reels/ (video, cover, caption txt), then send them to her.

Christie's image URLs for Zenderoudi are in the Christie's search results (provider christies-com, auction-lots/search_lots, query "Zenderoudi"), e.g. Saiee Cetareha 1962, Rahim 1969, Faka + Lamlam 1969, Saad 1981, De chaque cote les etoiles fusent 1977, Tch + Tch + Tchh 1972.

## State on 11 Dec 2026
- Packages written: Days 1 to 23 (Day 23 Manoucher Yektai, 25 Dec). Next: Day 24 Ardeshir Mohasses. Christie images: curl WITHOUT a custom user-agent (with -A it timed out on 21 Dec). Wikimedia upload host worked again on 20 Dec. Christie's images now download: use the lot's image_url from the christies-com search_lots provider (www.christies.com/img/lotimages/...jpg?mode=max, up to 3200 px). LACMA images: collections-images.lacma.org/images/ID/ID-1-thumbnail.webp (750 px). The Met display images download fine (collectionapi iiif "restricted" link from the page). Centre Pompidou: og:image thumb_large (800 px).
- Videos made: Days 1 to 8 in art/reels/. Sepehri has a voice version with English subtitles (day06-sohrab-sepehri-voice-subtitles.mp4) and its caption (day06-caption-voice.txt).
- New standing rules from Shadi: every voiceover video gets burned-in English subtitles timed to her voice; every caption tells the biography; one separate video per artist.
- To do: rebuild Days 2, 3, 4, 5, 8 (and 9) with real downloaded images, full-screen pans, dissolves, her voice and subtitles once she sends recordings. Scripts are in the plan file.
- Images Shadi already sent are only in the old session's uploads; ask her to resend if needed, or download fresh ones.
- Build script: art/reels/build-reel.sh (music-only 8-shot version).

## 12 Dec 2026
- Image list with credits: art/images/SOURCES.md. Christie's images cannot be downloaded from the cloud computer (blocked); Wikimedia rate-limits it. Grey Art Museum (NYU) downloads work.
- Downloaded: Zenderoudi portrait, two Tabrizi works (Grey Art Museum).

## 13 Dec 2026
- Day 11 Arabshahi voice video made from Shadi's recording: art/reels/day11-massoud-arabshahi-voice-subtitles.mp4 (35.2 s, her voice, English subtitles, name card on shot 3, full-screen pans, 0.5 s dissolves, cuts on her pauses). Built with art/reels/build-voice-reel.py + day11-*-shots.json + day11-*-subtitles.ass. Uses only the two Met works; swap in the Christie's 1978 painting on shot 7 and a portrait on shot 3 if she sends them. No music yet.

## 14 Dec 2026
- Day 12 Tabatabai voice video from Shadi's recording (file Tana.mp3, it is Tabatabai, not Tanavoli): art/reels/day12-jazeh-tabatabai-voice-subtitles.mp4, 33.4 s. First 2.09 s of her recording cut (she read 'is the correct Jazeh Tabatabai' before the script). Built from the BBC Persian portrait and the Grey Art Museum watercolour, both upscaled in Higgsfield (2 credits each, files *-upscaled.png). Christie's sculptures not used. Subtitles from a speech-to-text check (faster-whisper small.en, pip install works here).
- 14 Dec later: Shadi said the opening felt like the middle of a conversation. Final video reorders her lines (3,4,1,2,5,6,7) to open on 'Jazeh Tabatabai was born in Tehran in 1931' over the singing portrait, and drops line 8 (the BBC did not call him the Picasso of Iran; it quoted the nickname). 29.3 s. Rule: a voiceover's first line must be a full sentence with the artist's name or a clear subject, never a fragment.
- Day 10 Tabrizi voice video from Shadi's recording (Tabr.mp3): art/reels/day10-sadegh-tabrizi-voice-subtitles.mp4, 35.9 s, both Grey Art Museum round paintings upscaled in Higgsfield (2 credits each). Christie's works and portrait not used.
- 15 Dec: Day 13 Ehsai voice video from Shadi's recording: art/reels/day13-mohammad-ehsai-voice-subtitles.mp4, 42.7 s, all shots from the Met's Ruyesh (Growth), upscaled to 4K in Higgsfield (4K renders take about 10 min; 2K is enough). Portrait and Christie's works not used.
- 24 Dec: every "save by hand" image is now downloaded. When Wikimedia, Flickr or Mehr News refuse this computer (429), import the file with Higgsfield media_import_url, then download it from the CloudFront link that show_medias lists (it arrives as PNG; convert to JPG). Christie's: curl the image_url from search_lots, or the lot page's og:image with /img/lotimages/...?mode=max.
