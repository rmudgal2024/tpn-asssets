"""Fresh TPN ads (25 Dec 2026): resale + new projects only, no rentals. Warm sunset style."""
import sys, types, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import warm as Wm
import beat
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/'); os.makedirs(OUT, exist_ok=True)
Wm.OUT = OUT
sys.modules['reels'] = types.SimpleNamespace(make_music=lambda p, d, s: beat.make(p, d, 116))
P, INK, GOLD, GOLD2, SOFT = Wm.P, Wm.INK, Wm.GOLD, Wm.GOLD2, Wm.SOFT
PHONE = Wm.PHONE


def logo(d, cx, y, s=1.0):
    w = int(230 * s); d.line([cx - w // 2, y + int(70 * s), cx, y, cx + w // 2, y + int(70 * s)], fill=GOLD2, width=max(3, int(7 * s)))
    q = int(12 * s); d.rectangle([cx - q, y + int(38 * s), cx + q, y + int(62 * s)], fill=GOLD2)
    f = P('b', int(64 * s)); y += int(84 * s)
    for t in ['THE PROP', 'NEGOTIATORS']:
        d.text((cx - d.textlength(t, font=f) / 2, y), t, font=f, fill=INK); y += int(68 * s)
    f2 = P('m', int(24 * s)); t = 'R E S A L E   ·   N E W   P R O J E C T S   ·   N R I'
    d.text((cx - d.textlength(t, font=f2) / 2, y + int(8 * s)), t, font=f2, fill=INK)
    return y + int(50 * s)


Wm.logo = logo


def center(d, t, f, y, W, fill=INK):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill); return y + int(f.size * 1.25)


def checks(im, items, y, W, size=40):
    """White rounded cards with a gold tick, one per line."""
    for t in items:
        f = P('b', size); tw = ImageDraw.Draw(im).textlength(t, font=f)
        cw = int(tw + 150); x = (W - cw) // 2; h = int(size * 2.0)
        card = Image.new('RGBA', (cw, h), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
        d.rounded_rectangle([0, 0, cw - 1, h - 1], h // 2, fill=(255, 255, 255, 228))
        r = h // 2 - 12; d.ellipse([16, 12, 16 + 2 * r, 12 + 2 * r], fill=GOLD)
        cxk, cyk = 16 + r, 12 + r
        d.line([cxk - r * 0.45, cyk, cxk - r * 0.1, cyk + r * 0.38, cxk + r * 0.5, cyk - r * 0.35], fill=INK, width=max(4, size // 8))
        d.text((32 + 2 * r, (h - size * 1.3) / 2), t, font=f, fill=INK)
        im.alpha_composite(card, (x, y)); y += h + 18
    return y


def poster(W, H, band, head, hl, sub, items, cta, s=1.0, top=40):
    im = Wm.background(W, H, band).convert('RGBA'); d = ImageDraw.Draw(im)
    y = logo(d, W // 2, top, 0.78 * s)
    y = center(d, head, P('b', int(84 * s)), y + 10, W)
    h = Wm.highlight(hl, P('bi', int(80 * s))); im.alpha_composite(h, ((W - h.width) // 2, y - 6))
    y += h.height + 4
    d = ImageDraw.Draw(im); y = center(d, sub, P('m', int(36 * s)), y + 6, W, SOFT)
    y = checks(im, items, y + 24, W, int(38 * s))
    bt = Wm.button(cta, P('b', int(44 * s))); by = H - bt.height - int(120 * s)
    im.alpha_composite(bt, ((W - bt.width) // 2, by))
    d = ImageDraw.Draw(im); f = P('m', int(30 * s)); t = f'WhatsApp {PHONE}  ·  thepropnegotiators.com'; tw = d.textlength(t, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 24, by + bt.height + 18, (W + tw) / 2 + 24, by + bt.height + 18 + f.size * 1.7], 26, fill=(255, 255, 255, 220))
    d.text(((W - tw) / 2, by + bt.height + 18 + f.size * 0.2), t, font=f, fill=INK)
    return im.convert('RGB')


ADS = {
    'ad-1-we-negotiate': dict(head='We Negotiate.', hl='You Buy.', sub='Resale & new homes across West Pune',
                              items=['Verified resale flats', 'New projects from trusted builders', 'Price negotiation + paperwork, done'],
                              cta='WhatsApp “HOME” to start'),
    'ad-2-sell-your-flat': dict(head='Selling your flat?', hl='Get the right price.', sub='Wakad · Baner · Tathawade · Punawale',
                                items=['Price set on real nearby deals', 'Serious, pre-checked buyers only', 'We negotiate, you approve'],
                                cta='WhatsApp “SELL” to start'),
    'ad-3-nri': dict(head='NRI? Your Pune home,', hl='handled from here.', sub='Dubai · London · USA · Singapore',
                     items=['Sell your Pune flat from abroad', 'Buy new projects in West Pune', 'Video walkthroughs on WhatsApp'],
                     cta='WhatsApp “NRI” to start'),
}


def stills():
    for name, a in ADS.items():
        poster(1080, 1350, 900, **a).save(OUT + name + '.jpg', quality=92)
    poster(1080, 1920, 1250, **ADS['ad-1-we-negotiate'], s=1.22, top=230).save(OUT + 'ad-story.jpg', quality=92)


def reel():
    Wm.BG = Wm.background(Wm.W, Wm.H, 1250)
    W = Wm.W; el, ti, cx = Wm.el, Wm.text_img, Wm.cx
    im = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); ly = logo(ImageDraw.Draw(im), W // 2, 10, 0.8); L = im.crop((0, 0, W, ly + 10))
    D = 13.0; els = [el(L, 0, 110, 0, D, 'rise')]
    # scene 1: hook
    a = ti('Buying a home', P('b', 96)); b = ti('in West Pune?', P('b', 96)); h = Wm.highlight('Don’t negotiate alone.', P('bi', 68))
    els += [el(a, cx(a), 480, 0.2, 3.4, 'rise'), el(b, cx(b), 600, 0.5, 3.4, 'rise'), el(h, cx(h), 760, 1.3, 3.4, 'pop')]
    # scene 2: brand promise
    a = ti('We Negotiate.', P('b', 120)); h = Wm.highlight('You Buy.', P('bi', 120))
    els += [el(a, cx(a), 500, 3.5, 6.2, 'left'), el(h, cx(h), 670, 4.0, 6.2, 'pop')]
    # scene 3: three services
    for i, (t1, t2) in enumerate([('Resale homes', 'verified flats, fair price'), ('New projects', 'trusted builders, best deal'), ('NRI buy & sell', 'handled while you’re abroad')]):
        c = Image.new('RGBA', (900, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        d.rounded_rectangle([0, 0, 899, 159], 30, fill=(255, 255, 255, 228)); d.ellipse([26, 30, 126, 130], fill=GOLD)
        n = str(i + 1); d.text((76 - d.textlength(n, font=P('b', 54)) / 2, 36), n, font=P('b', 54), fill=INK)
        d.text((156, 22), t1, font=P('b', 48), fill=INK); d.text((156, 90), t2, font=P('m', 34), fill=SOFT)
        els.append(el(c, 90, 470 + i * 190, 6.3 + i * 0.45, 9.6, 'left'))
    # scene 4: CTA
    a = ti('Tell us your budget.', P('b', 70)); b = ti('We’ll find + negotiate it.', P('b', 70))
    els += [el(a, cx(a), 520, 9.7, D, 'rise'), el(b, cx(b), 620, 9.9, D, 'rise')]
    bt = Wm.button('WhatsApp “HOME”', P('b', 54)); wa = ti(f'{PHONE}  ·  thepropnegotiators.com', P('b', 36))
    pill = Image.new('RGBA', (wa.width + 40, wa.height + 16), (0, 0, 0, 0)); ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], 30, fill=(255, 255, 255, 225)); pill.alpha_composite(wa, (20, 10))
    els += [el(bt, cx(bt), 800, 10.3, D, 'pulse'), el(pill, cx(pill), 960, 10.6, D, 'rise')]
    Wm.render('ad-reel-we-negotiate', D, els, 0)


if __name__ == '__main__':
    stills() if 'stills' in sys.argv else reel()
