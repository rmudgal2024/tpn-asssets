import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
SRC=os.environ.get('LISTING_SRC', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'posted-from-website/'))
ph=Image.open(SRC+'legacy-millennia-01.jpg').convert('RGB')
im=Image.new('RGBA',(W,H),(250,244,236,255))
top=ph.crop((0,0,1080,760)); im.paste(top,(0,0))
d=ImageDraw.Draw(im)
tag=Wm.highlight('FOR SALE · RESALE',P('b',34),angle=0); im.alpha_composite(tag,(40,40))
panel=Wm.background(W,H,1300).convert('RGBA').crop((0,0,W,H-700)); im.alpha_composite(panel,(0,700))
d=ImageDraw.Draw(im); d.rectangle([0,700,W,708],fill=GOLD)
y=text_block(im,'3 BHK in Legacy Millennia B',P('b',66),740,980)
d=ImageDraw.Draw(im); y=text_block(im,'Punawale, West Pune',P('m',40),y,900,SOFT)
h=fit_hl('₹95 Lakh · Ready to move in',72); im.alpha_composite(h,((W-h.width)//2,y+14)); y+=h.height+30
y=text_block(im,'Semi-furnished · Near Tathawade, Wakad & Hinjewadi',P('m',34),y,1000)
b=Wm.button('Swipe for photos',P('b',40)); im.alpha_composite(b,((W-b.width)//2,y+26))
im.convert('RGB').save(OUT+'w1-wed-legacy-01.jpg',quality=92)
import shutil
for i,n in enumerate(['01','02','03','04','05','06','08','09']):
    shutil.copy(SRC+f'legacy-millennia-{n}.jpg',OUT+f'w1-wed-legacy-{i+2:02d}.jpg')
cta('Want to see it this week?','We’ll negotiate the price.','HOME',10,10).save(OUT+'w1-wed-legacy-10.jpg',quality=92)
