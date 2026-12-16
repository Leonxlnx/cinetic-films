"""Locally composed effects. Every sample is either drawn from the credited CC0
microphones or generated here. The resonances are tuned to the actual record.
"""
from ears import *
from dataclasses import dataclass,field
from fractions import Fraction
from math import pi,cos,sin,log
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve
SOURCE=load(SEE/'origins.json')
TAU=2.*pi
F60=FS//60
def sec(x):return round(float(x)*FS)
def tick(f):return int(round(float(f)*F60))
def clock(n):return np.arange(int(n),dtype='f8')/FS
def easing(t,l=0.,r=1.):
    x=np.clip((t-l)/(r-l),0.,1.)
    return x*x*(3.-2.*x)
def sided(a):
    if a.ndim==2:return a
    return np.repeat(a[:,None],2,axis=1)
def lane(a,p):
    if p is None:return sided(a)
    k=as_mono(a)
    if isinstance(p,(tuple,list)):
        n=len(k)
        t=np.arange(n,dtype='f4')/n
        x=np.interp(easing(t),np.linspace(.0,1.,len(p)),p)
    elif isinstance(p,np.ndarray):x=p
    else:x=float(p)
    theta=(1.+np.clip(x,-1.,1.))*.25*pi
    return np.column_stack((k*np.cos(theta),k*np.sin(theta))).astype('f4')
def clean(a,floor=26.):
    y=band(a,floor,20400.,order=2)
    if len(y):y[-min(60,len(y)):]*=np.linspace(1.,.0,min(60,len(y)))[:,None] if y.ndim==2 else np.linspace(1.,.0,min(60,len(y)))
    return y
@dataclass
class Sound:
    data:np.ndarray
    anchor:int=0
    source:tuple=()
    @property
    def length(self):return len(self.data)
    @property
    def tail(self):return len(self.data)-self.anchor
    def reversed(self):return Sound(self.data[::-1].copy(),self.tail-1,self.source)
    def mono(self):return Sound(as_mono(self.data),self.anchor,self.source)
    def place(self,p):return Sound(lane(self.data,p),self.anchor,self.source)
    def gain(self,g):return Sound(self.data*g,self.anchor,self.source)
    def normal(self,q=1.):return Sound(unit(self.data,q),self.anchor,self.source)
    def repoint(self,x):return Sound(self.data,int(x),self.source)
    def reshape(self,x):return Sound(x,self.anchor,self.source)
class Layers:
    def __init__(self):self.studio=[]
    def add(self,s,level=.0,at=.0,pan=None,units='db'):
        if isinstance(s,np.ndarray):s=Sound(s)
        a=lane(s.data,pan)if pan is not None else sided(s.data)
        x=int(round(float(at)*FS))-s.anchor
        amplitude=ratio(level)if units=='db'else level
        self.studio.append((x,a,amplitude,s.source))
        return self
    def print(self,level=1.,clip=.0,trim=False):
        if not self.studio:raise ValueError('empty voice')
        head=min(t[0]for t in self.studio)
        tail=max(t[0]+len(t[1])for t in self.studio)
        y=np.zeros((tail-head,2),'f4')
        labels=[]
        for t,a,g,src in self.studio:
            i=t-head
            y[i:i+len(a)]+=a*g
            for key in src:
                if key not in labels:labels.append(key)
        if trim:y=clean(y)
        y=unit(y,level)
        if clip>.0:y=np.tanh(y*clip)/np.tanh(clip)
        return Sound(y,-head,tuple(labels))

def selected(k,ms):
    try:return SOURCE[k][str(ms)]
    except KeyError:return min(SOURCE[k].values(),key=lambda x:abs(x['ms']-ms))
def playback(y,speed):
    if abs(speed-1.)<.00001:return y.copy()
    p=Fraction(float(speed)).limit_denominator(2048)
    return signal.resample_poly(y,p.denominator,p.numerator,window=('kaiser',7.4)).astype('f4')
def run(y,positions,speed=1.,pre=1.):
    if speed>1.003:y=band(y,None,(20700./speed),order=5)
    return map_coordinates(y,[positions],order=3,mode='constant',cval=0.).astype('f4')
