"""Nihilore phrase edit and data binding analysis. All DSP is deterministic."""
from desk import *
from rhythm import *
from audition import pcm
import soundfile as sf
from scipy import signal,ndimage
import numpy as np
import pyloudnorm as pyln
FS=48000
LEN=45*FS
J=lambda t:round(t*FS)
F=lambda i:i*800
levelmeter=pyln.Meter(FS)
def db(v):return 20*np.log10(np.maximum(np.abs(v),1e-8))
def g(v):return np.power(10.,np.asarray(v)/20.)
def loud(x):return levelmeter.integrated_loudness(x)
def peak(x):return float(db(np.max(np.abs(x))))
def truepeak(x):
    best=0.
    for i in range(0,len(x),FS*4):
        t=signal.resample_poly(x[max(0,i-64):i+FS*4+64],4,1,axis=0)
        best=max(best,np.max(np.abs(t)))
    return float(db(best))
def mono(x):return x.mean(axis=-1)
def rms(x):return float(np.square(x).mean()**.5)
def stereo(v):return v[:,None] if v.ndim==1 else v
def cutoff(x,f,kind='low',order=2):
    return signal.sosfilt(signal.butter(order,f,btype=kind,fs=FS,output='sos'),x,axis=0).astype('f')
def peak_band(x,f,Q,gain):
    # RBJ peaking section
    z=10**(gain/40);u=2*np.pi*f/FS;k=np.sin(u)/(2*Q);v=-2*np.cos(u)
    return signal.lfilter([1+k*z,v,1-k*z],[1+k/z,v,1-k/z],x,axis=0).astype('f')
def finite(n):return np.linspace(0,1,n,dtype=np.float32)
def fade(x,a,b):
    if a:
        n=min(len(x),J(a));x[:n]*=stereo(np.sin(finite(n)*np.pi/2)**2)
    if b:
        n=min(len(x),J(b));x[-n:]*=stereo(np.cos(finite(n)*np.pi/2)**2)
    return x
def curve(coords,n=LEN):
    points,vol=zip(*coords)
    return np.interp(np.arange(n,dtype='f'),np.array(points)*FS,vol).astype('f')[:,None]
def duck(x,points):
    return x*g(curve(points,len(x)))
def memo_segment(f,a,b,gain):
    return dict(destination=time_at(a),source=src(f),seconds=(b-a)*BAR,gain=round(float(gain),3))
def build(variant='A'):
    source=pcm(M/'d12.mp3',FS,2)
    bus=np.zeros((LEN,2),np.float32)
    records=[]
    # Section gain is set relative to a listening target. Each handoff borrows
    # a fraction of the incoming note's air. The transient never crossfades.
    def phrase(first,last,s_idx,level=-17.0,xf=.036,up=.006,tail=0,bleed=.0,shaper=None,decay=0):
        dest=J(time_at(first));end=min(LEN,J(time_at(last))+J(tail))
        p=max(0,dest-J(xf));head=dest-p
        origin=J(src(s_idx))-head
        span=source[origin:origin+end-p].copy()
        if shaper:span=shaper(span)
        adj=level-loud(span[head:J(time_at(last))-p])
        x=span.astype('f')*float(g(adj))
        if head:
            a=np.sin(finite(head)*np.pi/2)**2
            bus[p:dest]*=1-(1-bleed)*stereo(a)
            x[:head]*=stereo(a)
        if decay:
            length=min(len(x),J(decay))
            x[-length:]*=stereo((np.cos(finite(length)*np.pi/2)**1) .clip(0,1)**2)
        bus[p:p+len(x)]+=x
        records.append(memo_segment(s_idx,first,last,adj))
    def bright(x):
        return peak_band(peak_band(x,5550,.76,-1.7),280,.72,-1.05)
    def registers(x):
        # A filter move on the track exposes both sources. These same rendered
        # levels, including the filter, become the input to the two shape rails.
        x=peak_band(x,66,.85,1.6)
        shelf=cutoff(x,850,'high',2)
        amp=curve([(0,.64),(BAR*1.6,.59),(BAR*2.0,.10),(BAR*2.6,.02),(BAR*3,0)],len(x))
        x-=amp*shelf
        bottom=cutoff(x,255,'low',2)
        amp=curve([(0,0),(BAR*1.85,0),(BAR*2.08,.42),(BAR*3.18,.54),(BAR*3.9,.05)],len(x))
        x-=amp*bottom
        return x
    phrase(0,4,0,-17.35,.03)
    phrase(4,8,8,-17.15,.026)
    if variant=='A':
        phrase(8,16,24,-16.3,.037)
        phrase(16,20,4,-17.0,.024,shaper=registers)
        phrase(20,22,10,-16.85,.024,decay=.017)
        phrase(23,29,88,-15.60,.012,shaper=bright)
    else:
        phrase(8,12,24,-16.6,.029)
        phrase(12,16,52,-16.3,.045)
        phrase(16,20,24,-16.8,.028,shaper=registers)
        phrase(20,22,30,-16.35,.019,decay=.018)
        phrase(23,29,64,-15.8,.012,shaper=bright)
    phrase(29,30,127,-17.25,.100,tail=2.2,decay=.92)
    del source
    bus=cutoff(bus,27,'high',2)
    # Presence for phone speakers, slight protection from sharp hats
    bus=peak_band(bus,199,.77,.6)
    bus=peak_band(bus,6200,1.1,-.65)
    bus[F(STOP)+1600:F(PLAY)-J(.02)]=0
    save(N/f'arrangement-{variant}.json',records)
    return bus
