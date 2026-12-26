import numpy as np, wave, sys
def make(path,dur,bpm=112,sr=44100):
    t=np.arange(int(sr*dur))/sr; out=np.zeros_like(t); beat=60/bpm
    def hit(start,fn,length):
        i0=int(start*sr); n=min(int(length*sr),len(t)-i0)
        if n>0: out[i0:i0+n]+=fn(np.arange(n)/sr)
    dhol_lo=lambda x: np.sin(2*np.pi*(70+60*np.exp(-x*30))*x)*np.exp(-x*9)*0.9
    dhol_hi=lambda x: np.sin(2*np.pi*(260+140*np.exp(-x*40))*x)*np.exp(-x*22)*0.45
    clap=lambda x: np.random.default_rng(1).standard_normal(len(x))*np.exp(-x*35)*0.28
    pattern=[(0,'lo'),(0.75,'hi'),(1,'lo'),(1.5,'hi'),(2,'lo'),(2.5,'hi'),(2.75,'hi'),(3,'lo'),(3.5,'hi')]
    nbars=int(dur/(4*beat))+1
    for b in range(nbars):
        for off,k in pattern:
            s=(b*4+off)*beat
            hit(s,dhol_lo if k=='lo' else dhol_hi,0.5)
        for c in (1,3): hit((b*4+c)*beat,clap,0.2)
    # bass + bright chord stabs (A minor-ish Bollywood pop feel)
    prog=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]]
    for b in range(nbars):
        ch=prog[b%4]; f0=440*2**((ch[0]-24-69)/12)
        for q in range(8):
            s=(b*4+q*0.5)*beat
            hit(s,lambda x,f=f0: np.sin(2*np.pi*f*x)*np.exp(-x*6)*0.5,0.4)
        for q in (0.5,1.5,2.5,3.5):
            s=(b*4+q)*beat
            def stab(x,ch=ch): return sum(np.sign(np.sin(2*np.pi*440*2**((n-69)/12)*x))*0.05 for n in ch)*np.exp(-x*12)
            hit(s,stab,0.25)
    out/=np.abs(out).max(); fade=np.clip(t/0.3,0,1)*np.clip((dur-t)/0.8,0,1)
    out=(out*fade*0.85*32767).astype(np.int16)
    with wave.open(path,'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
if __name__=='__main__': make(sys.argv[1],float(sys.argv[2]))
