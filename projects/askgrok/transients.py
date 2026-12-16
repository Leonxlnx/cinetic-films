"""Small stereo sounds with a named point of contact.

Time inside a Sound can run before its attack. The integer anchor is preserved by
rate changes, filtering and layering. This lets a reverse attack, a contact and
a softly delayed tail share a precise picture frame.
"""
from music_source import *
from dataclasses import replace
from fractions import Fraction

FIELD=P/'sources/field'
PI2=2.*math.pi
def duration(s):return int(round(s*R))
def timer(seconds):return np.arange(duration(seconds),dtype='float64')/R

def channel_pair(x):
    y=np.asarray(x,dtype='float32')
    if y.ndim==1:return np.ascontiguousarray(np.repeat(y[:,None],2,axis=1))
    if y.ndim==2 and y.shape[1]==2:return np.ascontiguousarray(y)
    raise ValueError(y.shape)
def trim_env(n,left=0,right=0):
    a=np.ones(n,dtype='float32')
    for sl,edge in ((slice(None),left),(slice(None,None,-1),right)):
        d=min(n,max(0,int(edge)))
        if d:a[sl][:d]*=np.sin(np.linspace(0.,math.pi*.5,d))**2
    return a
def put(out,clip,offset=0):
    end=offset+len(clip)
    if offset>=len(out) or end<=0:return
    lo=max(0,offset)
    hi=min(len(out),end)
    out[lo:hi]+=clip[lo-offset:hi-offset]
def unit(x):
    return x/max(1.e-8,np.max(np.abs(x)))
def norm_pan(amount):
    # Constant-power pan. At zero each channel is passed at unity.
    q=PI2*.125*(np.clip(np.asarray(amount),-1.,1.)+1.)
    return (np.stack((np.cos(q),np.sin(q)),axis=-1)*math.sqrt(2.)).astype('float32')
def ease(t,a,b):
    if b==a:return (np.asarray(t)>=a).astype(float)
    q=np.clip((t-a)/(b-a),0.,1.)
    return q*q*(3.-2.*q)
def band(x,lower=None,upper=None,degree=2):
    out=x
    for cutoff,kind in ((lower,'highpass'),(upper,'lowpass')):
        if cutoff is None:continue
        filt=signal.butter(degree,cutoff,btype=kind,fs=R,output='sos')
        out=signal.sosfilt(filt,out,axis=0)
    return np.asarray(out,dtype='float32')
def freq(midi):return 440.*2.**((midi-69.)/12.)

@dataclass(frozen=True)
class Sound:
    y:np.ndarray
    attack:int=0
    def __post_init__(self):
        if self.y.ndim!=2 or self.y.shape[1]!=2:raise ValueError(self.y.shape)
        if not len(self.y):raise ValueError('zero length')
    @classmethod
    def of(cls,x,attack=0):return cls(channel_pair(x),int(attack))
    def __len__(self):return len(self.y)
    @property
    def peak(self):return float(np.max(np.abs(self.y)))
    @property
    def mono(self):return self.y.mean(axis=1)
    @property
    def time(self):return (np.arange(len(self))-self.attack)/R
    def apply(self,x):return Sound.of(x,self.attack)
    def mul(self,m):return self.apply(self.y*np.asarray(m,dtype='float32'))
    def level(self,db):return self.mul(gain(db))
    def to(self,db):return self.mul(gain(db)/max(1.e-7,self.peak))
    def place(self,buffer,at):put(buffer,self.y,int(round(at))-self.attack)
    def offset(self,s):return replace(self,attack=self.attack-duration(s))
    def pan(self,amount):return self.mul(norm_pan(amount))
    def band(self,lo=None,hi=None,degree=2):return self.apply(band(self.y,lo,hi,degree))
    def speed(self,rate):
        step=Fraction(1./float(rate)).limit_denominator(350)
        out=signal.resample_poly(self.y,step.numerator,step.denominator,axis=0,window=('kaiser',7.9))
        return Sound.of(out,round(self.attack*step))
    def taper(self,start=0.,end=.003):
        return self.mul(trim_env(len(self.y),duration(start),duration(end))[:,None])
    def mirror(self):return Sound.of(self.y[::-1],len(self)-1-self.attack)
    def decay(self,seconds):
        return self.mul(np.exp(-np.maximum(self.time,0.)/seconds)[:,None])
    def narrow(self,ratio):
        center=self.y.mean(axis=1,keepdims=True)
        return self.apply(center+(self.y-center)*ratio)
    def part(self,start,stop):
        lo=max(0,self.attack+duration(start))
        hi=min(len(self),self.attack+duration(stop))
        return Sound.of(self.y[lo:hi],self.attack-lo)

