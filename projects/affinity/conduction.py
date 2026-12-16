"""Material gestures from a clean common sample clock. Mono first.
All placement is integer sample placement. A source contact survives filtering,
speed changes, panning, fragment delay, and stereo balance as an explicit offset.
"""
import bench as b
from functools import lru_cache
from dataclasses import dataclass
import numpy as np
from scipy import signal, ndimage
import soundfile as sf
from turntable import level, tape

R=b.RATE
F=b.FPS
SPF=b.SPF
def samples(seconds):return round(R*seconds)
def db(value):return float(20*np.log10(max(1.e-10,float(value))))
def peak(x):return float(np.max(np.abs(x)))
def highpass(x,lo,n=2):
 if lo<=0:return x
 return signal.sosfilt(signal.butter(n,lo,'high',output='sos',fs=R),x,axis=0).astype(np.float32)
def lowpass(x,hi,n=2):
 if hi>=R*.5:return x
 return signal.sosfilt(signal.butter(n,hi,'low',output='sos',fs=R),x,axis=0).astype(np.float32)
def eq(x,lo,hi):return lowpass(highpass(x,lo),hi)
def shaped(x,a,d):
 y=x.copy()
 a=min(samples(a),len(y)); d=min(samples(d),len(y))
 if a:y[:a]*=np.sin(np.linspace(0,np.pi/2,a,dtype=np.float32))[:,None]**2
 if d:y[-d:]*=np.cos(np.linspace(0,np.pi/2,d,dtype=np.float32))[:,None]**2
 return y
def mono(x):return np.mean(x,axis=1)
def stereo(x):return np.tile(x[:,None],(1,2))
def smooth(x):return (x*x)*(3-2*x)
def place(x,pan,width=.56):
 # Equal energy pan on the middle only. Bound the sides so they fold down.
 l=(x[:,0]+x[:,1])*.5
 h=(x[:,0]-x[:,1])*(.5*width)
 if np.isscalar(pan):u=float(pan)
 else:
  a,z=pan
  u=a+(z-a)*smooth(np.linspace(0,1,len(l),dtype=np.float32))
 return np.column_stack((l*np.sqrt(1-u)+h,l*np.sqrt(1+u)-h))
def space(x,level_db=-21):
 # A very short physical studio return. Different first paths, common level.
 y=x.copy()
 m=mono(eq(x,260,4300))
 for delay,side,w in ((.0097,1,.76),(.0147,0,.91),(.0212,1,-.38),(.0233,0,-.29),
                      (.0355,1,.19),(.0414,0,.21)):
  i=samples(delay)
  if i<len(x):y[i:,side]+=w*level(level_db)*m[:-i]
 return y
def scaled(y,db_peak):
 amp=peak(y)
 assert np.isfinite(amp) and amp>2e-7
 return y*(level(db_peak)/amp)
def contact(x,expected,tolerance=.010):
 # First substantial rise before a local energy crest. Short window to avoid
 # tracking the lower cycle of an earlier page turn or water drop.
 s=max(0,expected-samples(tolerance))
 e=min(len(x),expected+samples(tolerance))
 y=np.square(mono(x[s:e]))
 env=ndimage.uniform_filter1d(y,size=35,mode='nearest')
 p=int(np.argmax(env))
 found=np.flatnonzero(env[:p]<.036*env[p])
 return s+(int(found[-1])+1 if len(found)>0 else p)
@dataclass(frozen=True)
class Gesture:
 buf:np.ndarray
 hit:int=0
 name:str='original'
 origins:tuple=()
 def shape(self,db_peak,pan=0.,space_db=-21,width=.56):
  y=place(self.buf,pan,width)
  if space_db:y=space(y,space_db)
  return Gesture(scaled(y,db_peak),self.hit,self.name,self.origins)
 def pitch(self,factor):
  y=tape(self.buf,1/factor)
  return Gesture(y,round(self.hit/factor),self.name,self.origins)
 def mix(self,y,offset):
  s=round(offset*R)-self.hit
  a,z=max(0,s),min(len(y),s+len(self.buf))
  if z>a:y[a:z]+=self.buf[a-s:z-s]

def group(*parts,name='group'):
 # Pairs of seconds from the group's marked hit and a nested source.
 t0=min(0,min(samples(t)-g.hit for t,g in parts))
 t1=max(samples(t)-g.hit+len(g.buf)for t,g in parts)
 x=np.zeros((t1-t0,2),np.float32)
 for t,g in parts:g.mix(x,t-t0/R)
 return Gesture(x,-t0,name,tuple(sorted({q for t,p in parts for q in p.origins})))

@lru_cache(4)
def source(id):
 return b.decode('sounds/'+id+'.wav')

