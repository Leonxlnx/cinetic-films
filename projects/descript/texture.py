"""Recorded gestures for a word editor, all at the contact sample.

A switch, a staple remover and a page make the attack palette. Each resonant
accent is excited by the actual recorded mechanism. The two ink transfers use
the magnitude contours of the same words as the image.
"""
from common import *
import cut,register
from register import microphone
from dataclasses import dataclass
from scipy import signal
from scipy.ndimage import uniform_filter1d
from fractions import Fraction
import soundfile as sf

def edge(x,i,tail):
    y=x.copy()
    if i:y[:i]*=np.sin(np.linspace(0,np.pi/2,i))[:,None]**2
    if tail:y[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None]**2
    return y
def peak_db(x):
    return float(db(np.max(np.abs(x))))
def peak(x,dbfs):
    return (x*gain(dbfs-peak_db(x))).astype('f')
def pan(x,pos,width=.57):
    if x.ndim==1:x=x[:,None]
    mid=x.mean(axis=1)
    side=(x[:,0]-x[:,-1])*.5*width
    z=np.stack([mid+side,mid-side],axis=1)
    if np.ndim(pos)==0:
        weights=np.asarray([1.-pos,1.+pos],'f')
    else:
        weights=np.stack([1.-pos,1.+pos],axis=1)
    return z*np.sqrt(weights)
def band(x,low=96,high=16000,order=2):
    sos=signal.butter(order,[low,high],btype='bandpass',output='sos',fs=SR)
    return signal.sosfiltfilt(sos,x,axis=0).astype('f')
def speed(x,rate):
    if abs(rate-1)<.00001:return x
    ratio=Fraction(1./rate).limit_denominator(250)
    return signal.resample_poly(x,ratio.numerator,ratio.denominator,axis=0).astype('f')
def mono(x):return x.mean(axis=1) if x.ndim>1 else x

@lru_cache(maxsize=24)
def read(key):
    source,t0,t1,contact=register.CLIPS[key]
    s,x=microphone.physical(source,t0,t1)
    nominal=round(contact*SR)-s
    if source in ('keyboard','catch') and key!='friction':
        hit,pk,ctr=register.local_hit(x,nominal)
        assert ctr>18
    else:hit=nominal
    return x,hit

@dataclass(frozen=True)
class Sample:
    x:np.ndarray
    hit:int
    source:str
    def norm(self,level):return Sample(peak(self.x,level),self.hit,self.source)
    def place(self,bus,i,level=0):
        l=i-self.hit
        a=max(0,l);b=min(len(bus),l+len(self.x))
        if a<b:bus[a:b]+=self.x[a-l:b-l]*gain(level)
        return l,b
    @property
    def duration(self):return len(self.x)/SR

@dataclass(frozen=True)
class Contact:
    frame:int
    action:str
    sample:Sample
    nominal:int|None=None
    def put(self,bus):
        return self.sample.place(bus,self.frame*SPF if self.nominal is None else self.nominal)

