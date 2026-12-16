"""AFTER HOURS — mix and the 60 Hz envelope that drives the new acoustic stage.
All sounds are recorded. The score is a picture edit of Autofahren by Mauro Urbina.
Stock files are acquired independently. Only the integrated film is distributable.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
sys.path.insert(0,str(PROJECTS))
from guard import gentle,budget,report
gentle()
import json,math,hashlib
import numpy as np
from scipy import signal,ndimage
import soundfile as sf

RATE=48000
B=60/117
MOVIE=round(86*B*60)
COUNT=MOVIE*800
RAW=PROJECTS/'assets'
EXTRA=PROJECTS.parent/'film'/'sound'
src={}
for f in (PROJECTS/'audio-sources.json',EXTRA.parent/'recordings.json',HERE/'sources.json'):
    if f.exists():src.update(json.loads(f.read_text('utf-8-sig')))
audio=np.zeros((COUNT,2),'f4')
score=np.zeros_like(audio)
cues=[]
used={}

def db(x):return np.power(10.,np.asarray(x)*.05)
def ramp(t,a,b):
    v=np.clip((t-a)/(b-a),0.,1.)
    return v*v*(3.-2.*v)
def gain(x,target):
    # Source normalization is measured in loud 80 ms windows.
    n=RATE*8//100
    size=len(x)//n*n
    blocks=(x[:size].reshape(-1,n,2)**2).mean((1,2))
    peak=np.sqrt(max(.0000001,np.percentile(blocks,95)))
    return x*np.float32(db(target)/peak)
def source(i,start=0.,length=None):
    f=str(i)+('.mp3' if i==770 else '.wav')
    candidates=(HERE/'source'/f,RAW/f,EXTRA/f)
    path=next(o for o in candidates if o.exists())
    if f in src:
        expected=src[f].get('sha256','')
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if expected and expected!=digest:raise ValueError(f'Check original recording {f}')
        used[f]=src[f].copy()
    with sf.SoundFile(path) as take:
        sr=take.samplerate
        take.seek(round(sr*start))
        clip=take.read(-1 if length is None else round(length*sr),dtype='float32',always_2d=True)
    if clip.shape[1]==1:clip=np.repeat(clip,2,axis=1)
    if sr!=RATE:
        g=math.gcd(sr,RATE)
        clip=signal.resample_poly(clip,RATE//g,sr//g,axis=0).astype('f4')
    return clip[:,:2].copy()
def filt(x,cutoff,kind='lowpass',order=2):
    sos=signal.butter(order,cutoff,kind,fs=RATE,output='sos')
    return signal.sosfilt(sos,x,axis=0).astype('f4')
def add(dst,x,t):
    j=round(t*RATE)
    u=0
    if j<0:u=-j;j=0
    n=min(len(x)-u,len(dst)-j)
    if n>0:dst[j:j+n]+=x[u:u+n]
def note(i,target,t,srcin,duration,level,description):
    cues.append(dict(frame=round(target*60),start=round(t,5),sound=i,trim=round(srcin,5),length=round(duration,5),level=level,action=description))
def fx(i,beat,level,description,*,start=0.,span=None,fade=(.004,.095),pan=0.,low=None,high=None,align='peak',pre=None,post=None):
    budget(HERE)
    a=source(i,start,span)
    if low:a=filt(a,low)
    if high:a=filt(a,high,'highpass')
    a=gain(a,level)
    envelope=ndimage.uniform_filter1d(np.mean(a*a,axis=1),int(RATE*.004))
    k=int(envelope.argmax()) if align=='peak' else 0
    left=0 if pre is None else max(0,k-round(pre*RATE))
    right=len(a) if post is None else min(len(a),k+round(post*RATE))
    a=a[left:right]
    k-=left
    pos=beat*B-k/RATE
    local=np.arange(len(a),dtype='f4')/RATE
    mask=ramp(local,0.,fade[0])*ramp(local,len(a)/RATE,len(a)/RATE-fade[1])
    if isinstance(pan,tuple):pan=pan[0]+(pan[1]-pan[0])*ramp(local,0.,len(a)/RATE)
    a[:,0]*=mask*np.sqrt(1.-pan)
    a[:,1]*=mask*np.sqrt(1.+pan)
    add(audio,a,pos)
    note(i,beat*B,pos,start+left/RATE,len(a)/RATE,level,description)
def score_track():
    # 0–20: through glass. Pull the city down for a chime, then leave a pocket.
    off=.016
    a=gain(source(770,44*B+off,20*B+.1),-26.0)
    local=np.arange(len(a),dtype='f4')/RATE
    weight=ramp(local,0.,.21)*ramp(local,20.09*B,19.89*B)
    # Music heard from the platform is low and narrow. Restore the original
    # recording's stereo spread progressively as the outside sound recedes.
    a=a*.54+.46*a.mean(1,keepdims=True)
    a=(filt(a,1490)*.91+a*.09)*weight[:,None]
    add(score,a,0.)
    note(770,0,0.,44*B+off,len(a)/RATE,-26.,'Opening music under street ambience')
    # 392 → 448: the dominant bass figure changes at source beat 400.
    start=392*B+off
    a=gain(source(770,start,56*B+.67),-15.)
    t=np.arange(len(a),dtype='f4')/RATE
    width=.41+.59*ramp(t,2.38*B,8*B)
    a=a*width[:,None]+a.mean(1,keepdims=True)*(1.-width[:,None])
    top=ramp(t,0.,1.24*B)*(.34+.66*ramp(t,5.1*B,8*B))
    top*=1.-ramp(t,53.01*B,56.*B)
    top*=1.-.33*ramp(t,53.3*B,54.2*B)
    a*=top[:,None]
    add(score,a,24*B)
    # Room return at the case close carries the cadence into the final mark.
    crop=round(54*B*RATE)
    tail=a[crop-round(.91*RATE):crop].copy()
    tail*=ramp(np.arange(len(tail),dtype='f4')/RATE,0.,.81)[:,None]
    r=np.random.default_rng(9981)
    k=np.arange(round(2.42*RATE),dtype='f4')/RATE
    impulse=r.normal(size=(len(k),2)).astype('f4')*np.exp(-k[:,None]*2.7)*.0019
    delayed=signal.fftconvolve(tail,impulse,axes=0).astype('f4')
    add(score,filt(delayed,3000),78*B-.91)
    note(770,24*B,24*B,start,len(a)/RATE,-15.,'Full-band score. Musical release at film beat 32')
def motion():
    from spectrum import spectrum
    np.save(HERE/'bands.npy',spectrum(score,RATE))
    mono=score.mean(1)
    values=[]
    for lo,hi in [(33,88),(82,238),(1800,10200)]:
        y=filt(mono,(lo,hi),'bandpass')
        v=np.sqrt((y.reshape(MOVIE,800)**2).mean(1))
        v/=max(.001,np.percentile(v,96))
        v=ndimage.gaussian_filter1d(np.minimum(v,1.15),1.6)
        values.append(v)
    np.save(HERE/'levels.npy',np.stack(values,axis=1).astype('f4'))
def mix():
    score_track();motion()
    # Recorded passing vehicles are the loud opening cue. Their end follows the touchscreen contact.
    fx(1554,0.,-23.,'Street bed and first traffic reflection',start=1.6,span=20.12*B,align='start',fade=(.025,.073),pan=(-.42,.25),high=54.)
    fx(358,2.4,-32.,'Pedestrians at the platform',start=.47,span=17.7*B,align='start',fade=(.34,.081),pan=.24,high=110.)
    fx(2681,3.8,-19.,'Subway approaching the boulevard',start=6.9,span=16.33*B,align='start',fade=(1.61,.083),pan=(.67,-.31),high=48.)
    fx(2709,13.85,-28.3,'Doors draw into the Control Center reveal',high=170.,low=8000.,pan=.19)
    fx(1471,3.9,-27.,'Air from the microphone to the street',pan=(-.24,.32),pre=.66,post=.84)
    fx(1461,8.35,-26.2,'AirPods rise above the avenue',pan=(.41,-.29),pre=.45,post=.67)
    fx(1117,20.,-22.,'Glass contact',pre=.033,post=.14,low=6600.,high=169.)
    fx(3124,20.23,-26.1,'Listening mode response, editorial chime',pre=.065,post=.94,low=9300.)
    fx(1486,21.88,-30.3,'Air leaving the frame',pre=.71,post=.77,fade=(.071,.38),low=4200.)
    fx(563,32.,-24.8,'First full-band pressure wave',pre=.31,post=1.23,low=4090.)
    fx(166,35.27,-31.6,'Through the acoustic weave',pan=(.35,-.32))
    fx(1461,39.82,-30.7,'The road becomes the stereo field',pan=(.65,-.66))
    fx(3179,45.21,-27.1,'The first clear ring in the reflecting surface',pre=.071,post=1.31,high=97.,low=12300.)
    fx(1486,47.87,-29.4,'Crest the pressure front',pan=(.48,-.38),pre=.78,post=1.25,high=80.)
    fx(166,53.35,-32.2,'The other half of the pair enters from the left',pan=(-.59,.18))
    fx(1461,62.63,-31.9,'The pair releases into the text',pan=(-.29,.29),low=6200.)
    fx(1482,72.25,-29.3,'Settle the sound field into the case',pre=.67,post=.81)
    fx(1130,75.61,-26.3,'Left magnetic seat',pre=.063,post=.15,pan=-.31)
    fx(1130,76.1,-26.3,'Right magnetic seat',pre=.063,post=.15,pan=.31)
    fx(2857,78.12,-22.3,'Hinge detent',pre=.054,post=.21,high=107.)
    fx(1118,78.15,-29.3,'Case closure body',pre=.042,post=.18,low=5400.)
    fx(1482,80.03,-35.2,'End mark air',pre=.37,post=1.53)
    x=filt(audio+score,29,'highpass')
    x*=ramp(np.arange(len(x),dtype='f4')/RATE,COUNT/RATE,COUNT/RATE-.19)[:,None]
    # Match the web master target before a light, linked true-peak safety stage.
    for _ in range(2):
        l=integrated(x)
        x*=np.float32(db(-14.63-l))
        x=limit(x)
    print('Mix',integrated(x),'sample peak',20*np.log10(abs(x).max()),report(HERE),flush=True)
    sf.write(HERE/'monitor.wav',x,RATE,subtype='PCM_24')
    windows=[]
    for a,b in [(0.,1.9),(7.,9.),(9.8,10.2),(10.2,10.33),(10.33,10.73),(10.73,11.38),(11.38,11.93),(12.08,12.31),(12.31,12.91),(13.,15.),(15.75,16.33),(16.4,16.66),(17.,21.),(34.,38.),(40.2,41.1),(41.1,42.),(42.,43.),(43.,44.1)]:
        part=x[round(RATE*a):round(RATE*b)]
        windows.append(dict(start=a,end=b,rms_dbfs=round(float(10.*np.log10(1.e-12+(part*part).mean())),2),
                            peak_dbfs=round(float(20.*np.log10(1.e-12+abs(part).max())),2)))
    (HERE/'dynamics.json').write_text(json.dumps(windows,indent=2),'utf8')
    (HERE/'sources.json').write_text(json.dumps(used,indent=2,ensure_ascii=False),'utf8')
    (HERE/'cues.json').write_text(json.dumps(sorted(cues,key=lambda v:v['frame']),indent=2),'utf8')
def integrated(x):
    y=signal.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0)
    y=signal.lfilter([1.,-2.,1.],[1.,-1.99004745483398,.99007225036621],y,axis=0)
    powers=(y*y).sum(1)
    block=RATE//10
    p=np.convolve(powers[:len(powers)//block*block].reshape(-1,block).mean(1),[.25]*4,'valid')
    p=p[p>10**((-70.+.691)/10.)]
    p=p[p>p.mean()*.1]
    return -.691+10.*math.log10(np.mean(p))
def limit(x):
    v=signal.resample_poly(x,2,1,axis=0)
    pk=np.max(np.abs(v.reshape(-1,4)),axis=1)
    limit=db(-2.59)
    req=np.minimum(1.,limit/np.maximum(.00001,pk))
    minimum=ndimage.minimum_filter1d(req,int(.013*RATE))
    applied=ndimage.uniform_filter1d(minimum,int(.009*RATE))
    return x*applied[:,None]
if __name__=='__main__':mix()
