"""Windward | editable recording selection and transient landmarks."""
from score import *
from functools import lru_cache
import zipfile,io,json
from dataclasses import dataclass
from scipy import ndimage
import math
BASE=D/'src/sound'
TAPES={
 'graphite':'pencil_write.flac',
 'flap':'wings_flap_large.flac',
 'cloth':'fabric-rustling-0.ogg',
 'drop':'object-dropping-into-water-0-0.ogg',
 'rope':'tree-creaking-1.flac',
 'page1':'various-paper-sound-effects-4.mp3',
 'page2':'various-paper-sound-effects-5.mp3',
 'page3':'various-paper-sound-effects-6.mp3',
 'page4':'various-paper-sound-effects-7.mp3',
 's1':'water-waves-0.flac',
 's2':'water-waves-1.flac',
 's3':'water-waves-3.flac',
 'sea1':'beach-ocean-waves-0.flac',
 'sea2':'beach-ocean-waves-2.flac',
 'sea3':'beach-ocean-waves-3.flac'
}
@lru_cache(maxsize=32)
def reel(k):
 guard.budget(D,10)
 p=BASE/TAPES[k]
 if not p.exists() and k in ('graphite','flap'):
  # Use only the named FLAC members. No need to extract the archive to the workspace.
  zname,member=('pencil-sounds-0.zip','flac/pencil_write.flac') if k=='graphite' else ('large-wings-flap-0.zip','wings_flap_large.flac')
  with zipfile.ZipFile(BASE/zname) as z:data=io.BytesIO(z.read(member))
 else:data=p
 y,s=sf.read(data,dtype='float32',always_2d=True)
 if y.shape[1]==1:y=np.repeat(y,2,axis=1)
 if s!=SR:y=signal.resample_poly(y,SR,s,axis=0)
 return y.astype(np.float32)
def filtration(x,hz=80,air=13800,n=2):
 data=x
 if hz>0:data=signal.sosfilt(signal.butter(n,hz,btype='highpass',fs=SR,output='sos'),data,axis=0)
 if 500<air<SR/2:
  data=signal.sosfilt(signal.butter(n,air,btype='lowpass',fs=SR,output='sos'),data,axis=0)
 return data.astype(np.float32)
def dbfs(y):
 return 20*np.log10(1.e-10+np.sqrt(np.mean(y*y)))
