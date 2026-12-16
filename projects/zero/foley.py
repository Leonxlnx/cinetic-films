"""Joseph Sardin recordings. Edit times in frames, source positions in seconds.

Loudness rides are relative to the strongest 16 ms interval of a cut.
Each annotated event names the position of a real recorded transient.
"""
from pathlib import Path
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import sys,math
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import soundfile as sf
from scipy import signal
from scipy.ndimage import uniform_filter1d
import numpy as np
from score import SR,N,db

SPF=SR//60
FX=P/'music'

@dataclass(frozen=True)
class Cut:
    f:int
    action:str
    source:int
    contact:float
    start:float
    end:float
    rate:float
    level:float
    pan:float=0.
    sweep:float=0.
    highpass:float=110.
    lowpass:float=14200.
    rise:float=.009
    fall:float=.038
    duck:float=0.
    air:float=.083

    def cue(self):
        return dict(frame=self.f,action=self.action)

def click(f,action,rate,level,pan,close=False):
    return Cut(f,action,1740,.0976,.057,.15 if close else .299,rate,level,pan,
               highpass=340,lowpass=13900.,fall=.024,duck=.93,air=.037)

def keys(f,action,contact,speed,level,pan):
    return Cut(f,action,1731,contact,contact-.021,contact+.06,speed,level,pan,
               highpass=700,lowpass=13600.,rise=.006,fall=.016,duck=.46,air=.039)

def grass(f,action,b,start,contact,end,speed,level,pan,sweep,duck):
    return Cut(f,action,b,contact,start,end,speed,level,pan,sweep,410.,6210. if speed>.56 else 5140.,
               .127,.18,duck,.14)

def drop(f,action,source,speed,level,pan=0.,full=False):
    return Cut(f,action,1384,source,source-.032,source+(.358 if full else .121),
               speed,level,pan,highpass=282.,lowpass=11800.,rise=.007,fall=.066,duck=1.085,air=.159)

def parts():
    # The unlabelled layers color a gesture or follow an annotated attack.
    # A quiet first 100 ms leaves the first guitar stroke alone.
    return [
        grass(22,'The two wet petal edges separate.',1812,.426,.608,.901,.553,-35.1,-.25,.78,.28),
        drop(61,'A drop forms the dot of the question mark.',.164,.81,-22.3,.19,True),
        keys(128,'“Build” takes the place of “Can”.',.166,.653,-26.4,-.17),
        keys(137,'',3.785,.58,-33.5,-.005),
        keys(148,'',2.381,.727,-29.3,.16),
        click(362,'Send the first v0 prompt.',1.027,-21.6,.285),
        grass(455,'The script rolls onto a single petal.',1816,3.349,3.712,4.118,.663,-33.5,.25,-.58,.33),
        Cut(522,'The veins wash over the function.',1532,.366,.291,.618,.528,-25.1,-.12,.44,466.,8610.,.072,.141,.71,.12),
        grass(580,'',1812,.701,.974,1.22,.63,-31.8,.115,.39,.2),
        keys(596,'The upright blade becomes a botanical print.',3.785,.51,-24.3,.01),
        click(801,'Play the first version in Preview.',.843,-22.3,.095,True),
        grass(855,'Petals open around the yellow center.',1816,3.239,3.749,4.649,.621,-34.2,.1,.51,.28),
        click(994,'Select the Play button in Edit.',1.154,-20.7,.115),
        keys(1057,'Enter the revision in Instructions.',2.381,.64,-25.1,-.32),
        keys(1063,'',2.498,.727,-30.1,-.29),
        keys(1071,'',.166,.58,-28.8,-.26),
        keys(1078,'',1.94,.496,-30.6,-.21),
        keys(1085,'',3.785,.707,-28.9,-.17),
        keys(1093,'',4.502,.743,-27.6,-.13),
        click(1182,'Apply the slider change.',.917,-20.7,-.178,True),
        grass(1222,'',1816,.302,.616,.966,.475,-33.6,.18,-.623,.25),
        drop(1316,'The letter o closes into the slider grip.',3.0334,.706,-22.6,-.02),
        Cut(1330,'',1532,.196,.137,.401,.483,-29.4,-.12,.456,300.,7920.,.097,.2,.39,.11),
        click(1365,'Press the new control.',.718,-24.3,-.17,True),
        grass(1476,'',1812,.243,.609,.911,.514,-35.6,.093,.54,.24),
        Cut(1498,'Reverse the test drag in Preview.',1532,.714,.672,.815,.751,-30.1,.192,
            highpass=612.,lowpass=4680.,rise=.038,fall=.084,duck=.43,air=.074),
        click(1710,'Publish Changes in the staged project.',.939,-21.3,.398),
        drop(1796,'The deployment preview changes to Ready.',1.736,.421,-25.2,.264),
        grass(1985,'The live flower crosses the portrait edge.',1816,3.335,4.028,4.562,.544,-31.2,-.067,.988,.53),
        grass(2013,'',1812,.704,.975,1.387,.431,-38.7,.07,-.848,.04),
        Cut(2079,'The pond spreads across the wide screen.',1532,.194,.113,.459,.62,
            -27.8,-.014,.615,202.,7311.,.121,.193,.67,.151),
        drop(2193,'Reverse the slider to open the flower again.',3.168,.642,-31.2,-.13),
        grass(2301,'Drag the flower into an overhead view.',1816,.665,1.076,1.665,.913,-34.6,-.055,-.777,.48),
        keys(2353,'The open flower becomes a print.',3.785,.418,-24.8,.0),
        grass(2420,'The petals collect along a diagonal.',1812,.229,.608,1.157,.434,-33.6,.063,.732,.27),
        grass(2491,'',1816,3.589,4.029,4.594,.559,-36.8,-.11,-.523,.17),
        drop(2526,'The diagonal exposes the stroke of the mark.',5.886,.545,-26.1,.057),
        grass(2567,'The two edges part for the complete mark.',1812,.367,.83,1.086,.691,-36.4,-.065,.824,.14),
    ]

