import json,sys,numpy as np,wave
c=json.load(open(sys.argv[1]));SR=44100;D=c['dur'];N=int(D*SR);L=np.zeros(N+SR*3);Rr=L.copy();rg=np.random.default_rng(3)
def add(t,x,g=1,pan=0):
    i=int(t*SR);
    if i<0:x=x[-i:];i=0
    x=x[:len(L)-i];L[i:i+len(x)]+=x*g*(1-max(0,pan));Rr[i:i+len(x)]+=x*g*(1+min(0,pan))
T=lambda d:np.arange(int(d*SR))/SR
def lp(x,a):
    n=max(1,int(SR/a/2));k=np.hanning(n+2);return np.convolve(x,k/k.sum(),'same')
def boom(f=48,d=.9):t=T(d);return np.sin(2*np.pi*(f*t+3.2*(1-np.exp(-t*28))))*np.exp(-t*4.5)+lp(rg.standard_normal(len(t)),900)*np.exp(-t*30)*1.2
def thud():t=T(.25);return np.sin(2*np.pi*(80*t+1.2*(1-np.exp(-t*50))))*np.exp(-t*20)+rg.standard_normal(len(t))*np.exp(-t*90)*.25
def crack():
    t=T(.5);x=np.zeros(len(t))
    for _ in range(22):
        i=int(rg.random()**2*.28*SR);n=int(.02*SR);x[i:i+n]+=rg.standard_normal(n)*np.exp(-np.arange(n)/SR*260)*rg.random()
    return x+rg.standard_normal(len(t))*np.exp(-t*55)*.5
def shatter():
    t=T(1.3);x=rg.standard_normal(len(t))*np.exp(-t*7)*.5
    for _ in range(70):
        s=rg.random()**1.5*.8;u=T(.12);f=1800+rg.random()*4200;i=int(s*SR);x[i:i+len(u)]+=np.sin(2*np.pi*f*u)*np.exp(-u*45)*.16
    return x
def whoosh(d=.6):t=T(d);n=rg.standard_normal(len(t));k=(t/d);return (lp(n,700)*2*(1-k)+(n-lp(n,3000))*.35*k)*k**2.5
def bell(f,d=1.2,g=1):t=T(d);return g*sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in [(1,.6,4),(2.01,.3,6),(3.9,.18,10),(5.4,.1,14)])
m=lambda n:440*2**((n-69)/12)
t0,t1,t2,t3=c['t']
# groove
beat=.5;chords=[[50,57,62,66],[47,54,59,62],[43,50,59,62],[45,52,57,61]]
lo=lambda:(lambda t:np.sin(2*np.pi*(62*t+2*(1-np.exp(-t*30))))*np.exp(-t*9))(T(.5))
hi=lambda:(lambda t:np.sin(2*np.pi*(250*t+3*(1-np.exp(-t*40))))*np.exp(-t*22))(T(.25))
clap=lambda:(lambda t:(lambda n:n-lp(n,1200))(rg.standard_normal(len(t)))*np.exp(-t*26))(T(.2))
b=0;t=t0
while t<D-1.2:
    bar=int((t-t0)/2);ch=chords[bar%4];q=round((t-t0)/beat)%4;gd=.75 if t<t1 else 1
    add(t,lo(),.5*gd);add(t+.25,hi(),.13*gd,.3)
    if q in(1,3):add(t,clap(),.2*gd);add(t+.375,hi(),.12*gd,-.3)
    u=T(.45);add(t,(np.sin(2*np.pi*m(ch[0]-12)*u)+.3*np.sin(4*np.pi*m(ch[0]-12)*u))*np.exp(-u*5),.3)
    for j in range(4):
        u=T(.5);f=m(ch[(j*2+q)%4]+12);add(t+j*.125,(np.sin(2*np.pi*f*u)+.35*np.sin(4*np.pi*f*u))*np.exp(-u*11),.075,(-1)**j*.4)
    t+=beat
def pad(a,d,ch,g):
    u=T(d);e=np.clip(u/.4,0,1)*np.clip((d-u)/.6,0,1)
    for n in ch:
        for dt in(-.4,.4):add(a,np.sin(2*np.pi*(m(n)+dt)*u)*e+.25*np.sin(4*np.pi*(m(n)+dt)*u)*e,g,dt)