def impact(key,level,rate=1,position=0,reverse=False,cutoff=11900,amount=.52,ring=0):
    """What remains when a nearby desk does not rattle after the key."""
    x,at=read(key)
    y=speed(x,rate)
    at=round(at*len(y)/len(x))
    if reverse:y=y[::-1].copy();at=len(y)-1-at
    y=band(y,99,cutoff)
    y=pan(y,position)
    y=edge(y,min(at//2,180),min((len(y)-at)//2,1180))
    y=peak(y,0)
    # A quiet, slightly larger sounding body, fed from the switch actuator.
    if amount>0:
        dry=mono(y)
        lo=signal.sosfilt(signal.butter(1,930,fs=SR,output='sos'),dry).astype('f')
        lay=pan(peak(lo,0),position*.66)
        y=y+amount*lay
    if ring>0:
        # A physical impulse excites three short damped modes. Pitches are
        # tuned to the actual bass and keyboard attacks in this bar.
        T=np.arange(round(SR*.19),dtype='f')/SR
        modes=0
        drive=mono(y)[max(0,at-8):at+260]
        drive=drive*np.exp(-np.linspace(0,4,len(drive)))
        for j,(freq,amplitude,decay) in enumerate([(ring,1,.038),(ring*1.496,.68,.032),(ring*2.013,.42,.028)]):
            modes=modes+amplitude*np.sin(2*np.pi*freq*T)*np.exp(-T/decay)
        response=signal.fftconvolve(drive,modes)
        y=np.pad(y,((0,max(0,at+len(response)-len(y))),(0,0)))
        y[at:at+len(response)]+=pan(peak(response,-13),position*.5)
    return Sample(peak(y,level),at,key)

def layer(primary,secondaries,normalize=0):
    parts=[(primary,0)]+[(s,round(t*SR)) for s,t in secondaries]
    before=max(s.hit-delay for s,delay in parts)
    after=max(len(s.x)-s.hit+delay for s,delay in parts)
    bus=np.zeros((before+after,2),'f')
    for s,delay in parts:s.place(bus,before+delay)
    name='+'.join(s.source for s,_ in parts)
    return Sample(bus if normalize==0 else peak(bus,normalize),before,name)

def page(level,rate=.86,reverse=False,position=(-.22,.19),bright=0,choice='page'):
    x,at=read(choice)
    y=speed(x,rate)
    at=round(at*len(y)/len(x))
    if reverse:y=y[::-1].copy();at=len(y)-1-at
    y=band(y,246,10900 if bright else 7060)
    n=len(y)
    pos=np.linspace(*position,n,dtype='f')
    y=pan(y,pos)
    y=edge(y,min(round(.067*SR),n//4),min(round(.092*SR),n//3))
    return Sample(peak(y,level),at,choice)

def paper_speech(level,word=False):
    """An envelope follower puts the syllable boundaries into a page turn."""
    x=microphone.timed('paper',.036,.984)
    order=('one',) if word else cut.FULL
    src=abs(cut.piece(order))
    env=np.sqrt(np.clip(uniform_filter1d(src**2,round(.017*SR)),0,None))
    d=round((.398 if word else .81)*SR)
    y=signal.resample(x if not word else x[::-1],d,axis=0)
    y=band(y,455,9230)
    q=np.arange(d,dtype='f')/d
    data=np.interp(q,np.arange(len(env))/len(env),env)
    amount=.18+.82*(data/(np.quantile(env,.99)+1e-7))**.45
    y*=amount[:,None]
    y=edge(y,round(SR*.067),round(SR*.089))
    y=pan(y,.44*(q-.5))
    # Time the brightest friction against the last colored wave front.
    at=int(np.argmax(uniform_filter1d(mono(y)**2,round(.004*SR))))
    return Sample(peak(y,level),at,'paper + measured speech envelope')

def room(level):
    x,at=read('hall')
    x=band(x,190,8470)
    # Keep bright solo whistles low enough for the final brass. Reflections
    # are an original, short pair with no modulation of concert pitch.
    sos=signal.tf2sos(*signal.iirnotch(2425,1.52,fs=SR))
    y=signal.sosfilt(sos,x,axis=0)
    # Leave the third quarter note of the brass figure completely clear.
    y=y[:round(1.175*SR)]
    y=edge(y,round(.26*SR),round(.58*SR))
    y=pan(y,0)
    z=y.copy()
    for samples,amp,channel in [(563,.36,0),(738,.31,1),(1022,.18,0),(1701,.18,1)]:
        z[samples:,channel]+=y[:-samples,0]*amp
    # Actual first burst of claps, after the opening voices in this take.
    return Sample(peak(z,level),round(.106*SR),'hall')

EDIT='B'
@lru_cache(maxsize=3)
def effects(edit=EDIT):
    e=[]
    def add(f,text,voice):e.append(Contact(f,text,voice))
    # A sparse pulse in the gaps between the three syncopated opening hits.
    add(64,'The shot inside video parts at its center',
        impact('open',-13.1,.84,.12,amount=.56,ring=262))
    add(92,'The first word opens a slot for by',
        impact('soft',-10.9,.934,-.11,amount=.29,ring=392))
    add(114,'The final word enters on its baseline',
        impact('small',-10.3,1.01,.12,amount=.27,ring=523))
    add(185,'The selected word opens into the title field',
        page(-18.2,.96,True,(.25,-.11),choice='ruffle'))
    add(319,'Spoken waveform gives way to letters',
        paper_speech(-15.3))
    # Leave all three comparisons dry, including both sides of their rests.
    add(678,'Four is selected above the four-light clip',
        impact('soft',-13.8,.87,-.19,amount=.16))
    if edit=='A':
        delete=layer(impact('noble',-6.7,.84,.14,amount=.79,ring=293),
              [(impact('close',-12.5,.76,.14,amount=.4),.012)],-6.8)
    elif edit=='B':
        delete=layer(impact('noble',-6.4,.85,-.16,amount=.48,ring=293),
              [(impact('close',-7.5,.83,.15,amount=.42),.074)],-6.4)
    elif edit=='C':
        delete=layer(impact('small',-6.2,.96,-.13,amount=.59,ring=294),
              [(impact('open',-5.8,.78,.07,amount=.45),.096)],-5.8)
    else:raise KeyError(edit)
    add(720,'Delete removes the last word and its light cue',delete)
    add(847,'The right trim opens the sentence at cut',
        layer(impact('spring',-8.8,.79,0,amount=.48),
             [(page(-18.6,1.41,True),.045)],-8.6))
    add(964,'The two raised selections pass above and below count',
        page(-16.4,.95,False,(-.10,.14),choice='ruffle'))
    add(1116,'The repeated pickup leaves the script',
        impact('ctrl',-9.4,.92,-.13,amount=.54,ring=196))
    add(1246,'Three leaves its shot slot',
        layer(impact('return',-8.6,1.08,.24,amount=.35,ring=294),
              [(page(-17.8,1.12,True,(.36,-.14)),.136)],-8.9))
    add(1287,'Three is pasted before one',
        layer(impact('tail',-8.8,.82,-.26,amount=.60,ring=392),
              [(impact('close',-14.2,1.21,-.19),.008)],-8.5))
    add(1405,'The blue take passes over the red take',
        page(-12.9,1.15,False,(.32,-.24)))
    add(1620,'Captions opens beside the canvas',
        impact('strike',-11.9,.91,.26,amount=.25,ring=261))
    add(1674,'The green active-word style is applied',
        impact('small',-10.9,1.04,.22,amount=.25,ring=392))
    add(2131,'Applause rises under the finished opener',room({'A':-14.6,'B':-9.4,'C':-6.25}[edit]))
    add(2388,'The conclusion rolls over on its baseline',
        page(-16.7,.78,True,(.22,-.12),choice='ruffle'))
    add(2537,'The last syllable opens into the closing waveform',
        paper_speech(-17.8,True))
    return tuple(e)

def bus(edit=EDIT,write=True):
    z=np.zeros((LENGTH*SPF,2),'f')
    data=[]
    for e in effects(edit):
        a,b=e.put(z)
        data.append(dict(frame=e.frame,action=e.action,source=e.sample.source,
                         hit_sample=e.sample.hit,bus_sample=e.frame*SPF,
                         in_sample=a,out_sample=b,level_peak=round(peak_db(e.sample.x),2)))
    if write:dump(PROOF/'effects.json',data)
    for f,order in [(cut.RAW_PLAY,cut.FULL),(cut.UP_PLAY,cut.UP),(cut.DOWN_PLAY,cut.DOWN)]:
        assert np.max(np.abs(z[f*SPF:(f+cut.duration(order))*SPF]))==0
    return z

def steps():
    audition=[]
    for e in effects():
        x=e.sample
        print(e.frame,x.source,round(x.hit/SR,4),round(x.duration,3),
              round(peak_db(x.x),2),round(float(db(rms(x.x))),1),flush=True)
        audition.extend((peak(x.x,-5.7),np.zeros((round(.089*SR),2),'f')))
    sf.write(RESEARCH/'fx-designed.wav',np.concatenate(audition),SR,subtype='PCM_16')
if __name__=='__main__':
    steps()
    sf.write(BUILD/'gestures.wav',bus(),SR,subtype='FLOAT')