def mic(k,ms,speed=1.,length=.067,lead=.004,lo=74.,hi=16930.,overdrive=.0,roll=.007,reverse=False,attack='sharp'):
    row=selected(k,ms)
    origin=row['sample']
    raw=get(k)
    a=max(0,origin-sec(lead*speed))
    b=min(len(raw),origin+sec(length*speed))
    region=raw[a:b]
    pitch=playback(region,speed)
    anchor=round((origin-a)/speed)
    pose=band(pitch,lo,hi)
    y=trim(pose,.0016 if attack=='sharp'else .005,roll)
    y=unit(y,1.)
    if overdrive>.0:y=np.tanh(y*overdrive)/np.tanh(overdrive)
    take=Sound(y,anchor,(k+'@'+str(row['ms']),))
    return take.reversed() if reverse else take
def keycap(ms=6937,speed=1.,length=.071,velocity=1.):
    a=mic('keys',ms,speed,length,lo=167.,hi=12200.,overdrive=1.56)
    dry=a.data
    glue=band(dry,560.,2850.,order=2)
    impact=band(dry,194.,680.,order=2)
    color=.46+velocity*.54
    y=unit(dry*color+glue*.42+impact*.61,.985)
    return a.reshape(y)
def palm(ms=13476,speed=1.,length=.064):
    a=mic('palm',ms,speed,length,lo=83.,hi=5220.,overdrive=.57)
    bright=band(a.data,752.,6012.,order=1)
    return a.reshape(unit(a.data+bright*.78,1.))
def key_burst(frames,keys,speeds,levels,pans,rest=.0):
    base=frames[0]
    group=Layers()
    for i,f in enumerate(frames):
        spread=(f-base)/60.+rest
        p=pans[0]+(pans[1]-pans[0])*i/max(1,len(frames)-1)
        item=keycap(keys[i%len(keys)],speeds[i%len(speeds)],.058+(i%3)*.008)
        group.add(item,levels[i%len(levels)],spread,p)
    return group.print(clip=1.12)
def note_cloud(root=72.,length=.266,bend=-.087,fall=.092,attack=.0026,seed=1,soft=.51,inh=.0):
    """Thin unsympathetic edge modes fall away before the pitched body."""
    rng=np.random.default_rng(seed)
    t=clock(sec(length))
    fundamental=hz(root)
    integral=t+bend*.013*(1.-np.exp(-t/.013))
    room=np.zeros_like(t)
    tones=((1.,1.,1.),(2.003+inh,.316,.728),(3.001+inh*3,.127,.573),
           (4.212+inh*2,.084,.379),(6.076+inh*.6,.063,.176),(7.188+inh*2,.036,.105))
    for j,(freq,amp,age) in enumerate(tones):
        if fundamental*freq>18400.:continue
        color=1. if not j else (.23+soft*.86)
        phase=TAU*(fundamental*freq*integral+rng.uniform(-.041,.041))
        room+=amp*color*np.sin(phase)*np.exp(-t/(age*fall))
    m=(1.-np.exp(-t/max(.00014,attack)))
    return Sound(unit(trim((room*m).astype('f4'),.00036,min(length*.26,fall*.83)),1.),0,('partial synthesis',))
def chimes(note_id=84.,ms=1476,tail=.531,shine=.73,drift=.0,head=.011):
    """The actual 12537 Hz overtone, replayed at a measured harmonic."""
    f=hz(note_id)
    factor=f/12537.6
    row=selected('chime',ms)
    anchor=sec(head)
    t=clock(sec(tail+head))-head
    curve=t+drift*.066*(1.-np.exp(-t/.066))
    y=run(get('chime'),row['sample']+curve*FS*factor,max(1.,factor*(1+abs(drift))))
    y=band(y,max(100.,f*.286),min(18100.,f*(1.85+1.24*shine)),order=3)
    y=trim(y,head*.83,tail*.48)
    shape=np.exp(-np.maximum(t,.0)/max(.001,tail*.6))
    return Sound(unit((y*shape).astype('f4'),1.),anchor,('chime@'+str(row['ms']),))
