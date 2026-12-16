"""Small modelled resonances and tactile recordings, all on the picture sample clock."""
from compose import *
from dataclasses import dataclass

def mono(x):return x if x.ndim==1 else x.mean(axis=1)
def stereo(x):return x if x.ndim==2 else np.repeat(x[:,None],2,axis=1)
def mag(x):return float(np.max(np.abs(x)))
def decibels(x):return 20.*np.log10(max(1.e-12,float(x)))
def normalize(x,level):return x*(db(level)/max(1.e-9,mag(x)))
def clip_samples(t):return int(round(t*SR))
def ms(t):return int(round(t*48))
def lin(n):return np.linspace(0.,1.,n,dtype=np.float32)
def timeline(duration):return np.arange(clip_samples(duration))/SR

def colocate(x,pan=0.,width=.62):
    # Equal power per object. Preserve a little of the field recording's own width.
    direct=mono(x)
    side=(x[:,0]-x[:,1])*.5*width if x.ndim==2 else direct*.0
    if isinstance(pan,(tuple,list)):
        s=np.linspace(-.11,1.11,len(x))
        field=lerp(pan[0],pan[-1],slew(s))
    else:field=pan
    theta=(np.clip(field,-1.,1.)+1.)*np.pi*.25
    l=(direct+side)*np.cos(theta)
    r=(direct-side)*np.sin(theta)
    return np.stack((l,r),axis=1).astype('f')

def modal(root,duration=.19,bend=.027,hardness=.59,wood=.0):
    """Short damped modes, after the measured B, F sharp and A attacks in the record."""
    t=timeline(duration)
    m=np.zeros(len(t))
    modes=(1.,2.016+wood*.082,2.96+wood*.421,3.993+wood*.612,5.64,7.035)
    for k,ratio in enumerate(modes):
        f=ratio*root
        if f>17300:continue
        interval=.011/(1+k*.11)
        phase=2.*pi*f*(t+interval*bend*(1.-np.exp(-t/interval)))
        tau=duration/(5.8*(1.+.42*k+.07*k*k))
        amp=(.67*hardness)**k*(1.+.2*math.cos(k*1.17))
        m+=np.sin(phase+.19*k)*amp*np.exp(-t/tau)
    envelope=1.-np.exp(-t/(.00095-.00057*hardness))
    m*=envelope
    return fades(m.astype('f'),.00013,.012)

def pressure(root,length=.27,depth=1.5):
    t=timeline(length)
    x=2.*pi*root*(t+depth*.024*(1.-np.exp(-t/.024)))
    y=np.sin(x)*np.exp(-6.*t/length)
    y+=.13*np.sin(x*2.02)*np.exp(-9.*t/length)
    return fades(y.astype('f'),.002,.034)

def tension(t0,t1,f0,f1,volume=.6):
    n0,n1=max(0,clip_samples(t0)),max(1,clip_samples(t1))
    u=np.linspace(0.,1.,n0+n1)
    w=.24*u+.76*slew(u)
    pitch=f0*(f1/f0)**w
    phase=2.*pi*np.cumsum(pitch)/SR
    sig=np.sin(phase)+.43*np.sin(phase*1.989)+.13*np.sin(phase*3.018)
    return fades(sig.astype('f'),t0*.93,t1*.95)

def varnish(sound,seed=7067):
    n=clip_samples(.42)
    t=np.arange(n)/SR
    rng=np.random.default_rng(seed)
    ir=rng.standard_normal((n,2))
    env=np.exp(-t*17.9)*slew((t-.006)/.011)
    ir=bus(bus(ir*env[:,None],6450.),380.,'high')
    ir/=np.maximum(np.sqrt(np.sum(ir**2,axis=0)),1.e-6)
    for i,(time,vol) in enumerate(((.0077,.24),(.0139,.15),(.0212,.165),(.0344,.12),(.0592,.078))):
        ir[clip_samples(time),i%2]+=vol
        ir[clip_samples(time+.00115),1-i%2]+=vol*.55
    return sg.oaconvolve(sound,ir,axes=0)[:len(sound)].astype('f')

@dataclass
class Source:
    data: np.ndarray
    anchor: int
    title: str

