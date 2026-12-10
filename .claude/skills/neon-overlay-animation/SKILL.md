---
name: neon-overlay-animation
description: Build Shadi's neon explainer animations (black background, turquoise/yellow glow, Persian Vazirmatn text, graphics in the lower half) as 9:16 MP4 clips she overlays on her own talking video in CapCut with Screen blend. Use whenever she pastes a script/caption and asks for animations, motion graphics or "انیمیشن" for a skincare/hair/health reel.
---

# Neon overlay animation (for @shadibeautyy)

Reference build: `examples/jak-hair-loss.html` (8 scenes: hook, immune attack, JAK wire, pill cuts wire, drug cards, warning, test checklist, comment CTA). Copy it and replace the scenes; keep the helper functions (txt, ltxt, glass, pill, capsule, check, immune, follicle, grid, back/ease/prog).

## Steps
1. Read her text. Fact-check medical/product claims on the web first (FDA status, indications). Flag wrong claims to her in the reply and only animate correct, soft wording. No cure promises, no invented numbers.
2. Split into a series of 15–18 s reels (hook in first 2 s). One scene per spoken idea, 3.5–6 s each.
3. Write `work/scenes.html` next to `engine/` (copy the example, keep the font paths `fonts/...` valid: put the html inside `engine/` or fix the paths).
4. Preview: `node engine/render.js engine/scenes.html out still` → combine stills with ffmpeg xstack and look at them; fix overlaps.
5. Render: `node engine/render.js engine/scenes.html out video`; also concat into `00_all_preview.mp4`.
6. Copy the clips into a folder in the repo root (e.g. `<topic>-reel/`), add a README with: corrections, CapCut overlay steps, per-reel beat table (what she says / which clip / English ASMR line), filming directions for her shots, optional Higgsfield prompts (Soul image, then Kling motion-only) for science shots only, free stock links (Pexels, Pixabay, Vecteezy; never YouTube). Send files with SendUserFile, commit and push.

## Look rules
- 1080x1920, 30 fps, black background so CapCut **Screen** blend removes it.
- Graphics live in y≈760–1750; the top stays empty for her face. Never draw over her face.
- Palette: black, turquoise #2EE6D6, yellow #FFD21F, red #FF4D5E only for "problem/attack".
- Persian text in Vazirmatn (fonts in `engine/fonts`, Latin subset included). Short lines, readable for ≥1 s.
- No @shadibeautyy watermark in the clips (added in CapCut).
- Needs: node + playwright (preinstalled in cloud sessions) and ffmpeg.
