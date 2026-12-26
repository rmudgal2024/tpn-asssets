import sys,numpy as np,wave
from scipy.signal import lfilter,butter,sosfilt
SR=44100;rg=np.random.default_rng(5)
class Mix:
    def __init__(s,D):s.D=D;s.n=int(D*SR);s.L=np.zeros(s.n+SR*4);s.R=s.L.copy()
    def add(s,t,x,g=1,p=0):
        i=int(t*SR)
        if i<0 or i>=s.n:return
        x=x[:len(s.L)-i];s.L[i:i+len(x)]+=x*g*np.sqrt((1-p)/2)*1.41;s.R[i:i+len(x)]+=x*g*np.sqrt((1+p)/2)*1.41
    def save(s,f,rev=.12,drive=1.1):
        o=[]
        for c,ds in((s.L,(1557,1617,1491)),(s.R,(1580,1640,1511))):
            w=sum(lfilter([1],np.r_[1,np.zeros(d-1),-.72],c) for d in ds)/3;o.append(c+rev*lp(w,3800))
        o=np.stack(o,1)[:s.n];o/=np.percentile(abs(o),99.7)+1e-9;o=np.tanh(o*drive*.8);t=np.arange(s.n)/SR;o*=np.clip((s.D-t)/.7,0,1)[:,None];o*=.89/abs(o).max()
        w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes());w.close()