class Foley:
    def __init__(self):
        self.raw={}
        self.events=[]
        self.direct=[]
        self.sum=np.zeros((SAMPLES,2),dtype=np.float32)
        self.send=np.zeros_like(self.sum)
        self.titles=set()
    def load(self,tag):
        if tag in self.raw:return self.raw[tag]
        suffix='ogg' if tag in {'1726','0785','1727','1730','0229'} else 'mp3'
        x=decode('foley/'+tag+'.'+suffix)
        self.raw[tag]=x
        return x
    def piece(self,tag,at,before=14,after=96,speed=1.,hi=120.,lo=11000.,
              reverse=False,shape=.7,origin='attack'):
        """at and margins are milliseconds in the published file, before retiming."""
        raw=self.load(tag)
        site=ms(at)
        first,last=max(0,site-ms(before)),min(len(raw),site+ms(after))
        src=raw[first:last].copy()
        if reverse:
            src=src[::-1].copy()
            contact=last-site-1
        else:contact=site-first
        if abs(speed-1.)>1.e-5:
            n=max(1,round(len(src)/speed))
            at=np.arange(n)*speed
            lower=np.minimum(np.int32(at),len(src)-2)
            blend=(at-lower).astype('f')[:,None]
            if speed>1.82:
                src=bus(src,17800./speed,'low',4)
            src=(src[lower]*(1.-blend)+src[lower+1]*blend).astype('f')
            contact=round(contact/speed)
        if hi>1:src=bus(src,hi,'high',2)
        if lo<21000:src=bus(src,lo,'low',3)
        f=min(.035,max(.002,(len(src)-contact)*.56/SR))
        e=min(.012,max(.0002,contact*.6/SR))
        src=fades(src,e,f)
        if shape>0:
            end=np.maximum(0,(np.arange(len(src))-contact)/(max(1,len(src)-contact)))
            src*=np.exp(-shape*end[:,None]).astype('f')
        if contact>=len(src):contact=len(src)-1
        return Source(src,contact,tag)
    def remember(self,f,action,take,contact,recording):
        self.direct.append((int(f),action,take.copy(),int(contact),str(recording)))
    def lay(self,f,x,level,pan=0.,stamp=None,verb=.14,anchor=None,shift=0.,name='tone',width=.62):
        if isinstance(x,Source):
            anchor=x.anchor if anchor is None else anchor
            name=x.title
            self.titles.add(name)
            x=x.data
        anchor=0 if anchor is None else int(anchor)
        x=normalize(colocate(x,pan,width),level)
        begin=round(f*SPF)-anchor+ms(shift)
        i,j=max(0,begin),min(SAMPLES,begin+len(x))
        if i>=j:raise ValueError((f,len(x)))
        y=x[i-begin:j-begin]
        self.sum[i:j]+=y
        self.send[i:j]+=y*verb
        self.events.append(dict(frame=round(float(f),3),start_sample=begin,attack_in_file=anchor,peak_db=level,
                                source=name,delay_ms=shift))
        if stamp:self.remember(int(round(f)),stamp,x,anchor,name)
    def note(self,f,root,peak=-24.,pan=0.,duration=.175,bend=.04,force=.78,wood=.14,**kw):
        self.lay(f,modal(root,duration,bend,force,wood),peak,pan=pan,anchor=45,name='resonance',**kw)
    def thump(self,f,root,peak=-25.,length=.25,**kw):
        self.lay(f,pressure(root,length),peak,anchor=105,name='pressure',**kw)
    def key(self,f,j=0,peak=-18.,pan=0.,speed=1.,stamp=None,body=0.,shift=0.,verb=.105):
        points=(184,628,1273,1654,2040,2720,3294,3787,4409,5048,5719,6115,6534,7319)
        x=self.piece('1726',points[j%len(points)],before=12,after=84,speed=speed,hi=119.,lo=9940.)
        self.lay(f,x,peak,pan,stamp,verb,shift=shift)
        if body>.0:
            self.note(f,232.*speed,peak-7.,pan,.12,.13,force=.72,verb=.104)
    def mouse(self,f,release=False,peak=-16.,pan=0.,speed=1.,stamp=None,shift=0.,verb=.114):
        x=self.piece('1742',246 if release else 101,before=14,after=95,speed=speed,hi=195.,lo=10800.)
        self.lay(f,x,peak,pan,stamp,verb,shift=shift)
    def ratchet(self,f,i,peak=-24.,pan=.0,speed=1.,stamp=None,shift=0.):
        positions=(280,366,508,944,999,1128,1669,1733,1814,1889,1983,2255,2314,2379,2578)
        x=self.piece('2668',positions[i%len(positions)],before=9,after=42,speed=speed,hi=525.,lo=10800.)
        self.lay(f,x,peak,pan,stamp,.13,shift=shift)
    def return_key(self,f,j,peak,pan,stamp):
        self.key(f,j,peak,pan,.83,stamp,verb=.196)
        self.lay(f,self.piece('2843',156,16,214,.88,188.,5800.,shape=1.6),peak-4.9,pan,.0,verb=.155,shift=1.3)
        self.thump(f,96.,peak-4.,length=.186,pan=pan,verb=.08)
        self.note(f,370.,peak-10.,pan,.142,.08,.56,.58,verb=.19,shift=4.)
    def air(self,f,centre,adjacent=(168,156),speed=1.,peak=-23.,pan=(-.42,.3),
            tag='1106',flip=False,low=4900.,high=615.,verb=.21,stamp=None,shift=0.):
        x=self.piece(tag,centre,*adjacent,speed,high,low,flip,.18)
        t=np.arange(len(x.data))
        kernels=np.where(t<x.anchor,.37*max(8,x.anchor),.37*max(8,len(t)-x.anchor))
        envelope=np.exp(-.5*((t-x.anchor)/kernels)**2).astype('f')
        y=Source(x.data*envelope[:,None],x.anchor,x.title)
        self.lay(f,y,peak,pan,stamp,verb,shift=shift,width=.72)
    def finish(self):
        guard.budget(ROOT,10)
        out=self.sum+varnish(self.send)
        fades(out,.006,.165)
        return out
    def evidence(self):
        cues=[]
        loc=[]
        takes={}
        for i,(f,name,x,anchor,source) in enumerate(sorted(self.direct,key=lambda e:e[0])):
            cues.append(dict(frame=f,action=name))
            k=f'event_{i:02d}'
            takes[k]=x
            loc.append(dict(frame=f,action=name,ref=k,hit_sample=anchor,source=source))
        assert len({c['frame'] for c in cues})==len(cues)
        exportjson('cues.json',cues)
        exportjson('test/hits.json',loc)
        exportjson('test/scorelog.json',dict(sources=sorted(self.titles),events=self.events))
        np.savez_compressed('test/hits.npz',**takes)
        print('edited recordings',sorted(self.titles),'direct',len(cues),'layers',len(self.events))

