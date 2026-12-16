"""48 kHz stereo bus for Sunday Fetch.

The music carries the film. Shape a few spaces within it for the quiet
movements, then place edited field recordings at the physical contacts.
A reduced Foley option exists for listening tests.
"""
from project import *
from score import score
import music
from fractions import Fraction
from dataclasses import dataclass
import argparse, json, re
import numpy as np
from scipy import signal, ndimage
import soundfile as sf

RATE=48000
SPF=RATE//FPS
TOTAL=COUNT*SPF
WAV=D/'cache'/'master.wav'
TRIAL=D/'scratch'/'musicC.wav'

def output_json(p,body):
    p.write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n','utf-8')
def linear(x):return np.power(10.,x*.05)
def db(x):return 20*np.log10(np.maximum(1e-10,x))
def stereo(x):return np.repeat(x[:,None],2,axis=1)
def sec(x):return round(RATE*x)
def frame(x):return round(x*SPF)

@dataclass
class Print:
    take:object
    first:int
    copy:np.ndarray
    pre:int
    @property
    def last(self):return self.first+len(self.copy)
    @property
    def attack(self):return self.first+self.pre

def level15(y):
    # Approximate energy of the strongest 15 ms, including 1/4 window offsets.
    w=sec(.015)
    env=ndimage.uniform_filter1d(y*y,w,mode='constant')
    return max(1e-8,np.sqrt(max(0,float(env.max()))))

def space(st,dry,mix):
    # One tiny room for the collar and punctuation. Short, uneven taps.
    if not mix:return st
    taps=[(.017,.12,.17),(.023,.16,.08),(.043,.061,.084),(.051,.075,.048),
          (.072,.031,.046),(.094,.028,.018),(.123,.021,.016)]
    tail=signal.sosfilt(signal.butter(1,4380,fs=RATE,output='sos'),dry).astype('float32')
    bus=np.pad(st,((0,sec(.125)),(0,0)))
    for t,l,r in taps:
        first=sec(t)
        bus[first:first+len(st)]+=tail[:,None]*np.array([l,r],dtype='float32')*mix
    return bus

def cut(q):
    """
    Source attack is measured before equalization. Keep prefix samples to
    protect the leading edge and preserve the true arc of a movement.
    """
    with sf.SoundFile(q.path) as take:
        mark=round(q.mark*take.samplerate)
        first=max(0,mark-round(q.before*take.samplerate))
        last=min(len(take),mark+round(q.after*take.samplerate))
        take.seek(first)
        y=take.read(last-first,always_2d=True,dtype='float32').mean(axis=1)
        ratio=Fraction(RATE/(take.samplerate*q.rate)).limit_denominator(640)
    if ratio!=1:
        y=signal.resample_poly(y,ratio.numerator,ratio.denominator,window=('kaiser',7.9))
    before=round((mark-first)*ratio)
    assert 0<before<len(y),q.tag
    sos=signal.butter(2,[q.hp,q.lp],btype='bandpass',fs=RATE,output='sos')
    y=signal.sosfilt(sos,y).astype('float32')
    prefix=min(int(.73*before),sec(.008 if q.before<.1 else .043))
    suffix=min(int(.37*(len(y)-before)),sec(.048 if q.after<.3 else .135))
    y[:prefix]*=np.sin(np.linspace(0,np.pi/2,prefix,dtype='float32'))**2
    y[-suffix:]*=np.cos(np.linspace(0,np.pi/2,suffix,dtype='float32'))**2
    y*=min(.687/max(1e-8,np.max(np.abs(y))),linear(q.db)/level15(y))
    # Never fully hard pan an isolated effect. Preserve its center in mono.
    place=lambda x:max(-.71,min(.71,(x-960)/1440))
    start=place(q.x)
    end=place(q.end)if q.end is not None else start
    u=np.linspace(start,end,len(y),dtype='float32')
    pair=np.stack((y*np.sqrt(1-u),y*np.sqrt(1+u)),axis=1)
    pair=space(pair,y,q.room)
    return Print(q,frame(q.frame)-before,pair,before)

def insert(y,x,first,operation='add'):
    i=max(first,0)
    j=min(first+len(x),len(y))
    if i>=j:return
    t=x[i-first:j-first]
    if operation=='add':y[i:j]+=t
    if operation=='max':np.maximum(y[i:j],t,out=y[i:j])

