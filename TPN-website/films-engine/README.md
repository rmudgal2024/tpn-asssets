# TPN films engine
Rajat's rule (26 Dec 2026): no two reels may look or sound the same. The cracked-wall 3D style (engine3d) was only an example: do not use it again.

Every reel is its own small film: its own world, colours, lettering, camera, way of revealing the message, end card and MUSIC. Only the brand name, the roof mark, the website, WhatsApp and the RERA line stay the same.

- `src/lib.js`: shared helpers (3D scene, text, easing, small illustrations). `src/<film>.js`: one film, exporting `dur`, `init()`, `frame(t)`.
- `music.py`: one function per film, same name, timed to the film's hits. Give each new film another genre, tempo, key and lead instrument.
- `npm install`, then `bash build.sh <film>`, `python3 render.py <film> stills 0.3,2,4` (writes st/), `bash make.sh <film>` (writes out/<film>.mp4, about 1 minute).

Worlds and music already used (do not repeat): city search from above / marimba; swinging shop price tag / ukulele and whistling; pop-art cards and stamps / funk bass; creator's phone feed / lo-fi; chat conversation / piano; clapperboard and cut-away home / house; For Sale board over 90 days / western whistle; paper-cut Dubai to Pune / oud and darbuka; shy face and giant megaphone / big-band brass; architect pencil floor plan / bossa nova; kinetic typography / hip-hop 808; crane stacking a tower / electro; toy car at a three-way fork / surf guitar.

Light, warm colours. No navy. Real numbers only; plain arithmetic is labelled as an example. A hook that asks a question, our service as the answer, a closing nudge, the website.