def layers(*events):
    if not events:raise ValueError('No sounds')
    head=max(0,*[a.attack for a in events])
    tail=max(0,*[len(a)-a.attack for a in events])
    z=np.zeros((head+tail,2),'float32')
    for item in events:item.place(z,head)
    return Sound.of(z,head)

@functools.lru_cache(maxsize=6)
def recording(label):
    src=FIELD/(label+'.wav')
    x,r=sf.read(src,dtype='float32')
    assert r==R
    return channel_pair(x)
def sample(label,start,before=.003,after=.062,trim=.007):
    src=recording(label)
    i=max(0,start-duration(before))
    j=min(len(src),start+duration(after))
    return Sound.of(src[i:j],start-i).taper(before*.6,trim)

# Attacks are source samples, not source milliseconds. These were located in the
# field recordings by amplitude and checked separately against the audible onset.
KEYS=(7968,114254,119765,173363,282193,292943,431272,457169,536641,599594,
      617299,693008,782169,990088,1121443,1200194,1245928,1316592,1431408,
      1437267,1603723,1623936,1687344,1741260)

@functools.lru_cache(maxsize=90)
def move_key(index,rate=1.,tone=8200.):
    return sample('imac',KEYS[index%len(KEYS)],.00125,.034,.010).speed(rate).band(
        490.,tone,degree=3).to(0.)
@functools.lru_cache(maxsize=4)
def press_field(up=False):
    return sample('touch',11725 if up else 6003,.006,.076,.010).band(125.,14300.,2).to(0.)

def overtone(note,seconds=.195,decay=.052,bend=.22,fall=.0095,
              spread=.075,shape=0,glint=.22):
    """Three soft partials. The upper one briefly describes the sign of the question."""
    hz=freq(note)
    t=timer(seconds)
    theta=PI2*hz*(t+bend*fall*(1.-np.exp(-t/fall)))
    body=np.sin(theta)*np.exp(-t/decay)
    third=np.sin(theta*(2.012+shape*.008)+.43)*np.exp(-t/(.56*decay))
    high=np.sin(theta*(3.92+shape*.086)+.22)*np.exp(-t/(.257*decay))
    airy=glint*third+.55*glint*high
    imbalance=np.sin(theta*2.035+.56)*np.exp(-t/(.43*decay))*spread
    mono=body+airy
    y=np.stack([mono-imbalance,mono+imbalance],axis=1)
    return Sound.of(y).taper(.00087,.024).to(0.)

def nudge(hz=190.,length=.118,fall=.016,tilt=1.38):
    t=timer(length)
    theta=PI2*hz*(t+tilt*fall*(1.-np.exp(-t/fall)))
    envelope=np.exp(-t/(length*.217))
    y=np.sin(theta)*envelope+.06*np.sin(2.2*theta+.53)*envelope**1.5
    return Sound.of(y).taper(.00125,.019).to(0.)

def noise(width,seed=1,independent=.16,lo=270.,hi=5200.):
    n=duration(width)
    a=np.random.default_rng(seed)
    same=a.standard_normal((n,1)).astype('float32')
    opposite=a.standard_normal((n,2)).astype('float32')
    return Sound.of(same*(1.-independent)+independent*opposite).band(lo,hi).to(0.)