def analyze_rails(bus):
    y=mono(bus).astype('f')
    ff=[]
    for i,(band,atk,rel,gate) in enumerate([((39,115),.012,.108,.13),((5120,13600),.007,.057,.12)]):
        stem=cutoff(y,band,'bandpass',3)
        window=96
        power=np.sqrt(np.mean(np.square(stem.reshape(-1,window)),axis=1))
        control=np.zeros_like(power)
        u=0
        up=math.exp(-window/FS/atk);down=math.exp(-window/FS/rel)
        for j,v in enumerate(power):
            u=float(v)+(u-float(v))*(up if v>u else down)
            control[j]=u
        # Use a fixed pair of transfer curves in each playback section.
        scale=np.ones_like(control)
        for a,b in [(0,16),(16,22),(22,32)]:
            j=0 if a==0 else round(500*time_at(a))
            k=round(500*time_at(b))
            ref=control[j:k]
            scale[j:k]=max(.0001,float(np.quantile(ref,.985)))
        raw=control/scale
        vel=np.clip((raw-gate)/(1-gate),0,1)
        vel=vel**(.89 if not i else 1.08)
        values=ndimage.gaussian_filter1d(vel,sigma=[5.7,4.35][i])
        ff.append(np.stack([control,values]))
    return np.stack(ff)
def feeds(bus,variant='A'):
    values=analyze_rails(bus)
    np.save(M/f'feeds-{variant}.npy',values)
    for i,channel in enumerate(('bass','highs')):
        line=values[i,1]
        print(channel,'%.3f %.3f'%(np.mean(line),np.max(line)),flush=True)
        for a,b in [(16,18),(18,20),(20,22),(23,25)]:
            fr=line[round(500*time_at(a)):round(500*time_at(b))]
            sh=np.array([max(s) for s in np.array_split(fr,52)])
            print(a,''.join(' .,:i+*#@'[j] for j in np.round(sh*8).astype(int)),flush=True)
def excerpt(x,name,t=0,d=18,mono_output=True):
    piece=x[J(t):J(t+d)]
    if mono_output and piece.ndim>1:piece=mono(piece)
    out=signal.resample_poly(piece,1,3,axis=0)
    out=out*np.minimum(.967/(np.max(np.abs(out))+1e-6),2.)
    sf.write(P/name,out,16000)
def compare(*variants):
    for k in variants:
        print(k,flush=True)
        x=build(k)
        feeds(x,k)
        print('raw LUFS %.3f peak %.2f true %.2f'%(loud(x),peak(x),truepeak(x)),flush=True)
        sf.write(M/f'cut-{k}.wav',x,FS,subtype='FLOAT')
        if k=='A':
            for j in range(3):excerpt(x,f'score-{k}{j}.wav',j*15,15)
        else:
            excerpt(np.concatenate([x[J(16):J(27)],x[J(33):J(41)]]),f'score-{k}.wav',d=20)
if __name__=='__main__':compare(*(sys.argv[1:] or ['A','B']))