def envelope(x,ms=5.):
 count=max(1,int(ms*SR/1000))
 q=x[:len(x)//count*count]
 return np.sqrt(np.mean(q.reshape((-1,count,q.shape[1]))**2,axis=(1,2)))
def survey():
 for k in TAPES:
  x=reel(k)
  y=filtration(x,170)
  amp=envelope(y,5.)
  onset=np.maximum(0,amp-np.roll(amp,2))
  peaks=signal.find_peaks(amp,distance=33,prominence=np.max(amp)*.105)[0]
  hits=signal.find_peaks(onset,distance=21,prominence=np.max(amp)*.095)[0]
  def at(v):return ', '.join(f'{t*.005:.3f}' for t in v[:28])
  print(f'{k:<9} {len(x)/SR:.2f} s  {dbfs(y):.1f} rms  {peak(y):.1f} peak   hits {at(hits)}   bodies {at(peaks)}',flush=True)
if __name__=='__main__':survey()


def edge(x,attack,tail):
 a=min(sample(attack),len(x)//2)
 b=min(sample(tail),len(x)//2)
 if a:x[:a]*=np.sin(np.linspace(0,np.pi/2,a,dtype='f')[:,None])**2
 if b:x[-b:]*=np.cos(np.linspace(0,np.pi/2,b,dtype='f')[:,None])**2
 return x
def spread(x,side=1.,pan=0):
 center=(x[:,:1]+x[:,1:2])*.5
 y=(x-center)*side+center
 if isinstance(pan,(int,float)):p1=p2=pan
 else:p1,p2=pan
 t=np.linspace(0,1,len(y),dtype='f')
 t=t*t*(3-2*t)
 pos=((p1+(p2-p1)*t)+1)*math.pi*.25
 y[:,0]*=np.cos(pos)*np.sqrt(2)
 y[:,1]*=np.sin(pos)*np.sqrt(2)
 return y
def sheen(x,early):
 # Early reflections with short, nonidentical paths. No wash over the beat.
 if early<=.001:return x
 n=sample(.154)
 y=np.zeros((len(x)+n,2),'f')
 y[:len(x)]=x
 room=filtration(x,225,6580)
 for j,(sec,dbgain) in enumerate(((.0122,-10),(.0206,-12),(.0332,-15),(.0521,-18),(.0879,-21),(.119,-25),(.149,-28))):
  off=sample(sec)
  y[off:off+len(room)]+=room[:,::-1 if j%2==0 else 1]*db(dbgain)*early
 return y
def strength(x,l=65):
 y=filtration(x,130,10400,1)
 base=envelope(y,5.)
 if len(base)==0:return dbfs(y)
 amp=ndimage.uniform_filter1d(base*base,size=max(1,int(l/5)),mode='constant')
 return 10*np.log10(1.e-12+np.max(amp))
@dataclass(frozen=True)
class CuePart:
 key:str
 start:float
 end:float
 touch:float
 level:float
 speed:float=1.
 hi:int=114
 lo:int=14500
 pan:object=0.
 width:float=.77
 offset:float=0.
 attack:float=.022
 tail:float=.081
 room:float=.18
 flip:bool=False
 def play(self):
  raw=reel(self.key)
  start=sample(self.start);end=min(sample(self.end),len(raw))
  x=raw[start:end].copy()
  assert 0<abs(self.speed)<6 and len(x)>sample(.015) and start<=sample(self.touch)<end, (self,end/SR)
  hit=sample(self.touch)-start
  if self.flip:hit=len(x)-hit-1;x=x[::-1].copy()
  if self.speed!=1:
   k=round(self.speed*100.)
   x=signal.resample_poly(x,100,k,axis=0)
   hit=round(hit*100/k)
  x=filtration(x,self.hi,self.lo)
  x=edge(x,self.attack,self.tail)
  x=spread(x,self.width,self.pan)
  x=sheen(x,self.room)
  gain=min(self.level-strength(x),self.level+18.-peak(x))
  x*=db(gain)
  return x,hit-sample(self.offset)
@dataclass(frozen=True)
class Contact:
 frame:int
 action:str
 layers:tuple
 def play(self):
  clips=[part.play() for part in self.layers]
  marker=max(0,max(h for _,h in clips))
  end=marker+max(0,max(len(x)-h for x,h in clips))
  sound=np.zeros((end,2),'f')
  for x,h in clips:sound[marker-h:marker-h+len(x)]+=x
  return sound,marker
 def obj(self):return dict(frame=self.frame,action=self.action)
P=CuePart
def event(frame,name,*parts):return Contact(frame,name,parts)
def mouthful():
 # Sound from ink, fabric, the boat and the sea. Transient marks are in the source files, in seconds.
 return [
  event(2,'The dry bristles pull the first streak to the right',
   P('cloth',5.04,6.17,5.415,-23.7,1.63,171,12200,(-.31,.45),.23,room=.3),
   P('graphite',.22,.58,.285,-29.3,.62,430,8690,(-.25,.25),.61,tail=.16),
   P('s1',.015,.45,.08,-30.7,.76,83,2340,-.08,.22,tail=.25)),
  event(44,'The nib draws out the port side of the sail',
   P('cloth',8.11,9.24,8.445,-24.3,1.51,186,14660,(-.28,-.04),.12),
   P('graphite',.57,.79,.7,-31.2,1.27,470,9350,-.11,.48)),
  event(73,'The brush turns across the leech',
   P('cloth',13.49,14.29,13.92,-26.7,1.41,216,11900,(.22,-.06),.61,room=.21)),
  event(99,'The ink splits at the breather hole',
   P('drop',2.032,2.52,2.135,-24.6,1.22,176,4220,-.02,.37,room=.6)),
  event(132,'Graphite sharpens the mast and the sail outline',
   P('graphite',0,1.267,.005,-23.,1.16,277,12500,(-.14,.22),.48,attack=.003,room=.32),
   P('cloth',11.16,11.86,11.49,-31.6,1.45,263,11200,(.03,-.08),.67,offset=.17)),
  event(198,'The hull gains its dark painted strake',
   P('rope',.068,1.228,.48,-29.4,1.35,131,6550,(-.14,.21),.34,room=.3),
   P('cloth',16.43,17.13,16.78,-29.2,1.02,132,9440,.09,.49,offset=-.11)),
  event(288,'The pennant pulls tight on the mast',
   P('page3',.062,.573,.325,-27.9,1.55,264,8410,-.17,.54,room=.32)),
  event(345,'A loaded brush starts to paint the sail',
   P('cloth',6.43,7.86,6.90,-24.,1.36,134,11500,(-.05,-.27),.62,room=.26),
   P('s3',.124,.723,.4,-30.8,1.03,215,4180,-.08,.31,offset=.04,tail=.18)),
  event(398,'The bristles fan out over the mainsail',
   P('cloth',10.18,11.32,10.835,-26.2,.96,147,10900,(-.26,.06),.45,room=.14)),
  event(445,'The jib takes the next wash of color',
   P('cloth',18.26,19.5,18.59,-26.2,1.46,157,12040,(.04,.34),.6,room=.36)),
  event(521,'Cream ink catches the stitched seam',
   P('graphite',.14,.76,.285,-28.3,.87,348,10250,(-.41,.4),.4,room=.35),
   P('cloth',8.31,9.043,8.885,-30.1,.8,170,7340,.1,.61,offset=-.068)),
  event(648,'The lettering gives way to two feathered strokes',
   P('page2',.036,.49,.27,-28.4,.91,235,8630,.1,.46,room=.13),
   P('cloth',2.83,3.54,3.295,-26.1,.87,210,9700,(-.11,.28),.38,offset=.047)),
  event(756,'Wind reaches the free edge of the painted sail',
   P('flap',1.004,1.57,1.2,-26.9,.5,83,3200,(.14,-.38),.09,room=.38),
   P('cloth',16.33,17.91,16.965,-27.3,.91,155,11820,(.13,-.37),.42,offset=.12,room=.41)),
  event(847,'A fold travels through the red pennant',
   P('page1',.014,.471,.235,-27.3,.72,138,6310,(.31,-.15),.41,room=.36),
   P('cloth',.79,1.82,1.27,-30.7,.89,111,11880,(.14,-.38),.47,offset=.09)),
  event(943,'The fold changes into a scarf',
   P('page3',.03,.66,.325,-28.1,.84,151,6160,-.16,.52),
   P('cloth',5.18,5.92,5.81,-29.7,.91,147,8820,(.12,-.16),.31,offset=.178)),
  event(1070,'The skipper blinks and shifts at the tiller',
   P('rope',.17,1.075,.275,-30.1,1.3,146,4490,.14,.41,room=.43),
   P('cloth',11.6,11.924,11.73,-32.2,1.35,302,6460,-.04,.34)),
  event(1145,'A loose feather lifts off the red bill',
   P('page2',.14,.47,.27,-34.9,1.57,387,9780,(.26,.15),.19,tail=.065,room=.12),
   P('cloth',4.98,5.83,5.415,-32.9,1.25,287,8020,(.29,.06),.41,offset=.036,room=.28)),
  event(1234,'Light catches the reflection in the eye',
   P('drop',5.14,5.77,5.24,-29.1,1.7,463,11100,.03,.37,room=.81)),
  event(1315,'The blue bead breaks on the canvas',
   P('drop',3.607,4.35,3.72,-22.4,.81,97,9350,.01,.58,room=.51),
   P('s1',.035,.85,.08,-27.1,1.06,161,7750,(-.11,.17),1.,offset=.053),
   P('sea2',.024,2.16,.525,-32.6,1.47,192,6360,-.04,.96,offset=.24,attack=.26,tail=.33)),
  event(1386,'The crest lifts the type',
   P('sea1',.1,3.83,1.455,-33.5,1.32,285,7890,(.23,-.16),.97,attack=.52,tail=.47)),
  event(1514,'The letters sink into the wave',
   P('s3',.19,1.61,.75,-26.9,1.29,163,6960,(.12,-.35),.81,tail=.27)),
  event(1590,'The motion guide crosses the swell',
   P('cloth',10.13,11.15,10.48,-30.8,.94,162,9520,(-.41,.39),.72,room=.36),
   P('s1',.11,.99,.67,-31.4,.74,192,5390,(-.22,.39),.73,offset=.11,flip=True,attack=.28)),
  event(1675,'The keel joins its floating support',
   P('drop',.275,.934,.435,-26.8,1.28,99,5240,.04,.48,room=.36),
   P('rope',2.82,3.55,3.13,-29.,1.02,120,4900,-.07,.6,offset=.026)),
  event(1740,'The bow sends the first jet over the rail',
   P('s2',.05,2.22,.42,-26.4,1.19,123,12800,(.24,-.14),.88,attack=.1,tail=.24),
   P('rope',1.14,1.85,1.395,-32.7,.76,151,7320,.14,.45)),
  event(1825,'The breaker sweeps across the picture',
   P('sea3',.015,2.73,.835,-22.7,1.04,97,12300,(.26,-.34),1.,tail=.58,attack=.22),
   P('flap',2.065,2.562,2.245,-29.1,.53,52,2190,(.01,-.11),.33,offset=.18,room=.39)),
  event(1886,'The loop starts on a crest',
   P('s2',.42,1.85,.645,-26.7,1.07,165,8810,.18,.61,attack=.12,tail=.22)),
  event(1950,'Foam spins away from the hull',
   P('sea1',.12,3.96,1.92,-31.2,1.24,156,9730,(.33,-.27),.96,attack=.53,tail=.36)),
  event(2036,'The stern rides above the trough',
   P('s1',.003,1.686,.315,-30.7,.96,130,7680,-.29,.88,tail=.27,room=.12)),
  event(2126,'The cloth fills the picture once more',
   P('cloth',19.06,19.85,19.245,-29.3,.81,174,6810,-.1,.43)),
  event(2173,'The painted feather edge separates',
   P('graphite',.242,.581,.365,-29.5,.83,617,11250,(.17,-.14),.35,room=.47),
   P('page2',.030,.36,.11,-29.7,1.21,255,7210,.08,.54,offset=.08)),
  event(2207,'The tern drives its first downstroke',
   P('flap',.006,.49,.16,-27.8,1.23,103,4520,(-.06,.27),.18,room=.31),
   P('cloth',16.62,17.23,16.965,-31.1,1.58,255,10110,(-.09,.22),.47)),
  event(2289,'The bird banks out over the water',
   P('cloth',7.23,7.78,7.52,-32.4,1.06,220,8610,.36,.32,room=.44),
   P('sea2',.09,2.21,.835,-35.1,.79,167,5610,-.09,.94,attack=.31,tail=.72)),
  event(2371,'The near wing presses toward the viewer',
   P('flap',.96,1.687,1.20,-25.1,.93,108,4460,(.29,.07),.18),
   P('cloth',2.90,3.46,3.13,-28.6,1.22,265,7230,.31,.52,offset=.04),
   P('page3',.069,.65,.325,-31.8,1.03,318,9650,(.34,.08),.43,offset=.009,room=.21)),
  event(2440,'A wide wingstroke clears the sky',
   P('flap',2.029,2.63,2.245,-24.6,.57,92,3570,(.28,-.43),.12,room=.41),
   P('cloth',5.012,6.26,5.81,-27.8,.81,156,9960,(.3,-.24),.83,offset=.21,room=.48)),
  event(2510,'The wake draws the painted shapes together',
   P('cloth',8.22,9.13,8.445,-30.3,1.62,228,8310,(-.14,.01),.31,room=.25,flip=True)),
  event(2609,'The ink bead lands over the first i',
   P('drop',6.487,6.98,6.585,-30.7,1.49,195,7800,(-.04,.01),.42,room=.33))
 ]