def echo(hit,delay,attenuation,pan=None,lo=280.,hi=6900.):
    ret=hit.offset(delay).band(lo,hi).level(attenuation)
    return ret if pan is None else ret.pan(pan)

def tactile(which,note=74.,number=0,sign=1.,style=.0):
    key=move_key(number,.50+.13*style)
    if which==0:
        body=overtone(note,.167,.032,.15*sign,.0052,.09,shape=number%4,glint=.22)
        low=nudge(freq(note-18.),.125,.0095,1.10)
        out=layers(key.level(-2.2),body.level(-5.),low.level(-5.4))
    elif which==1:
        bite=press_field(True).speed(.87+.25*style).decay(.025).to(-2.4)
        solid=overtone(note-12.,.257,.061,.55*sign,.006,.05,glint=.46)
        voice=overtone(note+.18,.112,.021,.41*sign,.013,.13,shape=3,glint=.31)
        out=layers(key.level(-6.3),bite,solid.level(-3.5),voice.level(-9.).offset(.0036))
    elif which==2:
        high=overtone(note+7.,.213,.049,-.34*sign,.009,.12,shape=3,glint=.16)
        body=overtone(note,.20,.052,.17*sign,.009,.15,glint=.23)
        soft=press_field(False).speed(.75+.16*style).band(1120.,6700.).to(-3.7)
        out=layers(soft,key.level(-6.9),body.level(-5.8),high.level(-11.).offset(.036))
    elif which==3:
        # A single recorded attack into a short, pitched digital resonance.
        rounded=move_key(number,.28+.06*style,6600.).level(-3.2)
        clean=overtone(note-12.,.214,.047,.39*sign,.008,.062,shape=1,glint=.66)
        soft=nudge(freq(note-19.),.092,.007,1.03)
        out=layers(rounded,clean.level(-6.1),soft.level(-4.3),
                noise(.045,42+number,.56,2600.,8800.).decay(.006).taper(.001,.012).level(-18.))
    else:raise KeyError(which)
    return out.to(0.)

def scatter(layer,stages):
    return layers(layer,*[echo(layer,*event) for event in stages])

def identity(which,level=-8.,note=74.,number=3,sign=1.):
    a=tactile(which,note,number,sign,.2).pan(-.055)
    b=tactile(which,note+(7. if sign>0 else -5.),number+1,-sign,.54).pan(.09)
    pair=layers(a,b.offset(.098).level(-2.7))
    return scatter(pair,[(.087,-22.2,.22),(.157,-25.,-.29)]).to(level)

def assignments():
    parts=np.zeros((duration(12.),2),'float32')
    for k in range(4):
        base=duration(.14+k*2.91)
        identity(k,-7.2,74.,4,1.).place(parts,base)
        for j,(delta,tone) in enumerate(zip((.79,1.27,1.68,2.1),(74,69,76,71))):
            a=tactile(k,tone,9+j,1. if j%2==0 else -1.,float(j%3)*.33)
            a.to(-8.1).place(parts,base+duration(delta))
    sf.write(AUD/'identities.wav',parts,R,'PCM_24')

def test():
    clip=Sound.of(np.linspace(0.,1.,480),192)
    bed=np.zeros((1000,2),'float32')
    clip.place(bed,300)
    assert np.allclose(bed[108:588],clip.y)
    mix=layers(clip,clip.offset(.015))
    assert np.allclose(mix.y[:480],clip.y)
    assert np.allclose(mix.y[720:],clip.y)
    assert mix.attack==192
    long=clip.speed(.5)
    assert len(long)==960 and long.attack==384
    assert np.allclose(norm_pan(0.),np.ones(2))
    print('Exact sample anchors survive layering, rate and pan.')
if __name__=='__main__':
    guard.budget(P,10)
    test()
    for arg in sys.argv[1:]:globals()[arg]()