@lru_cache(maxsize=7)
def source(code):
    with sf.SoundFile(FX/(str(code)+'.mp3')) as r:
        assert r.samplerate==SR
        return r.read(7*SR,dtype='float32',always_2d=True).mean(axis=1)

def filter_clip(x,hz,kind,order=2):
    if hz<=0.:return x
    return signal.sosfilt(signal.butter(order,hz,kind,fs=SR,output='sos'),x).astype(np.float32)

def prepare(c):
    unit=Fraction(c.rate).limit_denominator(192)
    raw=source(c.source)
    left=round(c.start*SR)
    src=raw[left:round(c.end*SR)].copy()
    offset=round((c.contact*SR-left)/float(unit))
    direct=signal.resample_poly(src,unit.denominator,unit.numerator,window=('kaiser',8.4))
    direct=filter_clip(filter_clip(direct,c.highpass,'highpass'),c.lowpass,'lowpass')
    ticks=np.arange(len(direct),dtype=np.float32)
    rise=np.sin(np.minimum(1.,ticks/max(1.,SR*c.rise))*math.pi*.5)**2
    tail=np.sin(np.minimum(1.,ticks[::-1]/max(1.,SR*c.fall))*math.pi*.5)**2
    direct*=rise*tail
    peak=np.sqrt(np.maximum(1e-10,uniform_filter1d(direct**2,round(.016*SR),mode='constant')).max())
    direct*=db(c.level)/peak
    pan=np.clip(c.pan+c.sweep*(ticks-offset)/max(len(direct),1),-.8,.8)
    stereo=np.empty((len(direct),2),np.float32)
    stereo[:,0]=direct*np.sqrt(1.-pan)
    stereo[:,1]=direct*np.sqrt(1.+pan)
    return stereo,offset

def early(image,c):
    if not c.air:return image
    room=filter_clip(image.T,6110.,'lowpass').T
    # Sparse early reflections only. The mono fold keeps the direct attack.
    tail=np.pad(image,((0,round(.088*SR)),(0,0)))
    for i,(ms,vol,bal) in enumerate([(12.96,.731,.28),(22.866,.591,-.26),
                                     (36.77,.423,.361),(54.17,.264,-.46),(87.44,.169,.11)]):
        a=round(ms*.001*SR)
        b=a+len(room)
        tap=room[:,::-1] if i%2 else room
        tail[a:b]+=tap*(vol*c.air*np.array([[1.-bal,1.+bal]],np.float32))
    return tail

def place(out,src,at):
    a=max(0,at)
    b=min(len(out),at+len(src))
    if b>a:out[a:b]+=src[a-at:b-at]

def dip(envelope,c):
    if c.duck<=0.:return
    width=.11 if c.source==1816 or c.source==1812 else .029
    tail=.256 if width>.06 else .113
    at=c.f*SPF
    start=max(0,at-round(3.*width*SR));end=min(N,at+round(3.*tail*SR))
    z=np.arange(start-at,end-at,dtype=np.float32)/SR
    amount=np.exp(-.5*(z/np.where(z<0.,width,tail))**2)*c.duck
    np.maximum(envelope[start:end],amount,out=envelope[start:end])

def effects():
    bus=np.zeros((N,2),np.float32)
    envelope=np.zeros(N,np.float32)
    for c in parts():
        data,ms=prepare(c)
        place(bus,early(data,c),c.f*SPF-ms)
        dip(envelope,c)
    return bus,envelope

def write_cues():
    import json
    cues=[p.cue() for p in parts() if p.action]
    assert all(0<=item['frame']<2700 for item in cues)
    assert sorted(set(q['frame'] for q in cues))==[q['frame'] for q in cues]
    (P/'cues.json').write_text(json.dumps(cues,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    return cues

if __name__=='__main__':print(len(write_cues()))
