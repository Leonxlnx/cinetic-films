"""Foley treatments and a small set of sympathetic keys.

Keep the source strike, changing its surface with band-limited resonators.
Every edited take carries the actual contact sample through rate or direction
changes. Room reflections are a separate send, so the mono center is solid.
"""
from audio import *
from dataclasses import dataclass

def envelope(count,attack=.005,release=.03):
 t=row(count)
 a=.5-.5*np.cos(math.pi*np.minimum(1,t/max(.00001,attack)))
 b=.5-.5*np.cos(math.pi*np.minimum(1,((count-1)/RATE-t)/max(.00001,release)))
 return a*b

def filtered(data,hpf=80.,lpf=15000.,order=2):
 data=signal.sosfilt(signal.butter(order,[hpf,lpf],fs=RATE,btype='bandpass',output='sos'),data,axis=0)
 return data.astype('float32')

def strike(a,width=.001,mode='first',delta=-13):
 n=clock(width)
 b=mono(a)
 power=(b[:len(b)//n*n].reshape(-1,n)**2).mean(axis=-1)
 arg=int(power.argmax())
 if mode=='first':arg=int(np.where(power>=power[arg]*dB(delta*2))[0][0])
 return min(len(a)-1,n*arg+(n//2 if mode!='first' else 0))

def peak_short(data,width=.024):
 # Gate by the loudest short window, not by the full length of the tail.
 n=min(len(data),clock(width));q=np.sum(stereo(data).astype('float64')**2,axis=-1)*.5
 t=np.r_[0,np.cumsum(q)]
 return math.sqrt(float(np.max(t[n:]-t[:-n]))/n)

@dataclass(frozen=True)
class Take:
 data:np.ndarray
 k:int
 def __post_init__(self):
  assert 0<=self.k<len(self.data)
 @property
 def lead(self):return self.k/RATE
 @property
 def after(self):return duration(self.data)-self.lead
 def retime(self,position):
  return Take(self.data,min(len(self.data)-1,max(0,clock(position))))
 def center(self):
  return Take(mono(self.data),self.k)
 def pan(self,bearing=0,span=0):
  q=np.linspace(-.5,.5,len(self.data)) if span else 0
  b=np.clip(bearing+q*span,-1,1)
  gain=np.stack((np.sqrt(1-b),np.sqrt(1+b)),axis=-1)
  return Take((stereo(self.data)*gain).astype('float32'),self.k)
 def level(self,dbfs,lim=-2.2):
  gain=min(dB(dbfs)/max(1e-8,peak_short(self.data)),dB(lim)/max(1.e-8,peak(self.data)))
  return Take((self.data*gain).astype('float32'),self.k)
 def fade(self,attack=.002,release=.03):
  e=envelope(len(self.data),attack,release)
  if self.data.ndim==2:e=e[:,None]
  return Take((self.data*e).astype('float32'),self.k)
 def reverse(self):
  return Take(np.ascontiguousarray(self.data[::-1]),len(self.data)-1-self.k)
 def at(self,buffer,k):
  start=k-self.k;end=start+len(self.data)
  a=max(0,start);b=min(len(buffer),end)
  if b>a:buffer[a:b]+=stereo(self.data[a-start:b-start])
  return buffer

def layer(*rows):
 # Each row is an offset in ms from the anchor and a take.
 left=max(0,max(q.k-clock(ms/1000) for ms,q in rows))
 right=max(0,max(len(q.data)-q.k+clock(ms/1000) for ms,q in rows))
 out=np.zeros((left+right,2),np.float32)
 for ms,q in rows:q.at(out,left+clock(ms/1000))
 return Take(out,left)

@lru_cache(maxsize=96)
def cut(name,a,b,speed=1.,low=125,high=12700,edge=.003,out=.031,mode='first',threshold=-12):
 q=from_time(name,a,b,speed)
 q=filtered(q,low,high)
 q*=envelope(len(q),edge,out)
 k=strike(q,mode=mode,delta=threshold)
 return Take(q,k)

def skin(which=0,speed=1.,reverse=False):
 a,b=[(.971,1.361),(4.762,5.288),(6.912,7.067),(7.22,7.314),(7.353,7.708),(8.031,8.379),(1.72,2.273),(6.215,6.730)][which]
 q=cut('paper',a,b,speed,167,11980,.012,.034,'peak')
 return q.reverse() if reverse else q

def brush(which=0,speed=1.,reverse=False):
 a,b=[(3.683,4.114),(6.366,7.061),(38.867,39.273),(50.292,51.326),(63.434,64.022),(94.091,94.683),(3.289,4.554),(100.212,101.165)][which]
 q=cut('paint',a,b,speed,245,9800,.073,.102,'peak')
 return q.reverse() if reverse else q

def dye(which=0,speed=1.,reverse=False):
 a,b=[(1.505,1.85),(4.28,4.68),(5.644,6.083),(7.722,8.015),(9.46,9.803),(14.479,14.772),(17.287,17.582)][which]
 q=cut('water',a,b,speed,152,8500,.007,.048,'first',-10)
 return q.reverse() if reverse else q

def tooth(speed=.62):
 return cut('switch',0,.125,speed,298,9700,.0005,.027,'first',-15)

def struck(take,frequency,sustain=.37,strength=.62,shell=0,pitchdown=0):
 # Excite an idiophone with the actual recording. A gently spreading
 # harmonic set makes the colored glass family. The paper family is drier.
 formants=(
  [(1,1,1),(2.003,.39,.59),(3.97,.24,.51),(6.89,.112,.29)],
  [(1,1,1),(2.68,.46,.54),(5.81,.20,.27),(8.54,.19,.16)],
  [(1.,1,.74),(1.001,.13,1.2),(1.998,.31,.81),(4.184,.33,.51),(5.6,.09,.43)]
 )[shell]
 grain=mono(take.data).astype('float64')
 # Use the first short packet *from contact* so room tails never lead the hit.
 lo=max(0,take.k-int(.0006*RATE));hi=min(len(grain),lo+clock(.026))
 grain=grain[lo:hi]*envelope(hi-lo,.0002,.017)
 n=clock(sustain)
 out=np.zeros(n)
 t=row(n)
 for i,(multiple,amount,r) in enumerate(formants):
  if frequency*multiple>15200:continue
  # Phase and coloration are determined by the recorded grain.
  q=2*math.pi*(frequency*multiple)
  impulse=np.sin(t*q+pitchdown*multiple*(1.-np.exp(-t*142.)))*np.exp(-t*6.28/(sustain*r))
  wave=signal.fftconvolve(grain,impulse,mode='full')[:n]
  out+=wave/max(.0000001,peak(wave))*amount
 z=Take(out.astype('float32'),take.k-lo).fade(.001,.043)
 if strength==1:return z
 a=z.level(-12)
 b=take.level(-12)
 mix=layer((0,Take(a.data*strength,a.k)),(0,Take(b.data*(1-strength),b.k)))
 return mix

def bulb(i=3,freq=784,release=.56,weight=.43):
 pitch=(705,440,712,783,664,414,460)[i]
 return struck(dye(i,freq/pitch),freq,release,weight,2,.17)

def fasten(freq=660):
 click=struck(tooth(.61),freq,.284,.45,1,.54).level(-11)
 shell=skin(3,.72).level(-16)
 bob=struck(skin(2,.74),freq/3,.141,.71,0,.62).level(-14)
 return layer((0,click),(3,shell),(1,bob))

def split(curve,which=0,speed=1.):
 # Follow the working color front. The recorded bristles excite a stereo
 # cavity whose two surfaces are separated by the instantaneous ink ratio.
 curve=np.asarray(curve)
 dry=mono(brush(which,speed).data)
 length=len(dry);t=row(length)
 val=np.interp(np.linspace(0,1,length),np.linspace(0,1,len(curve)),curve)
 out=[]
 for side in (-1,1):
  angle=np.cumsum(2*np.pi*(196.*(val**.72)+side*1.6)/RATE)
  a=dry*np.cos(angle)
  p=filtered(a,271,7900)
  out.append(.44*dry+.71*p+.29*dry*np.cos(2.13*angle))
 out=np.stack(out,axis=-1)
 out*=envelope(len(out),.085,.137)[:,None]
 return Take(out,strike(out,.012,mode='peak'))

def room(x):
 # Symmetric direct signal, asymmetric early reflections, short dark tile room.
 # This send contains no impulse from outside the four original recordings.
 dry=filtered(x,318,7900)
 y=np.zeros_like(dry)
 for n,g,l,r in [(.0142,-14,.85,.39),(.0217,-16,.18,.91),(.0293,-17,.58,.41),(.0416,-19,.44,.91),(.0572,-21,.79,.51),(.0658,-22,.31,.69),(.103,-26,.65,.26),(.123,-29,.32,.49)]:
  k=clock(n);y[k:]+=dry[:-k,::-1]*(np.array([l,r])*dB(g))
 return y