pad(0,t0+.3,[38,45,50],.06)
for k in range(int((D-t0)/2)+1):
    a=t0+k*2;pad(a,min(2.3,D-a+.2),chords[k%4],.035) if a<D-.3 else 0
# hits
add(0,boom(42),.55)
for a,g in[(.75,.5),(1.25,.65),(1.75,.8)]:add(a,crack(),g);add(a,boom(55,.5),.45)
add(t0-.62,shatter(),.75);add(t0-.62,boom(40,1.2),.95)
for a in(t0,t1,t2,t3):add(a-.6,whoosh(),.55)
def letters(a,n,st,big=.7):
    for i in range(n):add(a+i*st+.24,thud(),.28,(i/max(1,n-1)-.5)*.7)
    add(a+.26,boom(50,.6),big)
ty=c.get('type','grid')
if ty=='list':
    for i,x in enumerate(c['top']):letters(t0+i*.22,len(x[0].replace(' ','')),.03)
    for i in range(3):add(t0+1+i*.75-.25,whoosh(.45),.4,[-.5,.5][i%2]);add(t0+1.28+i*.75,boom(52,.6),.7);add(t0+1.4+i*.75,bell(m(81+[0,4,7][i]),1),.25)
elif ty=='swap':
    for i,x in enumerate(c['from']):letters(t0+i*.35,len(x[0].replace(' ','')),.05,.85)
    add(t0+2.2,shatter(),.45)
    for i,x in enumerate(c['to']):letters(t0+2.4+i*.35,len(x[0].replace(' ','')),.05,.95)
    for i,n in enumerate([81,86,90]):add(t0+3.2+i*.08,bell(m(n),1.2),.2)
else:
    for i,x in enumerate(c['top']):letters(t0+i*.22,len(x[0].replace(' ','')),.03)
    for r in range(10):add(t0+.55+r*.07+.28,bell(m(74+[0,2,4,7,9,12,14,16,19,21][r]),.25),.13)
    for j,x in enumerate(c['steps']):
        k=x[2]-(c['steps'][j-1][2] if j else 0)
        for i in range(k):
            for q,f in((0,88),(.09,93)):add(t0+x[1]+i*.12+q,bell(m(f+2*i),1.1),.32)
        add(t0+x[1]+.38,boom(52,.6),.6)
for i,x in enumerate(c['ans1']):letters(t1+i*.3,len(x[0].replace(' ','')),.045)
X=t1+c['ansSwap']
for i,x in enumerate(c['ans2']):letters(X+i*.42,len(x[0]),.07,1)
add(X-.35,whoosh(.35),.4)
for i in range(9):add(X+1.2+i*.055+rg.random()*.02,bell(3000+rg.random()*2600,.35),.09,rg.random()-.5)
for i,x in enumerate(c['climax']):letters(t2+i*.25,len(x[0].replace(' ','')),.035,.85)
add(t2+1.02,boom(60,.5),.6);u=T(1.5);add(t2+1.3,np.sin(2*np.pi*(300*u+260*u*u))*np.exp(-(u-.9)**2*6)*.0+lp(rg.standard_normal(len(u)),1500)*np.sin(np.pi*u/1.5)**2,.8)
for i,n in enumerate([74,78,81,86,90]):add(t2+1.5+i*.1,bell(m(n),1.4),.13)
add(t3+.28,boom(44,1.2),.9);letters(t3+.4,7,.03,.5);letters(t3+.65,11,.03,.7)
for i,n in enumerate([74,81,86]):add(t3+1.95+i*.05,bell(m(n),1.5),.14)
u=T(.05);add(t3+3.05,rg.standard_normal(len(u))*np.exp(-u*160),.5);add(t3+3.06,bell(m(93),.8),.2)
o=np.stack([L[:N],Rr[:N]],1);o=np.tanh(o*1.05);tt=np.arange(N)/SR;o*=np.clip((D-tt)/.7,0,1)[:,None];o*=.89/abs(o).max()
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype(np.int16).tobytes());w.close()
