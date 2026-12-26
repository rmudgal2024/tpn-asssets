# TPN 3D hook reels
Question hook -> proof -> our service -> climax -> website. 1080x1920, 30 fps, 19 s, sound synced to the cuts.

1. Copy this folder to a work folder, run `npm install` (needs Python Playwright with Chromium, and ffmpeg).
2. Copy `reel-01.json` and change the words: `hook` (3 short lines, last one gold), `top` / `steps` (block-grid proof; step = [words, second, gold blocks out of 100, caption]), `ans1`, `ans2`, `climax`, `cta`, `button`.
3. `bash still.sh my.json 0,1.8,6.9,8.7,11.2,13.5,18` makes `sheet.jpg`: check nothing overlaps.
4. `bash make.sh my.json` writes `out/<name>.mp4` (about 2 minutes).

Rules: light sunset look, no navy. Real numbers only: never invent waitlists, enquiries, discounts or results. Pure arithmetic (1% of 1 crore = 1 lakh) is fine.

## Middle scenes (`type` in the script)
- `grid` (default): 100 blocks, `top`, `gridNote`, `steps`. For price arithmetic.
- `list`: `top` (one title), `items` (3 short lines), `note`, `cross` true for crosses instead of ticks.
- `swap`: `from` breaks apart into `to`, with `fromNote` and `note`.
Also: `kw` (WhatsApp keyword), `button` (end button text), `seed` (changes the crack pattern). `scripts/` has 29 finished examples. Encode size is set in render.py.
