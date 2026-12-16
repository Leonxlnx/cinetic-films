"""Stereo mix utilities. Source trims, gain and movement belong to the cue sheet."""
from inputs import *
from math import *
from fractions import Fraction
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import subprocess as sp,re
R=48000
FPS=60
def db(x):return 10.**(x/20.)
def dbfs(x):return 20.*log10(1.e-10+float(x))
def source(name):
    if name.endswith('.ogg'):return ROOT.parent/'assets/kenney-interface'/name
    return S/name
def contour(points,n):
    t,value=zip(*points)
    return np.interp(np.arange(n,dtype='float32')/R,t,value).astype('float32')
def read(name,at,duration,rate=1.):
    with sf.SoundFile(source(name)) as f:
        f.seek(max(0,round(f.samplerate*at)))
        x=f.read(round(f.samplerate*duration),dtype='float32',always_2d=True)
        hz=f.samplerate
    if x.shape[1]==1:x=np.repeat(x,2,axis=1)
    if rate==1. and hz==R:return x
    v=Fraction(R/(hz*rate)).limit_denominator(720)
    return signal.resample_poly(x,v.numerator,v.denominator,axis=0).astype('float32')
def trim(x,left,right):
    for duration,order in ((left,1),(right,-1)):
        k=min(len(x)//2,round(duration*R))
        x[::order][:k]*=np.sin(np.linspace(0.,pi*.5,k,dtype='float32'))[:,None]**2.
    return x
def rolloff(x,hp,lp):
    if hp:x=signal.sosfilt(signal.butter(2,hp,btype='high',fs=R,output='sos'),x,axis=0)
    if lp:x=signal.sosfilt(signal.butter(2,lp,btype='low',fs=R,output='sos'),x,axis=0)
    return x.astype('float32')
def make(spec):
    v=read(spec['source'],spec['source_s'],spec['duration_s'],spec['rate'])
    if spec['reverse']:v=v[::-1].copy()
    v=rolloff(v,spec['hp'],spec['lp'])
    v=trim(v,*spec['fades'])
    v*=db(spec['peak_db'])/max(1.e-8,np.max(np.abs(v)))
    if spec['automation']:v*=db(contour(spec['automation'],len(v)))[:,None]
    pan=spec['pan']
    if isinstance(pan,(tuple,list)):pan=np.linspace(*pan,len(v),dtype='float32')
    v[:,0]*=np.sqrt(1.-pan)
    v[:,1]*=np.sqrt(1.+pan)
    return v
def measure(path):
    cmd=['ffmpeg','-nostdin','-v','info','-threads','2','-i',str(path),'-vn','-filter_threads','1','-af','loudnorm=I=-14.4:TP=-1.9:LRA=12:print_format=json','-f','null','-']
    p=sp.run(cmd,stdout=sp.DEVNULL,stderr=sp.PIPE,check=True)
    data=json.loads(re.search(r'\{\s*"input_i".*?\}',p.stderr.decode('utf8','ignore'),re.S)[0])
    return {k:float(v)for k,v in data.items() if k.startswith('input_')}
class Mix:
    def __init__(self,frames):
        self.n=frames*(R//FPS)
        self.sum=np.zeros((self.n,2),'float32')
        self.rows=[]
    def cue(self,t,what,name,start,length,level,sync=0.,speed=1.,hp=0,lp=0,fade=(.012,.045),pan=0.,shape=None,reverse=False,role='effect'):
        frame=round(t*FPS)
        at=frame*(R//FPS)-round(sync*R/speed)
        spec=dict(frame=frame,action=what,role=role,source=name,source_s=start,duration_s=length,source_sync_s=sync,
                  rate=speed,reverse=reverse,timeline_sample=at,peak_db=level,hp=hp,lp=lp,fades=fade,pan=pan,automation=shape)
        y=make(spec)
        a=max(0,at)
        b=min(self.n,at+len(y))
        if a<b:
            self.sum[a:b]+=y[a-at:b-at]
            self.rows.append(spec)
    def finish(self,dest,cues,lim=-14.35,edges=(.033,.32)):
        v=trim(self.sum.copy(),*edges)
        sf.write(dest,v,R,subtype='FLOAT')
        meter=measure(dest)
        gain=lim-meter['input_i']
        for j in range(3):
            y=v*db(gain)
            future=ndimage.maximum_filter1d(np.max(abs(y),axis=1),int(.014*R),origin=-int(.004*R),mode='nearest')
            curve=np.minimum(1.,db(-1.93)/(future+1.e-8))
            curve=ndimage.minimum_filter1d(curve,int(.034*R),origin=int(.015*R))
            k=exp(-1./(.027*R))
            curve=1.+signal.lfilter([1.-k],[1.,-k],curve-1.)
            curve=ndimage.uniform_filter1d(np.minimum(curve,np.minimum(1.,db(-2.01)/(future+1.e-8))),round(.002*R))
            y*=curve[:,None]
            sf.write(dest,y,R,subtype='PCM_24')
            levels=measure(dest)
            print(levels,'gain',gain,'min trim dB',dbfs(curve.min()),flush=True)
            if abs(lim-levels['input_i'])<.14:break
            gain+=lim-levels['input_i']
        self.rows.sort(key=lambda e:e['frame'])
        cues.write_text(json.dumps(self.rows,indent=2,ensure_ascii=False),'utf8')
        dest.with_suffix('.json').write_text(json.dumps(dict(pre=meter,output=levels,trim=gain,sha256=digest(dest)),indent=2),'utf8')
