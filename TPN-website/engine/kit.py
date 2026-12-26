"""Week 1 (28 Dec 2026 - 3 Jan 2027) content: carousels, insight card, 2 reels. Warm style."""
import sys, os, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ads as A
from ads import Wm, P, INK, GOLD, SOFT, PHONE
from PIL import Image, ImageDraw

OUT = os.environ.get('TPN_OUT', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out/')); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350


def base(band=1000):
    return Wm.background(W, H, band).convert('RGBA')


def small_logo(im, y=40, s=0.55):
    d = ImageDraw.Draw(im); return A.logo(d, W // 2, y, s)


def wrap_lines(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines


def text_block(im, text, f, y, maxw=900, fill=INK, center=True, lh=1.25):
    d = ImageDraw.Draw(im)
    for ln in wrap_lines(d, text, f, maxw):
        x = (W - d.textlength(ln, font=f)) / 2 if center else (W - maxw) / 2
        d.text((x, y), ln, font=f, fill=fill); y += int(f.size * lh)
    return y


def footer(im, n, total):
    d = ImageDraw.Draw(im); f = P('m', 26)
    t = f'{n}/{total}   ·   @thepropnegotiators'
    tw = d.textlength(t, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 22, H - 92, (W + tw) / 2 + 22, H - 44], 24, fill=(255, 255, 255, 215))
    d.text(((W - tw) / 2, H - 86), t, font=f, fill=INK)


def fit_hl(text, size, maxw=980):
    while True:
        h = Wm.highlight(text, P('bi', size))
        if h.width <= maxw or size < 40: return h
        size -= 4


def cover(head, hl, sub, total):
    im = base(1050); y = small_logo(im, 50, 0.6) + 90
    y = text_block(im, head, P('b', 88), y, 960)
    h = fit_hl(hl, 84); im.alpha_composite(h, ((W - h.width) // 2, y + 6)); y += h.height + 30
    y = text_block(im, sub, P('m', 42), y, 900, SOFT)
    b = Wm.button('Swipe to read', P('b', 40)); im.alpha_composite(b, ((W - b.width) // 2, y + 40))
    footer(im, 1, total); return im.convert('RGB')


def item(num, title, body, n, total):
    im = base(1120); y = small_logo(im, 40, 0.5) + 110
    d = ImageDraw.Draw(im); r = 80
    d.ellipse([W / 2 - r, y, W / 2 + r, y + 2 * r], fill=GOLD)
    f = P('b', 96); d.text((W / 2 - d.textlength(num, font=f) / 2, y + 14), num, font=f, fill=INK)
    y += 2 * r + 50
    y = text_block(im, title, P('b', 74), y, 960)
    # body card
    d = ImageDraw.Draw(im); fb = P('m', 46); lines = wrap_lines(d, body, fb, 840)
    ch = len(lines) * 62 + 80
    card = Image.new('RGBA', (900, ch), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle([0, 0, 899, ch - 1], 36, fill=(255, 255, 255, 228))
    im.alpha_composite(card, ((W - 900) // 2, y + 30))
    d = ImageDraw.Draw(im); yy = y + 30 + 40
    for ln in lines:
        d.text(((W - d.textlength(ln, font=fb)) / 2, yy), ln, font=fb, fill=INK); yy += 62
    footer(im, n, total); return im.convert('RGB')


def cta(head, hl, keyword, n, total, note=None):
    im = base(950); y = small_logo(im, 60, 0.7) + 90
    y = text_block(im, head, P('b', 80), y, 960)
    h = fit_hl(hl, 76); im.alpha_composite(h, ((W - h.width) // 2, y + 6)); y += h.height + 50
    b = Wm.button(f'WhatsApp “{keyword}”', P('b', 50)); im.alpha_composite(b, ((W - b.width) // 2, y))
    y += b.height + 24
    d = ImageDraw.Draw(im); f = P('b', 36); t = f'{PHONE}  ·  thepropnegotiators.com'; tw = d.textlength(t, font=f)
    d.rounded_rectangle([(W - tw) / 2 - 26, y, (W + tw) / 2 + 26, y + 64], 30, fill=(255, 255, 255, 225)); d.text(((W - tw) / 2, y + 10), t, font=f, fill=INK)
    if note: text_block(im, note, P('m', 28), y + 90, 900, SOFT)
    footer(im, n, total); return im.convert('RGB')


def carousel(name, cov, items, cta_args):
    total = len(items) + 2
    slides = [cover(*cov, total)] + [item(str(i + 1), t, b, i + 2, total) for i, (t, b) in enumerate(items)] + [cta(*cta_args[:3], total, total, *(cta_args[3:]))]
    for i, s in enumerate(slides): s.save(f'{OUT}{name}-{i + 1:02d}.jpg', quality=92)
    return len(slides)


def build():
    carousel('w1-mon-token-papers',
             ('Paying a token on a resale flat?', 'Check these 5 papers first.', 'Save this before your next site visit', ),
             [('Sale deed + Index II', 'Proves the seller really owns the flat, with the full chain of earlier agreements.'),
              ('Occupation Certificate (OC)', 'Proves the building is legal to live in. No OC means trouble with loans and resale.'),
              ('Share certificate + society NOC', 'Shows the flat is in the seller’s name in the society, and the society has no objection.'),
              ('Loan closure plan', 'If the seller has a home loan, agree in writing how it gets closed from your payment.'),
              ('Bills paid, token terms in writing', 'Property tax and electricity paid up. Token by bank transfer, with what happens if papers fail.')],
             ('We check all 5', 'before you pay.', 'HOME'))
    carousel('w1-thu-seller-mistakes',
             ('Selling your flat in 2027?', '3 mistakes that cost lakhs.', 'For owners in West Pune'),
             [('Pricing from portal ads', 'Ads show asking prices, not what flats sold for. We price on real nearby deals.'),
              ('Letting every visitor in', 'Ten visits, zero offers. We check budget and loan before anyone sees your flat.'),
              ('Negotiating alone', 'Buyers come prepared to haggle. We negotiate for you, and you approve every offer.')],
             ('Sell at the right price,', 'not the first price.', 'SELL'))
    carousel('w1-sat-nri-4-steps',
             ('Living in Dubai,', 'buying in Pune?', 'Your next home in 4 steps, from anywhere'),
             [('Tell us what you want', 'WhatsApp your area, budget, BHK and timeline. One person handles you end to end.'),
              ('See homes on live video', 'We walk the shortlisted flats and projects with you on WhatsApp video.'),
              ('We check and negotiate', 'Papers and MahaRERA checked, price negotiated, before you commit anything.'),
              ('Sign your way', 'Sign on your next visit, or through a power of attorney. Ask your CA about tax.')],
             ('Buy in Pune', 'without flying in.', 'NRI', 'General information, not legal or tax advice.'))
    # insight card (single image)
    im = base(1080); y = small_logo(im, 50, 0.6) + 30
    y = text_block(im, 'Pune, first half of 2026', P('m', 40), y, 900, SOFT)
    d = ImageDraw.Draw(im)
    for i, (num, lab) in enumerate([('31,116', 'homes launched'), ('24,890', 'homes sold')]):
        cx = W / 4 + i * W / 2; f = P('b', 96)
        d.text((cx - d.textlength(num, font=f) / 2, y + 30), num, font=f, fill=INK)
        d.text((cx - d.textlength(lab, font=P('m', 36)) / 2, y + 160), lab, font=P('m', 36), fill=SOFT)
    y += 250
    h = Wm.highlight('More homes than buyers', P('bi', 62)); im.alpha_composite(h, ((W - h.width) // 2, y)); y += h.height + 20
    y = text_block(im, 'That means more room to negotiate on new projects. Ask before you book.', P('b', 44), y, 900)
    b = Wm.button('WhatsApp “NEW”', P('b', 44)); im.alpha_composite(b, ((W - b.width) // 2, y + 30))
    text_block(im, 'Source: Knight Frank India, India Real Estate H1 2026', P('m', 26), H - 140, 900, SOFT)
    im.convert('RGB').save(OUT + 'w1-sun-insight.jpg', quality=92)


def reels():
    el, ti, cx = Wm.el, Wm.text_img, Wm.cx
    Wm.BG = Wm.background(Wm.W, Wm.H, 1250); Wm.OUT = OUT
    im = Image.new('RGBA', (Wm.W, 400), (0, 0, 0, 0)); ly = A.logo(ImageDraw.Draw(im), Wm.W // 2, 10, 0.8); L = im.crop((0, 0, Wm.W, ly + 10))

    def cta_els(t0, D, kw):
        bt = Wm.button(f'WhatsApp “{kw}”', P('b', 54)); wa = ti(f'{PHONE}  ·  thepropnegotiators.com', P('b', 36))
        pill = Image.new('RGBA', (wa.width + 40, wa.height + 16), (0, 0, 0, 0)); ImageDraw.Draw(pill).rounded_rectangle([0, 0, pill.width - 1, pill.height - 1], 30, fill=(255, 255, 255, 225)); pill.alpha_composite(wa, (20, 10))
        return [el(bt, cx(bt), 820, t0, D, 'pulse'), el(pill, cx(pill), 980, t0 + 0.3, D, 'rise')]

    # Tue: asking price
    D = 13.0; e = [el(L, 0, 110, 0, D, 'rise')]
    a = ti('The asking price', P('b', 100)); b = Wm.highlight('is not the price.', P('bi', 96))
    e += [el(a, cx(a), 500, 0.2, 3.3, 'rise'), el(b, cx(b), 640, 0.7, 3.3, 'pop')]
    a = ti('Pune sellers often list', P('b', 66)); b = Wm.highlight('5–8% above', P('bi', 84)); c = ti('their real target price', P('b', 66))
    e += [el(a, cx(a), 480, 3.4, 6.6, 'rise'), el(b, cx(b), 580, 3.8, 6.6, 'pop'), el(c, cx(c), 740, 4.2, 6.6, 'rise')]
    a = ti('On a ₹90 L flat that’s', P('b', 66)); b = Wm.highlight('up to ₹7 L of room', P('bi', 84)); c = ti('Someone should win it for you.', P('b', 56))
    e += [el(a, cx(a), 480, 6.7, 9.6, 'rise'), el(b, cx(b), 580, 7.1, 9.6, 'pop'), el(c, cx(c), 750, 7.6, 9.6, 'rise')]
    a = ti('We Negotiate.', P('b', 104)); b = Wm.highlight('You Buy.', P('bi', 104))
    e += [el(a, cx(a), 480, 9.7, D, 'left'), el(b, cx(b), 630, 10.0, D, 'pop')]
    e += cta_els(10.6, D, 'HOME')
    Wm.render('w1-tue-asking-price-reel', D, e, 0)

    if 'tue' in sys.argv: return
    # Fri: 2027 resolution
    D = 12.0; e = [el(L, 0, 110, 0, D, 'rise')]
    a = ti('2027 resolution:', P('b', 96)); b = Wm.highlight('Don’t buy a home', P('bi', 86)); c = Wm.highlight('without negotiating.', P('bi', 86))
    e += [el(a, cx(a), 480, 0.2, 4.0, 'rise'), el(b, cx(b), 620, 0.8, 4.0, 'pop'), el(c, cx(c), 760, 1.3, 4.0, 'pop')]
    for i, (t1, t2) in enumerate([('Resale homes', 'papers checked, price negotiated'), ('New projects', 'the best deal we can get'), ('NRIs', 'buy or sell from abroad')]):
        cimg = Image.new('RGBA', (900, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(cimg)
        d.rounded_rectangle([0, 0, 899, 159], 30, fill=(255, 255, 255, 228)); d.ellipse([26, 30, 126, 130], fill=GOLD)
        n = str(i + 1); d.text((76 - d.textlength(n, font=P('b', 54)) / 2, 36), n, font=P('b', 54), fill=INK)
        d.text((156, 22), t1, font=P('b', 48), fill=INK); d.text((156, 90), t2, font=P('m', 34), fill=SOFT)
        e.append(el(cimg, 90, 470 + i * 190, 4.1 + i * 0.45, 7.8, 'left'))
    a = ti('Tell us your budget once.', P('b', 70)); b = ti('We’ll find + negotiate it.', P('b', 70))
    e += [el(a, cx(a), 520, 7.9, D, 'rise'), el(b, cx(b), 620, 8.1, D, 'rise')]
    e += cta_els(8.6, D, 'HOME')
    Wm.render('w1-fri-2027-reel', D, e, 1)


if __name__ == '__main__':
    build() if 'stills' in sys.argv else reels()
