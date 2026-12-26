# TPN design engine (warm sunset style)

Used by the weekly content task to make next week's posts. Needs Python 3 with Pillow, numpy, opencv-python and ffmpeg, and the Poppins fonts at /usr/share/fonts/truetype/google-fonts/.

- `kit.py`: set `TPN_OUT=<folder>` first. Then:
  - `carousel(name, (head, highlight, sub), [(title, body), ...], (cta_head, cta_highlight, KEYWORD[, note]))` writes `<name>-01.jpg ...` (1080x1350, max 8 items).
  - `cover`, `item`, `cta`, `fit_hl`, `text_block`, `small_logo`, `footer`, `base` for single images (see the insight card in `build()`).
  - `reels()` shows the reel pattern: `Wm.el(image, x, y, t0, t1, anim)` with anim rise/left/pop/pulse, then `Wm.render(name, seconds, elements, seed)` (1080x1920, 30 fps, dhol beat from beat.py).
- `listing_example.py`: cover + photos + CTA carousel for a real listing.
- `ads.py` / `warm.py` / `beat.py`: the shared pieces.

Brand rules: warm light style (no navy), "We Negotiate. You Buy.", services = resale, new projects, NRI. No rentals, no property management, no 1 BHK, no "®". WhatsApp +91 91754 72027. Resale and new-project captions end with "In association with SQUAREAN CONSULTING, MahaRERA Agent Reg. No. A031262502605"; a specific new project also needs its own MahaRERA number. Say "AI" only for things that really use AI.
