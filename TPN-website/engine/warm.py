"""Warm, light 'sunset balcony' style (matching the owner's own poster): stills + motion reels."""
import os, sys, subprocess, math, wave
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/usr/share/fonts/truetype/google-fonts/'
def P(w, size): return ImageFont.truetype(FD + {'b': 'Poppins-Bold.ttf', 'bi': 'Poppins-BoldItalic.ttf', 'm': 'Poppins-Medium.ttf', 'r': 'Poppins-Regular.ttf', 'i': 'Poppins-Italic.ttf'}[w], size)
INK = (24, 27, 36); GOLD = (236, 196, 104); GOLD2 = (214, 168, 74); SOFT = (70, 74, 86)
SRC = Image.open(os.path.join(HERE, 'sunset-poster.png')).convert('RGB')
OUT = os.path.join(HERE, 'out/'); os.makedirs(OUT, exist_ok=True)
PHONE = '+91 91754 72027'

def background(W, H, band_top):
    """Soft sky gradient on top, the poster's sunset balcony photo at the bottom."""
    top = np.array([222, 228, 240], np.float32); mid = np.array([250, 240, 232], np.float32)
    g = np.linspace(0, 1, band_top + 200)[:, None]
    sky = (top * (1 - g) + mid * g)[:, None, :].repeat(W, 1)
    im = np.zeros((H, W, 3), np.float32); im[:band_top + 200] = sky[:H]
    # warm sun glow
    yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - W * 0.7) ** 2 + (yy - band_top) ** 2) / (W * 0.9)
    glow = np.clip(1 - d, 0, 1)[..., None] ** 2 * np.array([25, 18, -5], np.float32)
    im = np.clip(im + glow, 0, 255)
    band = SRC.crop((0, 880, 900, 1318)); s = max(W / 900 * 1.25, (H - band_top) / 438)
    band = band.resize((int(900 * s), int(438 * s)), Image.LANCZOS)
    bx = (band.width - W) // 2; band = np.asarray(band.crop((bx, 0, bx + W, band.height)), np.float32)
    h = min(band.shape[0], H - band_top); im[band_top:band_top + h] = band[:h]
    # blend the seam: fade band's top 220px into the sky
    ref = im[band_top - 1].copy()
    for i in range(260):
        a = (i / 260) ** 1.5; y = band_top + i
        if y < H: im[y] = im[y] * a + ref * (1 - a)
    if band_top + h < H: im[band_top + h:] = band[h - 1]
    return Image.fromarray(im.astype(np.uint8))

