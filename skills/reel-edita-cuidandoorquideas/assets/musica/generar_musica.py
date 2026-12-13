import numpy as np, wave, sys
sr=48000; bpm=96; beat=60/bpm; dur=float(sys.argv[2]) if len(sys.argv)>2 else 28
n=int(sr*dur); L=np.zeros(n); R=np.zeros(n); rng=np.random.default_rng(7)
def note(f,t0,length,amp,pan=0.0,kind='piano'):
    i0=int(t0*sr); m=min(int(length*sr),n-i0)
    if m<=0: return
    t=np.arange(m)/sr
    if kind=='piano':
        w=sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*(2.2+k*1.3)) for k,a in [(1,1),(2,.45),(3,.2),(4,.08)])
        w*=np.minimum(1,t/0.004)
    elif kind=='pad':
        w=(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.003*t)+.3*np.sin(2*np.pi*f*2*t))
        env=np.minimum(1,t/0.8)*np.minimum(1,(length-t)/0.8); w*=env
    elif kind=='bass':
        w=np.sin(2*np.pi*f*t)*np.exp(-t*2.0)*np.minimum(1,t/0.01)
    L[i0:i0+m]+=w*amp*(1-pan); R[i0:i0+m]+=w*amp*(1+pan)
def kick(t0,amp):
    i0=int(t0*sr); m=min(int(.35*sr),n-i0)
    if m<=0: return
    t=np.arange(m)/sr
    w=np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*9); L[i0:i0+m]+=w*amp; R[i0:i0+m]+=w*amp
def shaker(t0,amp,pan):
    i0=int(t0*sr); m=min(int(.07*sr),n-i0)
    if m<=0: return
    w=rng.standard_normal(m)*np.exp(-np.arange(m)/sr*60); w=np.diff(np.concatenate([[0],w]))
    L[i0:i0+m]+=w*amp*(1-pan); R[i0:i0+m]+=w*amp*(1+pan)
mid=lambda m:440*2**((m-69)/12)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bassn=[45,41,48,43]
bar=4*beat; t=0; ci=0
while t<dur:
    c=chords[ci%4]
    for k,m in enumerate(c): note(mid(m),t,bar+0.6,0.05,pan=(k-1)*0.3,kind='pad')
    note(mid(bassn[ci%4]),t,bar,0.16,kind='bass'); note(mid(bassn[ci%4]),t+2*beat,bar/2,0.12,kind='bass')
    arp=[c[0]+12,c[1]+12,c[2]+12,c[1]+12,c[0]+24,c[2]+12,c[1]+12,c[2]+12]
    for j,m in enumerate(arp): note(mid(m),t+j*beat/2,beat*1.5,0.07,pan=0.25*np.sin(j),kind='piano')
    for b in range(4):
        kick(t+b*beat,0.35 if b in (0,2) else 0.18)
        shaker(t+b*beat+beat/2,0.05,0.4); shaker(t+b*beat+beat*0.75,0.025,-0.4)
    t+=bar; ci+=1
x=np.stack([L,R],1); x/=np.max(np.abs(x))*1.12
f=int(sr*1.5); x[-f:]*=np.linspace(1,0,f)[:,None]
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