def duck(duck_bus,print_,start):
    fx=print_.take
    t=print_.attack-start
    begin=round(.052*RATE)
    body=round(.062*RATE)
    release=round(.156*RATE)
    if fx.library in (3325,629,1798):
        begin+=round(print_.pre*.60)
        body+=round(.073*RATE)
    path=np.r_[np.linspace(0,np.pi/2,begin,dtype='float32',endpoint=False),
                np.full(body,np.pi/2,dtype='float32'),
                np.linspace(np.pi/2,0,release,dtype='float32')]
    insert(duck_bus,(np.sin(path)**2)*fx.space,t-begin,'max')

def bed(start=0,end=TOTAL,rebuild=False):
    if rebuild or not TRIAL.exists():
        a=music.assemble('C')
        gain=.135/np.sqrt(np.mean(a*a))
        a=np.array(a*gain,dtype='float32')
        sf.write(TRIAL,a,RATE,subtype='FLOAT')
        return a[start:end]
    out,sr=sf.read(TRIAL,start=start,stop=end,always_2d=True,dtype='float32')
    assert sr==RATE and len(out)==end-start
    return out

def automation(y,start):
    # Make the low opening feel immediate. Give the weave an inside sound.
    where=np.arange(len(y),dtype='float32')/SPF+start/SPF
    xp,yp=zip(*[(0,-.8),(42,-.8),(74,0),(380,0),(417,-.42),(430,-1.05),
                (460,-1.05),(510,0),(1110,.10),(1218,.10),(1354,-.14),
                (1528,-.38),(1572,0),(2016,0),(2088,-.12),(2226,-.12),(2302,.12),
                (2370,.12),(2430,-.21),(2504,-.36),(2528,-.49),(2554,-.08),(2699,-.08)])
    level=np.interp(where,xp,yp).astype('float32')
    if start<519*SPF and start+len(y)>402*SPF:
        band=(max(0,401*SPF-start),min(len(y),518*SPF-start))
        region=slice(*band)
        u=where[region]
        amount=np.interp(u,[402,421,488,508],[0,.38,.38,0]).astype('float32')
        lp=signal.butter(2,3400,fs=RATE,output='sos')
        damped=signal.sosfilt(lp,y[region],axis=0).astype('float32')
        y[region]+=(damped-y[region])*amount[:,None]
    return level

def render(edition='main',a=0,b=COUNT,rebuild=False,solo=False):
    start,end=frame(a),frame(b)
    length=end-start
    music_=bed(start,end,rebuild)
    offset=automation(music_,start)
    effects=np.zeros_like(music_)
    duck_db=np.zeros(length,dtype='float32')
    cues=[]
    for q in score(edition):
        mark=frame(q.frame)
        if mark+sec(q.after/q.rate+.4)<start or mark-sec(q.before/q.rate+.4)>=end:continue
        p=cut(q)
        cues.append(p)
        insert(effects,p.copy,p.first-start)
        duck(duck_db,p,start)
    if solo:return effects,cues
    return effects+music_*linear(offset-duck_db)[:,None],cues

def peaks(x):
    # 4x oversampling to catch inter-sample peaks. Return 0.5 ms bins.
    window=RATE//2000
    assert len(x)%window==0
    parts=[]
    size=RATE
    padding=64
    for start in range(0,len(x),size):
        end=min(start+size,len(x))
        edge=max(0,start-padding)
        q=x[edge:end+padding]
        a=signal.resample_poly(q,4,1,axis=0,window=('kaiser',8.4))
        mid=4*(start-edge)
        p=np.abs(a[mid:mid+4*(end-start)])
        parts.append(p.reshape(-1,4*window*2).max(axis=1))
    return np.concatenate(parts)

def limiter(y,ceil):
    p=peaks(y)
    # A short look-ahead protects each peak. Release along the prior
    # reduction curve at 60 dB/s. Use smooth gain and preserve stereo.
    need=np.maximum(db(p)-ceil,0)
    look=ndimage.maximum_filter1d(need,23,mode='nearest')
    slope=np.arange(len(look),dtype='float64')*.03
    envelope=np.maximum.accumulate(look+slope)-slope
    envelope=ndimage.gaussian_filter1d(envelope,sigma=2.15,mode='nearest',truncate=4)
    if not np.any(need):return y,0.
    axis=np.arange(len(envelope),dtype='float64')*24+11.5
    reductions=np.interp(np.arange(len(y)),axis,envelope).astype('float32')
    print('peak reduction dB',float(reductions.max()),'affected',round(float((reductions>.01).mean())*100,3),'%',flush=True)
    return y*linear(-reductions)[:,None],float(reductions.max())