def logo(d, cx, y, s=1.0):
    """Gold roof + wordmark like the owner's poster (no ® until registered)."""
    w = int(230 * s); d.line([cx - w // 2, y + int(70 * s), cx, y, cx + w // 2, y + int(70 * s)], fill=GOLD2, width=max(3, int(7 * s)))
    q = int(12 * s); d.rectangle([cx - q, y + int(38 * s), cx + q, y + int(62 * s)], fill=GOLD2)
    f = P('b', int(64 * s)); y += int(84 * s)
    for t in ['THE PROP', 'NEGOTIATORS']:
        d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=INK); y += int(68 * s)
    f2 = P('m', int(24 * s)); t = 'R E N T   ·   B U Y   ·   S E L L   ·   M A N A G E'
    d.text((cx - d.textlength(t, font=f2) / 2, y + int(8 * s)), t, font=f2, fill=INK)
    return y + int(50 * s)

def highlight(text, f, pad=(36, 14), angle=-3, fill=GOLD, fg=INK):
    tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(text, font=f)); h = int(f.size * 1.25)
    im = Image.new('RGBA', (tw + 2 * pad[0], h + 2 * pad[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 16, fill=fill)
    d.text((pad[0], pad[1] - int(f.size * 0.08)), text, font=f, fill=fg)
    return im.rotate(angle, expand=True, resample=Image.BICUBIC)

def sparks(d, x, y, s=1.0):
    for (a, b, c, e) in [(0, 40, 22, 0), (34, 26, 66, 0), (44, 60, 84, 52)]:
        d.line([x + a * s, y + b * s, x + c * s, y + e * s], fill=INK, width=max(3, int(5 * s)))

def button(text, f, w=None):
    tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(text, font=f)); w = w or tw + 160; h = int(f.size * 2.4)
    im = Image.new('RGBA', (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w + 11, h + 11], (h + 12) // 2, fill=GOLD)
    d.rounded_rectangle([6, 6, w + 5, h + 5], h // 2, fill=(28, 31, 42))
    d.text(((w + 12 - tw) / 2, (h + 12 - f.size * 1.25) / 2), text, font=f, fill=(255, 255, 255))
    return im

def center(d, t, f, y, W, fill=INK):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill); return y + int(f.size * 1.25)

# ------------------------------------------------------------------ stills
def feed():
    W, H = 1080, 1350; im = background(W, H, 760).convert('RGBA'); d = ImageDraw.Draw(im)
    y = logo(d, W // 2, 50, 0.8)
    y = center(d, 'Calling', P('b', 104), y + 10, W)
    hl = highlight('Pune Influencers!', P('bi', 84)); im.alpha_composite(hl, ((W - hl.width) // 2, y - 10)); sparks(d, W - 175, y - 70, 1.2); y += hl.height
    y = center(d, '— Let’s Collaborate —', P('i', 46), y + 10, W)
    # three steps row
    items = [('1', 'DM us', '“COLLAB”'), ('2', 'Shoot a real', 'West Pune home'), ('3', 'Post as a', 'collab reel')]
    cw = (W - 120) // 3
    for i, (n, a, b) in enumerate(items):
        x = 60 + i * cw + cw // 2
        d.ellipse([x - 36, y + 20, x + 36, y + 92], fill=GOLD); d.text((x - d.textlength(n, font=P('b', 44)) / 2, y + 24), n, font=P('b', 44), fill=INK)
        d.text((x - d.textlength(a, font=P('b', 32)) / 2, y + 104), a, font=P('b', 32), fill=INK)
        d.text((x - d.textlength(b, font=P('b', 32)) / 2, y + 146), b, font=P('b', 32), fill=INK)
        if i: d.line([60 + i * cw, y + 30, 60 + i * cw, y + 180], fill=(150, 150, 160), width=2)
    bt = button('DM “COLLAB” to apply', P('b', 46)); im.alpha_composite(bt, ((W - bt.width) // 2, 1090))
    d = ImageDraw.Draw(im); f = P('m', 30)
    t = f'or WhatsApp {PHONE}'; tw = d.textlength(t, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 24, 1240, (W + tw) / 2 + 24, 1292], 26, fill=(255, 255, 255, 215)); d.text(((W - tw) / 2, 1246), t, font=f, fill=INK)
    im.convert('RGB').save(OUT + 'collab-feed-warm.jpg', quality=92)

# ------------------------------------------------------------------ reels engine
W, H, FPS = 1080, 1920, 30
BG = None

def el(img, x, y, t0, t1, anim='rise'):
    a = np.asarray(img.convert('RGBA'))
    return dict(rgb=cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2BGR).astype(np.float32), al=a[..., 3:4].astype(np.float32) / 255, x=int(x), y=int(y), t0=t0, t1=t1, anim=anim)

def text_img(t, f, fill=INK, shadow=False):
    tw = int(ImageDraw.Draw(Image.new('RGB', (1, 1))).textlength(t, font=f)); im = Image.new('RGBA', (tw + 20, int(f.size * 1.4)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 0), t, font=f, fill=fill); return im

def ease(k): return 1 - (1 - min(max(k, 0), 1)) ** 3

def render(name, dur, elements, seed):
    bg = np.asarray(BG, np.uint8)[..., ::-1].copy()
    wav = OUT + name + '.wav'
    import reels as R; R.make_music(wav, dur, seed + 2)
    tmp = OUT + name + '.tmp.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    n = int(dur * FPS); stills = []
    for i in range(n):
        t = i / FPS; z = 1 + 0.06 * t / dur
        M = cv2.getRotationMatrix2D((W * 0.5, H * 0.8), 0, z); fr = cv2.warpAffine(bg, M, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        for e in elements:
            if not (e['t0'] <= t < e['t1']): continue
            k = ease((t - e['t0']) / 0.45); out = 1 - ease((t - (e['t1'] - 0.3)) / 0.3) if e['t1'] < dur else 1
            a = k * out; x, y = e['x'], e['y']; rgb, al = e['rgb'], e['al']
            if e['anim'] == 'rise': y += int(60 * (1 - k))
            elif e['anim'] == 'left': x -= int(140 * (1 - k))
            elif e['anim'] == 'pop' or e['anim'] == 'pulse':
                s = 0.6 + 0.4 * k if e['anim'] == 'pop' else 1 + 0.04 * math.sin((t - e['t0']) * 6) * (k >= 1)
                if abs(s - 1) > 1e-3:
                    h0, w0 = rgb.shape[:2]; nw, nh = max(1, int(w0 * s)), max(1, int(h0 * s))
                    rgb = cv2.resize(rgb, (nw, nh)); al = cv2.resize(al[..., 0], (nw, nh))[..., None]; x += (w0 - nw) // 2; y += (h0 - nh) // 2
            h0, w0 = rgb.shape[:2]; x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x + w0, W), min(y + h0, H)
            if x1 <= x0 or y1 <= y0: continue
            r = rgb[y0 - y:y1 - y, x0 - x:x1 - x]; aa = al[y0 - y:y1 - y, x0 - x:x1 - x] * a
            fr[y0:y1, x0:x1] = fr[y0:y1, x0:x1] * (1 - aa) + r * aa
        o = np.clip(fr, 0, 255).astype(np.uint8)
        if i in (int(n * 0.25), int(n * 0.55), int(n * 0.9)): stills.append(o)
        ff.stdin.write(o.tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, OUT + name + '.mp4')
    cv2.imwrite(OUT + name + '-sheet.jpg', np.hstack([cv2.resize(s, (270, 480)) for s in stills]))

def cx(img): return (W - img.width) // 2

def logo_img(s=0.9):
    im = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); y = logo(ImageDraw.Draw(im), W // 2, 10, s); return im.crop((0, 0, W, y + 10))

def cta_els(t0, dur):
    b = button('DM “COLLAB” to apply', P('b', 50)); wa = text_img(f'or WhatsApp {PHONE}', P('b', 38))
    pill = Image.new('RGBA', (wa.width + 40, wa.height + 16), (0, 0, 0, 0)); ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], 30, fill=(255, 255, 255, 220)); pill.alpha_composite(wa, (20, 10))
    return [el(b, cx(b), 1330, t0, dur, 'pulse'), el(pill, cx(pill), 1490, t0 + 0.3, dur, 'rise')]

def reel_calling():
    L = logo_img(); hl = highlight('Pune Influencers!', P('bi', 92))
    sp = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); sparks(ImageDraw.Draw(sp), 10, 10, 1.3)
    els = [el(L, 0, 120, 0, 15, 'rise'),
           el(text_img('Calling', P('b', 120)), cx(text_img('Calling', P('b', 120))), 450, 0.4, 15, 'rise'),
           el(hl, cx(hl), 610, 0.9, 15, 'pop'), el(sp, W - 190, 540, 1.3, 15, 'pop'),
           el(text_img('— Let’s Collaborate —', P('i', 52)), cx(text_img('— Let’s Collaborate —', P('i', 52))), 790, 1.6, 15, 'rise')]
    for i, (a, b) in enumerate([('Property', 'walkthroughs'), ('30–60 sec', 'Reels'), ('Barter', 'collaboration')]):
        im = Image.new('RGBA', (320, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for j, t in enumerate([a, b]): d.text(((320 - d.textlength(t, font=P('b', 40))) / 2, j * 56), t, font=P('b', 40), fill=INK)
        els.append(el(im, 30 + i * 345, 930, 3.0 + i * 0.5, 7.8, 'pop'))
    t2 = text_img('Real homes in Wakad · Baner · Balewadi', P('b', 44)); t3 = text_img('Picking 10–15 Pune creators', P('bi', 54))
    els += [el(t2, cx(t2), 930, 8.0, 15, 'rise'), el(t3, cx(t3), 1010, 8.5, 15, 'left')]
    els += cta_els(9.5, 15)
    render('reel-calling-influencers', 15, els, 0)

def reel_pov():
    L = logo_img(0.75)
    lines = [('POV:', P('b', 110), 0.2), ('a property brand', P('b', 78), 0.7), ('wants YOUR reels', P('b', 78), 1.2)]
    els = [el(L, 0, 110, 0, 14, 'rise')]; y = 450
    for t, f, t0 in lines:
        im = text_img(t, f); els.append(el(im, cx(im), y, t0, 5.0, 'rise')); y += int(f.size * 1.25)
    hl = highlight('👀'.replace('👀', 'Pune creators, this one’s for you'), P('bi', 50)); els.append(el(hl, cx(hl), y + 20, 2.0, 5.0, 'pop'))
    y = 470
    for i, t in enumerate(['🏡 Shoot real 2 & 3 BHK homes', '🎬 30–60 sec reels, your style', '🤝 Barter collab, posted together']):
        t = t[2:]; im = highlight(t, P('b', 48), angle=0, fill=(255, 255, 255, 230)); els.append(el(im, cx(im), y + i * 150, 5.2 + i * 0.6, 14, 'left'))
    els += cta_els(8.5, 14)
    render('reel-pov-creators', 14, els, 1)

def reel_steps():
    L = logo_img(0.75)
    hl = highlight('How to collab with us', P('bi', 68)); els = [el(L, 0, 110, 0, 15, 'rise'), el(hl, cx(hl), 440, 0.4, 15, 'pop')]
    steps = [('1', 'DM us “COLLAB”', 'with your handle + 2 reels'), ('2', 'Shoot a real home', 'in Wakad, Baner or Balewadi'), ('3', 'Post it as a collab', 'with @thepropnegotiators')]
    for i, (n, a, b) in enumerate(steps):
        im = Image.new('RGBA', (900, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, 899, 169], 30, fill=(255, 255, 255, 225)); d.ellipse([28, 35, 128, 135], fill=GOLD)
        d.text((78 - d.textlength(n, font=P('b', 56)) / 2, 40), n, font=P('b', 56), fill=INK)
        d.text((160, 28), a, font=P('b', 48), fill=INK); d.text((160, 96), b, font=P('m', 34), fill=SOFT)
        els.append(el(im, 90, 640 + i * 200, 1.4 + i * 1.6, 15, 'left'))
    els += cta_els(7.0, 15)
    render('reel-3-steps', 15, els, 0)

if __name__ == '__main__':
    feed()
    BG = background(W, H, 1180)
    BG.save(OUT + 'story-bg.jpg', quality=90)
    reel_calling(); reel_pov(); reel_steps()