def field(id,at,begin,end,rate=1,band=(130,10800),edges=(.006,.04),reverse=False,seek=.010):
 # Frame contact in source seconds relative to the original recording.
 x=source(id)
 a=max(0,samples(begin))
 z=min(len(x),samples(end))
 mark=samples(at)-a
 assert 0<mark<(z-a),(id,a,z,mark)
 y=x[a:z]
 if reverse:
  y=y[::-1].copy()
  mark=len(y)-1-mark
 y=eq(tape(y,1/rate),*band)
 y=shaped(y,*edges)
 mark=round(mark/rate)
 if seek:mark=contact(y,mark,seek)
 return Gesture(y,mark,id+f' {at:.4f} s'+(' rev' if reverse else ''),(id,))

def tine(f,seed,duration=.34,material='willow',brake=1.,tail=.07,detuning=.021):
 # A short bank of independently damped partials. First-cycle compression
 # models the rebound of the sheet and the low register of a desk.
 bank={
 'willow':[(1,.69,.048),(2.078,.47,.026),(3.86,.34,.012),(6.02,.16,.008),(9.344,.20,.004)],
 'felt':[(1,.82,.16),(2.003,.39,.135),(3.024,.075,.062),(5.176,.04,.031),(8.192,.02,.020)],
 'tape':[(1,.84,.107),(1.997,.39,.064),(2.99,.23,.041),(4.20,.04,.032),(7.28,.04,.015)],
 'glass':[(1,.82,.13),(1.011,.166,.11),(2.81,.59,.071),(3.98,.24,.051),(5.34,.116,.032)]}
 rng=np.random.default_rng(seed)
 t=np.arange(samples(duration))/R
 y=np.zeros(len(t))
 for i,(q,a,d)in enumerate(bank[material]):
  p=t-.001*detuning*np.exp(-t/.001)
  phase=2*np.pi*q*f*p+rng.uniform(-.48,.48)
  y+=a*np.exp(-t*brake/d)*np.sin(phase)
 x=shaped(stereo(y.astype(np.float32)),.00068,tail)
 return Gesture(x,0,material)
def flex(f1,f2,seed,duration=.4,amount=.1):
 # An oscillating pen stroke. Only the resonance follows the path, leaving
 # a scratch that the moving paper can stop precisely.
 rng=np.random.default_rng(seed)
 t=np.arange(samples(duration))/R
 u=t/duration
 f=f1+smooth(u)*(f2-f1)
 f*=1+amount*np.sin(2*np.pi*(2.03*t+.32*t*t))
 y=np.sin(np.cumsum(f*2*np.pi/R))+.13*np.cos(np.cumsum(f*3.012*2*np.pi/R))
 noise=rng.standard_normal(len(y))
 bed=lowpass(noise,3700)
 env=1+2*lowpass(rng.standard_normal(len(y)),89)
 shape=np.sin(np.pi*u)**2
 x=(y+.079*bed)*shape*env
 x=eq(x,67,2800)
 return Gesture(shaped(stereo(x),.008,.032),int(np.argmax(shape)),'tension')
def strokes():
 # Small grains of the same drop, divided into a staged fan of different
 # pitches and irregular lengths. The pattern widens, then becomes a word.
 rng=np.random.default_rng(535)
 events=[]
 for j in range(19):
  u=(j/18.)**.86
  p=4.505 if j%2==0 else 8.925
  hit=field('1385',p,p-.01,p+.031+rng.uniform(0.,.034),
            rate=round(1.37-.82*u+rng.uniform(-.075,.075),3),
            band=(451,10983),edges=(.0009,.025))
  a=-24+5*np.sin(np.pi*u)-3*u
  pan=(-.13+.61*(float(j%2)-.5)*u)
  events.append((.285*u+rng.uniform(-.004,.003),hit.shape(a,pan,None)))
 return group(*events,name='cell bank')
def resonant(items):
 # A harmonic tail derived from the last real sonorities in the score.
 events=[]
 rng=np.random.default_rng(961)
 t=np.arange(samples(1.78),dtype=np.float32)/R
 for i,(freq,dbv,life,pan)in enumerate(items):
  phase=2*np.pi*freq*(t+.000015*np.sin(29*t+i*.51))
  y=.85*np.sin(phase)+.15*np.sin(phase*2.002+.179)
  y*=np.exp(-t/life)*(1+.047*np.sin(2*np.pi*3.14*t+i))
  x=shaped(stereo(y.astype(np.float32)),.009,.357)
  events.append((rng.uniform(0,.009) if i else 0.,Gesture(x).shape(dbv,pan)))
 return group(*events,name='final support')

def impulse(id,at,rate=1,duration=.077,band=(242,11990),rev=False,edge=.022):
 return field(id,at,at-.025,at+duration,rate,band,(.008,edge),rev)

def leadin(y,t,fadein):
 v=(np.arange(len(y))/R-t)/max(fadein,1/R)
 return y*smooth(np.clip(v,0,1))[:,None]