def plip(q=72.,slope=.54,fall=.029,length=.182):
    t=clock(sec(length))
    pitch=hz(q)
    x=t-slope*.0118*(1.-np.exp(-t/.0118))
    # A tiny deceleration at the crown makes the released sound avoid a hard chirp.
    x+=.062*t*np.exp(-((t-.027)/.027)**2)
    phase=TAU*pitch*x
    body=np.sin(phase)+.23*np.sin(phase*2.013+.41)*np.exp(-t/.019)
    weak=np.sin(phase*.501)*np.exp(-t/.036)
    env=(1.-np.exp(-t/.00111))*np.exp(-t/fall)
    return Sound(unit(trim(((body+.238*weak)*env).astype('f4'),.00033,.015),1.),0,('contact synthesis',))
def soft_hit(q=48.,length=.107,bend=.43):
    t=clock(sec(length))
    f=hz(q)
    x=t+bend*.015*(1.-np.exp(-t/.015))
    y=np.sin(TAU*f*x)*np.exp(-t/(length*.267))
    y+=.228*np.sin(TAU*(2.08*f)*x-.28)*np.exp(-t/(length*.169))
    return Sound(unit(trim(y.astype('f4'),.0017,.035),1.),0,('membrane synthesis',))
def velvet(k='silk',mid=5969,duration=.29,velocity=.73,rise=.56,turn=.0,reverse=False,
           lo=183.,hi=6380.,curve=2.3):
    """A real frictional stroke with pitch, loudness and travel tied to one centre."""
    row=selected(k,mid)
    top=row['sample']
    t=clock(sec(duration))
    a=sec(duration*rise)
    u=t/duration
    before=np.clip(u/rise,0.,1.)
    after=np.clip((1.-u)/(1.-rise),0.,1.)
    shape=(easing(before)*easing(after))**(curve*.54)
    speed=velocity*(1.+turn*(2.*u-1.))
    p=np.cumsum(speed)
    p=top+(p-p[a])*(-1. if reverse else 1.)
    y=run(get(k),p,float(np.max(speed)))
    v=band(y,lo,hi)
    detail=band(y,max(lo,hi*.43),hi,order=2)
    v+=detail*.42*shape
    return Sound(unit((v*shape).astype('f4'),1.),a,(k+'@'+str(row['ms']),))
def follow(s,t,bpm=105.):
    return s*(60./bpm)+t
@lru_cache(maxsize=12)
def chamber(space,feedback):
    """Direct sound remains outside this short, bright, asymmetrical room."""
    rng=np.random.default_rng(8643+space*416+feedback)
    decay=(.164,.331,.656,.921)[space]*(1.+feedback*.065)
    length=sec(decay*.94)
    t=clock(length)
    taps=np.zeros(length,'f4')
    scale=[.7,1.,1.35,1.71][space]
    for k,j in enumerate((.0073,.0111,.0161,.0214,.0317,.0376,.0525,.0632,.0711,.0957)):
        i=sec((j+rng.uniform(-.00065,.00065))*scale)
        if i<len(taps):taps[i]=(1.-k*.077)*(1. if k%4 else -.7)
    n=rng.normal(size=length).astype('f4')
    n=band(n,371.,9890.-space*1130.)
    env=easing(t,.006*scale,.017*scale)*np.exp(-6.908*t/decay)
    hiss=n*env
    ir=taps*.47+hiss/np.sqrt(np.sum(hiss*hiss)+1.e-10)
    ir=band(ir,140.,15300.-space*1700.,order=2)
    return (ir/np.sqrt(np.sum(ir*ir)+1.e-10)).astype('f4')
def scatter(s,space,send=-14.,width=.78):
    if send is None:return s
    mono=as_mono(s.data)
    reflections=[fftconvolve(mono,chamber(space,j)).astype('f4')for j in (0,1)]
    end=max(map(len,reflections))
    wet=np.stack([pad(v,end)for v in reflections],axis=1)
    wet=width*wet+(1.-width)*wet.mean(axis=1,keepdims=True)
    dry=sided(s.data)
    clean0=wet*ratio(send)
    clean0[:len(dry)]+=dry
    return Sound(unit(clean0,1.),s.anchor,s.source)
