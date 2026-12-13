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
- Packages written: Days 1 to 11 (Day 11 Massoud Arabshahi, 13 Dec). Next: Day 12 Jazeh Tabatabai. The Met display images download fine (collectionapi iiif "restricted" link from the page).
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