def norm(y,target=-14.53,ceiling=-2.18):
    import pyloudnorm as pyln
    meter=pyln.Meter(RATE)
    measured=meter.integrated_loudness(y)
    base=target-measured
    z=y*linear(base)
    print('mix before peak control',round(measured,3),'LUFS, gain',round(base,3),flush=True)
    z,gr=limiter(z.astype('float32'),ceiling)
    result=meter.integrated_loudness(z)
    max_gain=target-result
    if abs(max_gain)>.03:z*=linear(max(-.29,min(.23,max_gain)))
    metrics=dict(pre=float(measured),gain=float(base),post=float(meter.integrated_loudness(z)),
                 reduction=float(gr),true_peak=float(db(peaks(z).max())),target=target,ceiling=ceiling)
    if max(metrics['true_peak'],float(db(np.abs(z).max())))>-.6:raise RuntimeError('Mix did not stay below the working ceiling')
    return z.astype('float32'),metrics

def sample(a,b,edition,solo):
    assert 0<=a<b<=COUNT and b-a<=480
    extra=24
    lo=max(a-extra,0);hi=min(b+extra,COUNT)
    y,takes=render(edition,lo,hi,solo=solo)
    out=y[frame(a-lo):frame(b-lo)]
    out*=min(1.03 if not solo else 1.65,.91/np.max(np.abs(out)))
    path=D/'scratch'/f'test-{edition}-{a}{"-fx"if solo else ""}.wav'
    sf.write(path,out,RATE,subtype='PCM_24')
    print(path.name,len(takes),'layers',round(float(db(abs(out).max())),3),'dBFS')

def measure(path):
    cmd=['ffmpeg','-nostdin','-threads','1','-v','info','-i',path,'-vn','-filter_threads','1',
         '-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    s=qrun(cmd,stderr=sp.PIPE).stderr.decode('utf-8','replace').split('Summary:')[-1]
    result={}
    for key,tag in (('lufs','I'),('dBTP','Peak'),('LRA','LRA')):
        result[key]=float(re.search(r'\b'+tag+r':\s*([-.0-9]+)',s)[1])
    return result

def decode(path):
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','1','-i',path,'-vn',
          '-filter_threads','1','-ar',RATE,'-ac','2','-f','f32le','-']
    return np.frombuffer(qrun(cmd,stdout=sp.PIPE).stdout,dtype='<f4').reshape(-1,2)

def mono_score(x):
    l=x[:,0].astype('float64')
    r=x[:,1].astype('float64')
    rms=lambda q:float(db(np.sqrt(np.mean(q*q))))
    return dict(correlation=float(np.corrcoef(l,r)[0,1]),left_rms=rms(l),right_rms=rms(r),
                fold_rms=rms((l+r)*.5),seconds=len(x)/RATE)

def full(edition='main',target=-14.53,ceiling=-2.18):
    print(utc(),'composing audio',flush=True)
    a,cues=render(edition,rebuild=True)
    y,info=norm(a,target,ceiling)
    check()
    sf.write(WAV,y,RATE,subtype='PCM_24')
    aac=D/'scratch/aac-test.m4a'
    qrun(['ffmpeg','-v','error','-y','-threads','1','-filter_threads','1','-nostdin',
        '-i',WAV,'-vn','-ar',RATE,'-ac','2','-c:a','aac','-b:a','256k',aac])
    info.update(edition=edition,wav=measure(WAV),aac=measure(aac),mono=mono_score(decode(aac)))
    output_json(D/'scratch/mix-levels.json',info)
    print(json.dumps(info,indent=2),flush=True)
    cue_list=[p.take.cue()for p in cues if p.take.witness]
    output_json(D/'cues.json',cue_list)
    print(utc(),len(cues),'source placements,',len(cue_list),'principal gestures',flush=True)
    if not(-15<=info['aac']['lufs']<=-14 and info['aac']['dBTP']<=-1.2):
        raise RuntimeError('Check AAC levels before approval')
    return info

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--edition',choices=['main','light','bassy','two','music'],default='main')
    args.add_argument('--solo',action='store_true')
    args.add_argument('--listen',type=int,nargs=2,metavar=('FRAME','END'))
    args.add_argument('--target',type=float,default=-14.53)
    args.add_argument('--ceiling',type=float,default=-2.18)
    args.add_argument('--full',action='store_true')
    a=args.parse_args()
    if a.listen:sample(*a.listen,a.edition,a.solo)
    if a.full:full(a.edition,a.target,a.ceiling)
