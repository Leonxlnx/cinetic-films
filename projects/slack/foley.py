"""Source-clock sound editing in stereo at 48 kHz, exactly 800 samples/frame.

A cue starts at the *measured attack* of the edited action. Before placing
it, we keep a short natural lead-in for the recording, and include the
latency of our own rate conversion and filters in that measurement.
"""
from tune import *
from palette import info as source_info, KENNEY, PENCIL, FLIP
from dataclasses import dataclass
from fractions import Fraction
from typing import Optional,Union
from scipy import ndimage
import math

MS=SR//1000
STEP=SR//FPS
MACHINE=('clank1','lightclunk1','lightclunk2','mechanical1','mechanical2','rattle1','typewriter')
MACHINE_PAGE='https://opengameart.org/content/mechanical-sounds'
PENCIL_PAGE='https://opengameart.org/content/pencil-sounds'
FLIP_PAGE='https://lpc.opengameart.org/content/old-pagesflip-with-sound'
KENNEY_PAGE='https://kenney.nl/assets/interface-sounds'
CC0='https://creativecommons.org/publicdomain/zero/1.0/'

def digest(blob):return hashlib.sha256(blob).hexdigest()
def pcmhash(x):return digest(np.ascontiguousarray(x,dtype='<f4').tobytes())

def time(s):return int(round(s*SR))
def ms(v):return int(round(v*MS))
def msec(samples):return round(float(samples)/MS,4)
def trace(n):return np.arange(n,dtype='float64')/SR
def fstr(x):return round(float(x),6)

def pan(y,p=0.):
    # Constant-power across the screen, with centre defined as unity.
    x=np.asarray(p,dtype='float64')
    z=(np.clip(x,-1.,1.)+1.)*np.pi/4.
    return np.sqrt(2.)*y[:,None]*np.column_stack([np.cos(z),np.sin(z)])

def mono(x):return x.mean(1) if x.ndim==2 else x

def level(x,s=.014):
    # Maximum 14 ms RMS (low sensitivity to isolated peaks and zero padding).
    n=max(1,min(len(x),time(s)))
    v=np.asarray(x,dtype='float64')**2
    if v.ndim==2:v=v.mean(1)
    c=np.r_[0.,v.cumsum()]
    return max(1e-10,float(np.sqrt((c[n:]-c[:-n]).max()/n)))

def onset(x):
    # First 1.33 ms bin crossing -20 dB relative to the strongest bin.
    # Trailing windows avoid anticipating the attack by one whole window.
    y=np.asarray(mono(x),dtype=np.float64)
    win=64
    env=np.cumsum(y*y)
    env[win:]=env[win:]-env[:-win]
    top=env.max()
    if top<=1e-18:raise ValueError('Silent sound')
    hit=int(np.argmax(env>top*.01))
    # Refine back to the first significant sample in that window.
    a=max(0,hit-win+1)
    n=np.flatnonzero(abs(y[a:hit+1])>np.sqrt(top/win)*.065)
    return int(a+n[0]) if len(n) else hit

def peak(x):return int(np.argmax(abs(mono(x))))
def filt(x,band=(95,12800),order=2):
    lo,hi=band
    y=x
    if lo and lo>0:y=signal.sosfilt(signal.butter(order,lo,'high',output='sos',fs=SR),y,axis=0)
    if hi and hi<SR*.49:y=signal.sosfilt(signal.butter(order,hi,'low',output='sos',fs=SR),y,axis=0)
    return np.asarray(y,dtype='float64')

def fades(x,head=.3,tail=12.):
    y=np.array(x,dtype='float64',copy=True)
    for flip,amt in enumerate((head,tail)):
        n=min(len(y),max(0,ms(amt)))
        if n>0:
            ramp=gate(np.arange(n)/(n-1)) if n>1 else np.ones(n)
            target=y[::-1] if flip else y
            target[:n]*=ramp if y.ndim==1 else ramp[:,None]
    return y

def speed_convert(y,sr,rate):
    r=Fraction(float(SR)/(float(sr)*rate)).limit_denominator(840)
    return signal.resample_poly(y,r.numerator,r.denominator,axis=0,window=('kaiser',8.))

@lru_cache(maxsize=64)
def source(tag):
    if tag in MACHINE:
        p=D/'sound'/(tag+'.wav')
        a,sr=sf.read(p,dtype='float64',always_2d=True)
        record=dict(hash=digest(p.read_bytes()),sr=sr,a=a,n=len(a))
        artist='Brian MacIntosh (BMacZero)';page=MACHINE_PAGE;name=p.name
    else:
        record=source_info(tag).copy()
        if tag in ('pencil_write','pencil_erase'):
            artist='NachtmahrTV' if tag=='pencil_write' else 'damsur'
            artist+=' via AntumDeluge'
            page=PENCIL_PAGE;name='pencil.zip/flac/'+tag+'.flac'
        elif tag=='flip':
            artist='yd';page=FLIP_PAGE;name=FLIP.name
        else:
            artist='Kenney';page=KENNEY_PAGE;name=tag+'.ogg'
            manifest=json.loads((KENNEY/'sources.json').read_text('utf-8'))
            assert manifest['files'][name]==record['hash']
    record.update(tag=tag,artist=artist,page=page,name=name,license=CC0)
    return record

