"""Reference maps for the custom sonic edit, in original source sample time."""
from base import *
from scipy import signal
from scipy.ndimage import maximum_filter1d,median_filter,gaussian_filter1d
from scipy.fft import rfft
import numpy as np
import soundfile as sf
from functools import lru_cache
import importlib.util
FS=48000
CLIP=2160000
def ratio(db):return 10.**(db*.05)
def db(x):return float(20.*np.log10(max(1.e-9,abs(x))))
def peak(a):return float(np.max(np.abs(a)))
def rms(a):return float(np.mean(a*a)**.5)
def midi(f):return 12.*np.log2(f/440.)+69.
def hz(n):return 440.*(2.**((n-69.)/12.))
def note(x):return 'C C# D Eb E F F# G Ab A Bb B'.split()[round(x)%12]+str(round(x)//12-1)
def as_mono(x):return x if x.ndim==1 else x.mean(axis=1)
def pad(a,n):return np.pad(a,(0,n-len(a)))if len(a)<n else a[:n]
def band(a,lo=80.,hi=None,rate=FS,order=2):
    if lo is None and hi is None:return a
    bounds=(lo,hi)if lo and hi else (hi or lo)
    shape='bandpass' if lo and hi else 'highpass' if lo else 'lowpass'
    return signal.sosfilt(signal.butter(order,bounds,shape,fs=rate,output='sos'),a,axis=0).astype('f4')
def unit(a,limit=.92):return a*(limit/max(1e-7,peak(a)))
@lru_cache(maxsize=10)
def get(k):
    doc=load(AUDIO/(k+'.json'))
    y,rate=sf.read(H/doc['asset'],dtype='float32')
    y=as_mono(y)
    if rate!=FS:y=signal.resample_poly(y,FS,rate)
    return y
def segment(k,start=0.,duration=None):
    v=get(k)
    a=round(start*FS)
    return v[a:]if duration is None else v[a:a+round(FS*duration)]
def trim(a,pre=.002,post=.009,rate=FS):
    a0=a.copy()
    p=min(len(a),round(pre*rate))
    q=min(len(a),round(post*rate))
    if p:a0[:p]*=np.sin(np.linspace(.0,.5*np.pi,p))**2
    if q:a0[-q:]*=np.cos(np.linspace(.0,.5*np.pi,q))**2
    return a0
def sample(name,a,rate=16000):
    b=as_mono(a)
    out=signal.resample_poly(b,rate,FS).astype('f4')
    assert len(out)<=190000,(name,len(out))
    if peak(out)>.987:out=unit(out,.982)
    sf.write(SEE/(name+'.wav'),trim(out,.002,.006,rate),rate)
def excerpts(name,selection,interval=.264):
    clips=[]
    for k,start,d in selection:
        sig=unit(segment(k,start,d),.813)
        clips.extend([trim(sig),np.zeros(round(FS*interval),'f4')])
    sample(name,np.concatenate(clips))
def events(k):
    y=get(k)
    steps=len(y)//48
    levels=[]
    for lo,hi in [(80.,320.),(320.,2200.),(2200.,18000.)]:
        b=band(y,lo,hi)
        p=np.sqrt(np.mean(b[:steps*48].reshape(-1,48)**2,axis=1))
        levels.append(p)
    bands=np.array(levels)
    energy=bands.sum(axis=0)
    trans=gaussian_filter1d(energy,1.3)
    sharp=trans-np.roll(trans,4)
    strict=max(peak(sharp)*.018,np.percentile(sharp,91.)*.63)
    detected=signal.find_peaks(sharp,distance=31.,prominence=strict,height=strict*.69)[0]
    rows=[]
    for i,ix in enumerate(detected):
        if ix<1:continue
        attack=max(0,ix-4)
        rel1=max(0,attack-5)
        rel2=min(steps,attack+47)
        strength=peak(energy[rel1:rel2])
        amp=energy[rel1:rel2].sum()
        frac=bands[:,rel1:rel2].sum(axis=1)/max(1.e-9,amp)
        at=round(attack*48)
        stop=max(at+48,round(rel2*48))
        clip=y[at:stop]
        center=float(np.sum((frac)*np.array([180.,1120.,5630.])))
        rows.append(dict(ms=int(attack),peak=round(db(peak(clip)),1),rms=round(db(rms(clip)),1),
                         color=round(center),level=round(db(strength),1),
                         impact=round(db(sharp[ix]),1),bass=round(frac[0].item(),3)))
    save(SEE/(k+'-transients.json'),rows)
    print(k,'len',round(len(y)/FS,2),'peak',round(db(peak(y)),1),'rms',round(db(rms(y)),1),'count',len(rows),
        'first',','.join(str(q['ms'])for q in rows[:8]),flush=True)
def harmonics(y,at):
    # Fixed 330 ms window, 0.37 Hz bins after decimation.
    a=round(FS*max(.0,at-.165))
    clip=as_mono(y[a:a+round(.33*FS)])
    v=signal.resample_poly(clip,1,6)
    weight=np.hanning(len(v))
    spec=abs(rfft(v*weight,n=32768))
    fr=np.arange(len(spec))*8000./32768.
    data=[]
    for low,high in [(39.,177.),(177.,940.),(940.,3400.)]:
        local=spec*(fr>=low)*(fr<high)
        best=np.percentile(local,99.9)
        peaks=signal.find_peaks(local,distance=13,prominence=max(peak(local)*.15,.0005))[0]
        ids=peaks[np.argsort(-spec[peaks])[:3]]
        data.append([[note(midi(fr[q])),round(float(fr[q]),2),round(db(spec[q]/max(1.,weight.sum()*.5)),1)]for q in ids])
    return data
def maps():
    print('measure',[(p,importlib.util.find_spec(p) is not None)for p in ('pyloudnorm','librosa','numba','soxr')])
    foley=('mouse','keys','palm','paper','silk','chime')
    for k in foley:
        room()
        events(k)
    excerpts('physical-a',[('mouse',0.,.9),('keys',.34,3.),('palm',.09,2.4),('chime',.0,2.77)])
    excerpts('physical-b',[('silk',.0,2.6),('silk',3.24,2.87),('paper',1.22,2.2),('paper',14.3,1.88)])
    excerpts('physical-c',[('keys',12.,2.74),('keys',22.5,2.6),('palm',7.4,2.3),('paper',21.3,1.93)])
    rows=[]
    songs,rate=sf.read(CACHE/'music-a.wav',dtype='float32')
    assert rate==FS
    for i in range(5):sample('music'+str(i),songs[i*9*FS:(i+1)*9*FS])
    for n in range(75):
        room()
        start=(n+.5)*60./105.
        t=start+.197
        slot=songs[round(start*FS):round((start+60./105.)*FS)]
        rows.append(dict(i=n,frame=round(start*60.),level=round(db(rms(slot)),2),
                    peak=round(db(peak(slot)),2),tone=harmonics(songs,t)))
    save(SEE/'harmony.json',rows)
    with (SEE/'harmony.txt').open('w',encoding='utf8')as dst:
        for r in rows:
            h=' | '.join(' '.join(t[0]+'('+str(round(t[2]))+')'for t in sec)for sec in r['tone'])
            dst.write('%02d %4d %5.1f %5.1f %s\n'%(r['i'],r['frame'],r['level'],r['peak'],h))
if __name__=='__main__':maps()