T=lambda d:np.arange(int(d*SR))/SR
m=lambda n:440*2**((n-69)/12)
def lp(x,f):return sosfilt(butter(2,f,fs=SR,output='sos'),x)
def hp(x,f):return sosfilt(butter(2,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
N=lambda d:rg.standard_normal(int(d*SR))
def pluck(n,d=1.2,br=.5,damp=.996):
    P=int(SR/m(n));e=np.zeros(int(d*SR));b=N(.1)[:P];b=lp(b,1000+9000*br);e[:P]=b/abs(b).max();y=lfilter([1],np.r_[1,np.zeros(P-1),-damp*.5,-damp*.5],e);return y*np.clip((d-T(d)[:len(y)])/.05,0,1)
def marimba(n,d=.7):t=T(d);f=m(n);return np.sin(2*np.pi*f*t)*np.exp(-t*8)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*50)
def piano(n,d=2):t=T(d);f=m(n);return sum(a*np.sin(2*np.pi*f*k*(1+.0004*k*k)*t)*np.exp(-t*(1.6+k*.9)) for k,a in enumerate([1,.55,.3,.18,.1,.06],1))*np.clip(t/.004,0,1)
def ep(n,d=1.6):t=T(d);f=m(n);return np.sin(2*np.pi*f*t+1.6*np.exp(-t*5)*np.sin(2*np.pi*f*t))*np.exp(-t*2.6)*(1+.18*np.sin(2*np.pi*5*t))
def bass(n,d=.4,g=.5):t=T(d);f=m(n);x=np.sin(2*np.pi*f*t)+g*np.sign(np.sin(2*np.pi*f*t))*.4;return lp(x,700)*np.exp(-t*4)*np.clip(t/.004,0,1)*np.clip((d-t)/.03,0,1)
def saw(n,d=.3,fc=2500):t=T(d);f=m(n);x=sum(2*((f*q*t)%1)-1 for q in(1,1.006,.994))/3;return lp(x,fc)*np.clip(t/.004,0,1)*np.exp(-t*5)*np.clip((d-t)/.03,0,1)
def kick(f=48,d=.35):t=T(d);return np.sin(2*np.pi*(f*t+2.6*(1-np.exp(-t*35))))*np.exp(-t*10)
def snare(d=.22):t=T(d);return hp(N(d),1200)[:len(t)]*np.exp(-t*20)*.6+np.sin(2*np.pi*190*t)*np.exp(-t*26)*.6
def clap(d=.25):t=T(d);x=bp(N(d),900,3800)[:len(t)];e=sum(np.exp(-np.clip(t-a,0,9)*60)*(t>=a) for a in(0,.011,.022))+np.exp(-t*18)*.5;return x*e*1.4
def snap(d=.1):t=T(d);return bp(N(d),1800,5200)[:len(t)]*np.exp(-t*55)*3
def hat(d=.05,o=0):d=.25 if o else d;t=T(d);return hp(N(d),7500)[:len(t)]*np.exp(-t*(16 if o else 75))
def shaker(d=.09):t=T(d);return hp(N(d),5000)[:len(t)]*np.sin(np.pi*t/d)**2
def dum(d=.5):t=T(d);return np.sin(2*np.pi*(86*t+1.0*(1-np.exp(-t*25))))*np.exp(-t*9)
def tek(d=.12):t=T(d);return (np.sin(2*np.pi*620*t)*.5+bp(N(d),1500,5000)[:len(t)]*1.4)*np.exp(-t*45)
def whistle(n,d,n2=None):t=T(d);f=m(n)*np.ones(len(t));f=f*(1+.007*np.sin(2*np.pi*5.4*t)*np.clip(t/.25,0,1));
def _wh(n,d,fr=None):
    t=T(d);f0=m(n);f=f0*(1+.007*np.sin(2*np.pi*5.4*t)*np.clip(t/.25,0,1))
    if fr is not None:f=f*2**(((fr-n)/12)*np.exp(-t*22))
    ph=2*np.pi*np.cumsum(f)/SR;return (np.sin(ph)+.06*np.sin(2*ph)+.03*bp(N(d),f0*.8,f0*1.3)[:len(t)])*np.clip(t/.04,0,1)*np.clip((d-t)/.09,0,1)
whistle=_wh
def pad(ns,d,fc=1400):t=T(d);x=sum(np.sin(2*np.pi*m(n)*q*t+n)+.4*np.sin(4*np.pi*m(n)*q*t) for n in ns for q in(1,1.004));return lp(x,fc)*np.clip(t/.5,0,1)*np.clip((d-t)/.6,0,1)/len(ns)
def whoosh(d=.5):t=T(d);k=t/d;x=N(d)[:len(t)];return (lp(x,900)*2.5*(1-k)+hp(x,2500)*.4*k)*np.sin(np.pi*k)**2
def thud(f=60):t=T(.35);return np.sin(2*np.pi*(f*t+1.5*(1-np.exp(-t*40))))*np.exp(-t*13)+lp(N(.35),1800)[:len(t)]*np.exp(-t*50)
def pop(f=500):t=T(.12);return np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t*32)
def ding(n=88,d=1.2):t=T(d);f=m(n);return np.sin(2*np.pi*f*t)*np.exp(-t*4)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*9)
def click():t=T(.03);return hp(N(.03),2500)[:len(t)]*np.exp(-t*260)
# ---------------------------------------------------------------- eight different tracks
def city(D):   # curious marimba + shaker, 6/8 feel, 108
    M=Mix(D);b=60/108;pr=[[60,64,67,71],[57,60,64,67],[65,69,72,76],[55,59,62,65]];t=0;i=0
    while t<D-1:
        c=pr[(i//4)%4]
        for k,(q,n) in enumerate([(0,0),(.33,2),(.66,1),(1,3),(1.33,2),(1.66,1)]):
            if i%2==0:M.add(t+q*b,marimba(c[n]+(12 if (i//8)%2 and k%3==0 else 0)),.5,(-1)**k*.45)
        M.add(t,bass(c[0]-24,.5,.2),.55 if i%2==0 else 0);[M.add(t+q*b,shaker(),.10,.3) for q in(0,.33,.66)]
        if t>6.2:M.add(t,kick(),.6);M.add(t+b*.5,snap(),.12);(i%2) and M.add(t,clap(),.22)
        t+=b;i+=1
    for k in range(24):M.add(1.7+k*.054,click(),.5)
    for a in(3.5,4.1,4.7):M.add(a,bass(43,.35,1),.9);M.add(a,thud(70),.5)
    M.add(5.6,whoosh(.9),.7);[M.add(6.9+k*.35,marimba(72+k*4,1),.9) or M.add(7.55+k*.35,ding(84+k*4),.35) for k in range(3)];M.add(10.4,whoosh(.6),.5);M.add(11.6,ding(91),.4);return M,.16
def tag(D):    # sunny ukulele, finger snaps, 116
    M=Mix(D);b=60/116;ch=[[67,71,74,79],[64,67,71,76],[60,67,72,76],[62,66,69,74]];t=0;i=0
    while t<D-.8:
        c=ch[(i//4)%4]
        for q,dn,g in((0,1,.5),(.5,0,.28),(.75,1,.36)):
            for k,n in enumerate(c if dn else c[::-1]):M.add(t+q*b+k*.011,pluck(n,.8,.55,.992),g*.6,(k-1.5)*.2)
        if i%2:M.add(t,snap(),.45);M.add(t+.012,snap(),.3,.4)
        if i%4==0 or i%4==2:M.add(t,kick(55),.5)
        if t>4.4:M.add(t+b*.5,shaker(),.14);M.add(t,bass(c[0]-24,.35,.1),.45)
        t+=b;i+=1
    mel=[(0,83),(.5,79),(1,81),(1.5,83),(2,86),(3,83)];[M.add(4.65+r*4*b*2+q*b,whistle(n,.42*b*(1 if q!=3 else 2)),.22,.2) for r in range(3) for q,n in mel if 4.65+r*8*b+q*b<D-1.2]
    for a in(2.45,8.3):M.add(a,whoosh(.6),.5)
    for a in(4.62,6.32):M.add(a,thud(),1);[M.add(a+.05*k,click(),.5) for k in range(14)];M.add(a+.7,ding(91),.35);M.add(a+.78,ding(95),.3)
    M.add(12.1,ding(86),.4);return M,.10
def cards(D):  # cheeky funk: slap bass, clav, claps, 112
    M=Mix(D);b=60/112;L=[(0,36),(.75,36),(1.25,48),(1.5,39),(2,41),(2.75,41),(3.25,53),(3.5,43)];t=0;i=0
    while t<D-1:
        up=5 if (i//2)%4==3 else 0
        for q,n in L:M.add(t+q*b,bass(n+up,.24,1.2),.85);(n>45) and M.add(t+q*b,pluck(n+up,.2,1,.97),.5)
        for q in(0,1.75,2.5):M.add(t+q*b,kick(52),.85)
        for q in(1,3):M.add(t+q*b,clap(),.5);M.add(t+q*b,snare(),.3)
        for q in np.arange(0,4,.5):M.add(t+(q+(.06 if q%1 else 0))*b,hat(),.13,.3)
        for q in(.5,1.5,2.25,3.75):[M.add(t+q*b,saw(n+up,.11,3200),.13,-.35) for n in(63,67,70)]
        t+=4*b;i+=1
    for a in(1.9,3.05,4.2):[M.add(a+k*.13+.1,snare(.09),.5,(k-1)*.4) for k in range(3)]
    for a in(5.0,5.25,5.5):M.add(a+.1,thud(50),1.5);M.add(a+.1,clap(),.6)
    M.add(6.6,whoosh(.7),.9);M.add(7.45,thud(45),1.2);[M.add(8.05+k*.4,ding(84+k*3,.6),.4) for k in range(3)];M.add(12.05,ding(91),.4);return M,.07
def phone(D):  # dreamy lo-fi, soft trap hats, 84
    M=Mix(D);b=60/84;ch=[[53,60,64,69],[52,59,62,67],[50,57,60,65],[55,58,62,65]];t=0;i=0
    while t<D-.6:
        c=ch[i%4];[M.add(t+k*.02,ep(n+12,2.2),.26,(k-1.5)*.25) for k,n in enumerate(c)];[M.add(t+1.5*b,ep(n+12,1),.13) for n in c[1:]]
        M.add(t,kick(44,.6),.95);M.add(t+1.25*b,kick(44,.5),.6);M.add(t+b,snare(),.42);M.add(t+b,snap(),.2);M.add(t,bass(c[0]-12,.9,.1),.6)
        for q in np.arange(0,2,.25):M.add(t+(q+(.04 if int(q*4)%2 else 0))*b,hat(),.13 if q%.5==0 else .07,.25)
        if i%2:[M.add(t+(1.5+k/12)*b,hat(),.09,-.3) for k in range(6)]
        t+=2*b;i+=1
    x=lp(N(D),5000);M.add(0,x*(rg.random(len(x))>.9994)*9,.12)
    M.add(2.9,whoosh(.6),.5);[M.add(a,pop(420),.5) for a in(3.4,5.1,6.8)];[M.add(3.8+k*.42+rg.random()*.1,pop(700+rg.random()*600),.16,rg.random()-.5) for k in range(16)]
    [M.add(9.6+k*.14,ep(77+[0,4,7,12][k],1.3),.25) for k in range(4)];M.add(12.5,ding(86),.25);return M,.22
def chat(D):   # tender piano that opens up, message pops, 76
    M=Mix(D);b=60/76;ch=[[45,60,64,69],[41,57,60,65],[48,60,64,67],[43,59,62,67]];t=0;i=0
    while t<D-.8:
        c=ch[(i//4)%4];q=i%4
        if q==0:M.add(t,piano(c[0],3),.5);M.add(t,piano(c[0]+12,2.5),.22)
        M.add(t,piano([c[1],c[2],c[3],c[2]][q]+(12 if t>9.5 else 0),2),.34,.15);M.add(t+b/2,piano([c[3],c[1],c[2],c[3]][q],1.6),.2,-.2)
        if t>9.5:M.add(t,kick(46),.6);(q%2) and M.add(t,clap(),.2);M.add(t+b/2,shaker(),.12);q==0 and [M.add(t,pad([n+12 for n in c[1:]],4*b),.35)]
        t+=b;i+=1
    for a,me in((0,1),(.95,1),(2.5,0),(3.5,0),(4.5,1),(5.9,0),(6.9,1),(8.0,0)):M.add(a+.05,pop(620 if me else 420),.55,.4 if me else -.4)
    M.add(1.15,click(),.8);M.add(1.18,pluck(76,.5,1,.98),.35);[M.add(a+k*.1,click(),.16) for a in(1.9,3.05,5.4,7.5) for k in range(5)]
    M.add(9.2,whoosh(.6),.7);[M.add(9.78+k*.17,thud(55),.8) for k in range(3)];M.add(13.1,ding(88),.35);return M,.28
def camera(D): # bright house, organ stabs, 124
    M=Mix(D);b=60/124;ch=[[57,60,64,67],[57,60,64,67],[53,57,60,64],[55,59,62,65]];t0=1.22;[M.add(1.22-k*b,hat(),.25) for k in(1,2)];t=t0;i=0
    while t<D-.7:
        c=ch[(i//4)%4];M.add(t,kick(50),1);M.add(t+b/2,hat(o=1),.22);i%2 and M.add(t,clap(),.45);[M.add(t+q*b,shaker(),.08,.3) for q in(0,.25,.5,.75)]
        for q in((0,.75) if i%2==0 else (.5,)):
            for n in c:M.add(t+q*b,saw(n+12,.16,3600 if t>3.2 else 1200),.15,(n%5-2)*.15)
        M.add(t+b/2,bass(c[0]-24,.2,.9),.7);M.add(t+.75*b,bass(c[0]-12,.12,.9),.4);t+=b;i+=1
    for a in(1.22,3.07):x=hp(N(.14),900);M.add(a,x*np.exp(-T(.14)[:len(x)]*48),2.2);M.add(a,thud(110),.8)
    for k in range(11):M.add(3.5+k*.12,thud(90+k*8),.35,(k%3-1)*.4)
    for a in(5.9,8.2):M.add(a,click(),1.2);M.add(a+.05,click(),.9);M.add(a,ding(98,.5),.2)
    M.add(10.5,whoosh(.5),.6);M.add(11.9,ding(88),.35);return M,.09
def board(D):  # dusty western: whistle, guitar, tumbleweed, 92
    M=Mix(D);b=60/92;ch=[[45,52,57,60,64],[43,50,55,59,62],[41,48,53,57,60],[40,47,52,56,59]];t=0;i=0
    while t<6.0:
        c=ch[(i//4)%4];M.add(t,pluck(c[0] if i%2==0 else c[1],1.4,.35,.997),.6);[M.add(t+(q+.02)*b,pluck(c[2+k],.9,.5,.995),.3,.3-.3*k) for k,q in enumerate((.33,.5,.75))];i%2 and M.add(t+b/2,snap(),.1);t+=b;i+=1
    for a,n,d,f in((.3,76,.9,71),(1.35,74,.3,None),(1.68,72,.3,None),(2.0,74,.9,72),(3.0,71,1.1,67),(4.3,76,.45,None),(4.8,74,.45,None),(5.25,69,.6,71)):M.add(a,whistle(n,d,f),.34,.1)
    x=bp(N(6.2),250,700);tt=T(6.2)[:len(x)];M.add(0,x*(.5+.5*np.sin(tt*1.4)),.35)
    [M.add(1.2+i*.85+k*.17,thud(120),.16,.6-k*.12) for i in range(5) for k in range(4)];M.add(5.75,whoosh(.5),.6);M.add(6.2,thud(42),1.5);M.add(7.0,thud(60),1.2)
    t=6.63;i=0;c2=[[48,55,60,64,67],[43,50,55,59,62],[45,52,57,60,64],[41,48,53,57,60]]
    while t<D-.8:
        c=c2[(i//4)%4];M.add(t,kick(55),.8);M.add(t+b/2,snare(.14),.35);[M.add(t+q*b,pluck(c[1+(k+i)%4]+12,.6,.8,.99),.3,(-1)**k*.4) for k,q in enumerate((0,.25,.5,.75))];M.add(t,pluck(c[0],1,.4,.996),.6);i%2 and M.add(t,clap(),.3);t+=b;i+=1
    for k,(q,n) in enumerate([(0,79),(1,76),(1.5,79),(2,84),(4,83),(5,79),(6,81),(8,84),(9,83),(10,84)]):
        a=8.0+q*b/1.0
        if a<D-1:M.add(a,whistle(n,b*.9),.26)
    M.add(9.55,whoosh(.6),.5);M.add(10.2,ding(84),.5);M.add(10.3,ding(91),.4);M.add(13.2,ding(88),.3);return M,.18
def flight(D): # oud line and darbuka, warms into tabla + strings for Pune, 100
    M=Mix(D);b=60/100;sc=[50,51,54,55,57,58,60,62,63,66];oud=[(0,4),(.5,3),(.75,4),(1,5),(1.5,4),(2,3),(2.5,2),(3,1),(3.5,0),(4,2),(4.5,3),(5,4),(5.5,6),(6,5),(6.5,4),(7,2),(7.5,0)]
    pat=[(0,1),(.5,0),(1.25,0),(1.5,1),(2,1),(2.5,0),(3,0),(3.25,0),(3.5,0)];t=0;i=0
    while t<D-.8:
        late=t>8.4
        for q,k in pat:M.add(t+q*b,dum() if k else tek(),.75 if k else .3,.15 if k else -.25)
        M.add(t,bass(38 if not late else [38,43,45,38][i%4],.9,.1),.4);[M.add(t+q*b,shaker(),.07,.4) for q in np.arange(0,4,.5)]
        if not late and i%2==0:
            for q,n in oud:M.add(t+q*b,pluck(sc[n]+12,.9,.75,.993),.55,.1);M.add(t+q*b+.07,pluck(sc[n]+12,.4,.6,.985),.16,.3)
        if late:
            c=[[62,66,69],[59,62,67],[57,61,64],[62,66,69]][i%4];M.add(t,pad([n for n in c]+[c[0]+12],4*b),.55)
            for q,n in enumerate([0,1,2,1,2,1,0,2]):M.add(t+q*b/2,pluck(c[n]+12,1,.9,.996),.42,(-1)**q*.35)
        t+=4*b;i+=1
    M.add(0,pad([38,50,57],9),.35);M.add(.1,whoosh(1.5),.5);M.add(2.6,whoosh(1.2),.35)
    x=lp(N(5),900);tt=T(5)[:len(x)];M.add(3.6,x*np.sin(np.pi*tt/5)**2*(.6+.4*np.sin(tt*2.2)),.7)
    for k in range(3):M.add(4.5+k*1.2+.08,thud(75),1.2);M.add(4.56+k*1.2,click(),.8)
    [M.add(8.9+k*.14,marimba(74+[0,4,7,9,12][k]),.35) for k in range(5)];M.add(9.9,whoosh(1.0),.5);M.add(12.8,ding(86),.35);return M,.2
def brass(n,d=.25,fall=0):
    t=T(d);f=m(n)*(1+.006*np.sin(2*np.pi*6*t)*np.clip(t/.2,0,1))*2**(-fall*np.clip((t-d*.4)/d,0,1)/12*5);ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph)/k*np.exp(-k*.12)*np.clip(t*(28/k)+.15,0,1) for k in range(1,12));return x*np.clip(t/.018,0,1)*np.clip((d-t)/.05,0,1)
def surf(n,d=.5,trem=0):
    x=pluck(n,d,1,.994);x=np.tanh(x*2.2);t=T(d)[:len(x)];return x*(1-.45*(.5+.5*np.sin(2*np.pi*7*t)))
def b808(n,d=.8,n2=None):t=T(d);f=m(n)*np.ones(len(t));f=f*(1+3*np.exp(-t*60));f=f if n2 is None else f*2**((n2-n)/12*np.clip((t-d*.5)/(d*.2),0,1));return np.tanh(np.sin(2*np.pi*np.cumsum(f)/SR)*1.9)*np.exp(-t*2.2)*np.clip((d-t)/.05,0,1)
def megaphone(D): # shy pizzicato, then a full brass swing, 138
    M=Mix(D);b=60/138;t=0;i=0;w=[64,None,63,64,None,60,None,57]
    while t<3.9:
        n=w[i%8];n and M.add(t,pluck(n,.25,.4,.97),.45,(-1)**i*.3);i%4==0 and M.add(t,bass(45,.2,0),.3);t+=b;i+=1
    [M.add(1.35+k*.075,pop(760+rg.random()*160),.10) for k in range(18)];[M.add(3.75+k*.045,snare(.08),.08+k*.05) for k in range(12)]
    ch=[[57,60,64,67],[62,65,69,72],[55,59,62,65],[60,64,67,71]];t=4.3;i=0
    while t<D-.8:
        c=ch[(i//4)%4];M.add(t,pluck([c[0],c[1],c[2],c[1]][i%4]-24+12,.5,.3,.99),.9);M.add(t,hat(o=0),.25,.3);M.add(t+b*.66,hat(),.18,.3);i%2 and M.add(t,snare(),.4);i%2==0 and M.add(t,kick(58),.6)
        if i%4==0:[M.add(t+.0,brass(n,.16),.17,(k-1.5)*.25) for k,n in enumerate(c)]
        if i%4==1:[M.add(t+b*.66,brass(n+(3 if k==3 else 0),.32,1),.17,(k-1.5)*.25) for k,n in enumerate(c)]
        t+=b;i+=1
    for a in(4.3,5.0,5.7):M.add(a,thud(55),1.3);[M.add(a,brass(n,.4,.6),.24,(k-1.5)*.2) for k,n in enumerate([60,64,69,72,76])]
    for a in(7.2,8.6):M.add(a,thud(70),1);[M.add(a+k*.05,ding(84+k*4,.6),.25) for k in range(3)]
    M.add(10.8,whoosh(.5),.6);[M.add(11.05,brass(n,.9,.3),.2) for n in(57,64,69,73,76,81)];return M,.13
def plan(D):   # bossa nova, nylon guitar and brushes, 126
    M=Mix(D);b=60/126;ch=[[45,55,60,64,71],[50,57,60,65,69],[43,53,59,62,69],[48,55,59,64,67]];t=0;i=0
    while t<D-.8:
        c=ch[(i//4)%4];q=i%4
        if q in(0,2):M.add(t,pluck(c[0] if q==0 else c[0]+7,.8,.25,.994),.6);M.add(t,kick(50),.35)
        for s_ in {0:(0,),1:(.0,.5),2:(.5,),3:(0,.5)}[q]:[M.add(t+s_*b+k*.006,pluck(n,.45,.35,.988),.24,(k-1)*.2) for k,n in enumerate(c[1:])]
        x=hp(N(.16),3500);M.add(t,x*np.sin(np.pi*T(.16)[:len(x)]/.16)**2,.10,.35);M.add(t+b/2,x*np.exp(-T(.16)[:len(x)]*30),.07,-.35);(i%8 in(0,3,6)) and M.add(t,snap(.05),.22,.2)
        t+=b;i+=1
    for a,b_ in((.35,2.05),(2.05,3.6),(5.0,5.9),(5.9,6.6)):x=bp(N(b_-a),1800,6500);tt=T(b_-a)[:len(x)];M.add(a,x*(.4+.6*abs(np.sin(tt*17))),.16,-.2)
    fl=[(4.6,76,.5),(5.1,79,.5),(5.6,83,.9),(7.1,81,.4),(7.55,79,.4),(8.0,76,.9),(9.0,74,.4),(9.45,76,.4),(9.9,71,1.0),(11.5,79,.4),(11.95,83,.4),(12.4,84,1.4)];[M.add(a,whistle(n-0,d)*.9,.17,.15) for a,n,d in fl]
    for a in(7.4,8.2,9.0):M.add(a+.05,thud(130),.35);M.add(a+.05,click(),.5)
    M.add(12.65,ding(88),.3);return M,.2
def micro(D):  # hip-hop 808s, vocal-like stabs and claps, 95
    M=Mix(D);b=60/95;t=0;i=0;[M.add(k*.5,click(),.6) for k in range(3)];M.add(.3,ding(96,.4),.25);M.add(1.5,whoosh(1.2),1);t=2.75
    pat=[(0,33,.7),(.75,33,.3),(1.5,36,.5),(2.5,33,.6),(3.25,28,.5)]
    while t<D-.7:
        for q,n,d in pat:M.add(t+q*b,b808(n,d*1.3),.75);M.add(t+q*b,kick(55,.2),.5)
        for q in(1,3):M.add(t+q*b,clap(),.75);M.add(t+q*b,snare(),.35)
        for q in np.arange(0,4,.25):M.add(t+q*b,hat(),.16 if q%.5==0 else .08,.3)
        for k in range(6):M.add(t+(3.5+k/12)*b,hat(),.13,-.3)
        for q,n in((0,69),(.5,72),(1.25,69),(2.0,76),(2.75,74)):M.add(t+q*b,bp(saw(n,.16,4200),600,2600),.55,(-1)**int(q*4)*.4)
        if i%2:M.add(t+3*b,b808(45,.6,33),.4)
        t+=4*b;i+=1
    for a in(3.0,3.2,4.1,4.5,5.6,5.95,6.3,6.65,7.0,7.15,7.3,8.4,8.95,9.5,10.05,11.0,11.18):M.add(a,thud(65),.8);M.add(a,click(),.6)
    M.add(4.1,whoosh(.3),.8);M.add(11.6,ding(86),.35);return M,.06
def crane(D):  # bright electro arps with construction hits, 120
    M=Mix(D);b=.5;ch=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]];t=0;i=0
    while t<D-.8:
        c=ch[(i//4)%4];up=t>2.4;[M.add(t+k*b/4,saw(c[(k+i*4)%4]+12*(1+(k%3==0)),.13,900+min(4200,t*420)),.16,(-1)**k*.45) for k in range(4)]
        M.add(t,bass(c[0]-24,.22,1),.55);M.add(t+b/2,bass(c[0]-12,.18,1),.4)
        if up:M.add(t,kick(50),.9);M.add(t+b/2,hat(o=1),.14);i%2 and M.add(t,clap(),.4)
        i%4==0 and M.add(t,pad(c,2.0,1800),.4);t+=b;i+=1
    for k,a in enumerate((2.5,4.5,6.5,8.4)):
        tt=T(.8);M.add(a,lp(np.sign(np.sin(2*np.pi*(70+45*tt)*tt)),900)*np.sin(np.pi*tt/.8),.12);L=a+.95;M.add(L,thud(42),1.9);M.add(L,thud(90),1);x=T(.9);M.add(L,sum(np.sin(2*np.pi*f*x)*np.exp(-x*r) for f,r in((523,7),(1187,10),(1960,14)))*.4,.5,.2);M.add(L+.05,lp(N(.5),1500)*np.exp(-T(.5)*7),.4);M.add(L+.1,ding(76+k*3,1),.3)
    M.add(11.4,whoosh(.6),.6);M.add(12.8,ding(88),.35);return M,.13
def road(D):   # surf guitar road trip, 150
    M=Mix(D);b=60/150;ch=[64,64,69,64,71,69,64,71];t=0;i=0
    while t<D-.8:
        bar=(i//4)%8;r=ch[bar]-24;M.add(t,bass(r-(0 if i%2==0 else 5),.24,.7),.6);M.add(t+b/2,bass(r+(7 if i%4==1 else 0),.18,.7),.35);M.add(t,kick(56),.7 if i%2==0 else 0)
        if i%2:M.add(t,snare(),.5);(i%4==1) and M.add(t+b/2,snare(),.4)
        M.add(t,hat(o=1),.10,.3);M.add(t+b/2,hat(),.10,.3)
        if i%2:[M.add(t+k*.008,surf(n,.18),.12,-.35) for k,n in enumerate((r+12,r+16,r+19))]
        t+=b;i+=1
    r1=[(0,64),(.5,64),(1,67),(1.5,64),(2,69),(2.5,64),(3,67),(3.5,64),(4,64),(4.5,64),(5,67),(5.5,64),(6,71),(6.5,69),(7,67),(7.5,64)];t=.0
    while t<D-1.5:
        up=0 if int(t/(8*b))%4 in(0,1) else 5 if int(t/(8*b))%4==2 else 0
        [M.add(t+q*b,surf(n+up+(12 if t>7.8 else 0),.34),.34,.15) for q,n in r1 if t+q*b<D-1.1];t+=8*b
    x=lp(N(3.1),260);tt=T(3.1)[:len(x)];M.add(0,x*np.linspace(1,.15,len(x)),.9);x=lp(N(2.7),300);M.add(8.6,x*np.sin(np.pi*T(2.7)[:len(x)]/2.7),1)
    for a in(3.9,4.9,5.9):M.add(a+.05,pop(520),.5);M.add(a+.1,ding(84,.5),.2)
    tt=T(.16);h=(np.sign(np.sin(2*np.pi*415*tt))+np.sign(np.sin(2*np.pi*523*tt)))*.3;M.add(8.0,lp(h,2600),.5);M.add(8.22,lp(h,2600),.5);M.add(12.3,ding(88),.3);return M,.24
if __name__=='__main__':
    n=sys.argv[1];D=float(sys.argv[2]);M,rev=globals()[n](D);M.save(f'a_{n}.wav',rev)