def raw_meta(tag):
    rec=source(tag)
    out={k:v for k,v in rec.items() if k not in ('a',)}
    x=mono(rec['a'])
    s=rec['sr']
    out.update(attack_ms=round(onset(x)*1000/s,4),peak_ms=round(peak(x)*1000/s,4))
    return out

@lru_cache(maxsize=64)
def recorded(tag):
    record=source(tag)
    return speed_convert(mono(record['a']).astype('f8'),record['sr'],1.)

@dataclass
class Sound:
    audio:np.ndarray
    components:list
    pan:float=0.
    gain:float=1.
    def place(self,p):
        return Sound(pan(mono(self.audio),p),self.components,p if np.isscalar(p) else 'moving')
    def balance(self,rms_db,max_peak=-6.):
        x=self.audio
        scale=min(db(rms_db)/level(x),db(max_peak)/abs(x).max())
        return Sound(x*scale,self.components,self.pan,self.gain*scale)

def clip(tag,lo=0.,hi=None,rate=1.,band=(94,11900),head=1.1,tail=20.,reverse=False):
    x=recorded(tag)
    a=ms(lo);b=len(x) if hi is None else min(len(x),ms(hi))
    x=x[a:b]
    if reverse:x=x[::-1]
    if rate!=1.:x=speed_convert(x,SR,rate)
    x=fades(filt(x,band),head,tail)
    comp=dict(source=tag,source_in_ms=msec(a),source_out_ms=msec(b),speed=rate,
              filter_hz=band,fades_ms=[head,tail],reverse=reverse,
              attack_ms=msec(onset(x)),peak_ms=msec(peak(x)))
    return Sound(pan(x),[comp])

def assemble(*parts):
    # Relative milliseconds, dB change, Sound. Negative anticipation allowed.
    spans=[];meta=[]
    for delay,d,e in parts:
        pos=ms(delay)-onset(e.audio)
        spans.append((pos,e.audio*db(d)))
        for part in e.components:
            rec=part.copy();rec.update(offset_ms=delay,layer_gain_db=d)
            meta.append(rec)
    start=min(s[0] for s in spans);stop=max(s[0]+len(s[1]) for s in spans)
    z=np.zeros((stop-start,2),'f8')
    for pos,x in spans:z[pos-start:pos-start+len(x)]+=x
    return Sound(z,meta,pan='mixed')

@dataclass
class Cue:
    frame:int
    action:str
    start:int
    pcm:np.ndarray
    info:dict
    def add(self,target):
        a=max(0,self.start)
        b=min(len(target),self.start+len(self.pcm))
        assert b>a
        target[a:b]+=self.pcm[a-self.start:b-self.start]
    def fields(self):
        return dict(frame=self.frame,action=self.action,**self.info)
    def tag(self):
        return dict(frame=self.frame,action=self.action)

class Timeline:
    def __init__(self):self.actions=[]
    def spot(self,frame,action,sound,weight,position=None,peak_db=-6.,room=.0):
        s=sound
        if position is not None:s=s.place(position)
        if room:
            # Three early reflections; common room, opposite walls.
            x=np.zeros((len(s.audio)+ms(47.),2),'f8')
            for offset,co,flip in ((0,1,False),(11.3,.51,True),(21.72,.38,False),(35.2,-.25,True),(46.3,.16,False)):
                a=ms(offset)
                x[a:a+len(s.audio)]+=(s.audio[:,::-1] if flip else s.audio)*(co*(room if offset else 1.))
            s=Sound(x,s.components,s.pan)
        s=s.balance(weight,peak_db)
        a=onset(s.audio)
        begin=int(frame)*STEP-a
        props=dict(layers=s.components,pan=s.pan,reflections=room,
                   gain_db=fstr(db_amp(s.gain)),body_db=fstr(db_amp(level(s.audio))),
                   attack_ms=msec(a),attacks_on_sample=int(frame)*STEP,
                   start_at_sample=begin,attack_offset_samples=a,
                   peak_minus_attack_ms=msec(peak(s.audio)-a),
                   length_samples=len(s.audio),pcm_sha256=pcmhash(s.audio))
        self.actions.append(Cue(int(frame),action,begin,np.asarray(s.audio,'f4'),props))
        return self.actions[-1]
    def ordered(self):return sorted(self.actions,key=lambda p:(p.frame,p.action))
    def sum(self):
        y=np.zeros((COUNT,2),'f4')
        for q in self.ordered():q.add(y)
        return y
    def manifest(self):
        tags={layer['source'] for e in self.actions for layer in e.info['layers'] if layer['source']!='original'}
        return {key:raw_meta(key) for key in sorted(tags)}
