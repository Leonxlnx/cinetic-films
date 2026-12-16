"""Twelve recorded attacks and a small set of damped resonances.
All strikers and paper are individual licensed recordings kept in sound/.
"""
from desk import *

@lru_cache(maxsize=12)
def raw(name):
 suffix='.wav' if name.startswith('typewriter') else '.mp3'
 return read(ROOT/'sound'/(name+suffix)).mean(axis=1)
# The outer window leaves the pre-gesture intact. The mark is measured on the
# 48 kHz edit in the region of the recorded contact, after speed and filtering.
PAPER={
 0:('heavy',.292,.5748,.826),
 -1:('heavy',1.939,2.672,2.991),
 -2:('heavy',1.951,2.301,2.478),
 1:('flick',.241,.3494,.612),
 2:('flick',1.803,1.9346,2.043),
 3:('flick',2.948,3.0807,3.22),
 4:('flick',3.720,3.8805,4.090),
 5:('flick',4.831,5.047,5.298),
 6:('flick',7.54,7.6776,7.835),
 7:('flick',8.55,8.7054,8.996),
 8:('flick',9.478,9.5463,9.823),
 9:('flick',10.578,10.7203,10.941),
 10:('flick',11.748,11.8524,12.068),
 11:('flick',13.029,13.1096,13.365),
 13:('flick',15.356,15.501,15.745),
 16:('flick',20.121,20.2906,20.435),
 17:('flick',21.081,21.1632,21.362),
 18:('flick',22.104,22.2078,22.414),
 19:('flick',23.218,23.3539,23.638)
}
KEYS={1:(.034,.0978,.171),2:(.071,.1163,.211),3:(.122,.1654,.227),4:(.057,.1088,.158),
      5:(.17,.2307,.296),6:(.055,.1096,.209),7:(.110,.1789,.262),8:(.220,.3086,.414),
      9:(.027,.107,.194),10:(.205,.291,.418),11:(.195,.272,.379)}
def playback(mono_,speed):
 # Resample with anti-aliasing close to 1x and at substantially lower pitches.
 from fractions import Fraction
 q=Fraction(float(1./speed)).limit_denominator(240)
 y=signal.resample_poly(mono_,q.numerator,q.denominator)
 return y.astype('f')
def source(take,lo,p,hi,speed,low,high,name,attack=True):
 m=raw(take)[secs(lo):secs(hi)].copy()
 s=playback(m,speed)
 x=bp(s,low,high,N=3)
 off=secs((p-lo)/speed)
 k=edge_at(x,off,.009/speed) if attack else move_to_peak(x,off,.004/speed)
 return Sound(cut(x,.009,.038),k,name)
def key(number,speed=.78,top=8500):
 src=number if number<9 else {9:8,10:3,11:2}[number]
 return source('typewriter'+str(src),*KEYS[number],speed,330,top,'typewriter '+str(number))
def page(number=0,speed=1.,top=10700,low=96):
 return source(*PAPER[number],speed,low,top,'paper '+str(number))
def note(note_number):
 return 440.*(2.**((note_number-69.)/12))
def felt(num,weight=1.,length=.24,attack=.00058,seed=1,tone='wood'):
 # Inharmonic modes of a short struck bar, with a damped fingertip landing.
 rng=np.random.default_rng(seed)
 f=note(num)
 t=np.arange(secs(length),dtype='f')/S
 if tone=='wood':
  modes=[(1,1,1), (2.07,.23,.49),(2.92,.34,.52),(4.28,.19,.28),(6.37,.06,.22)]
 elif tone=='skin':
  modes=[(1,1,1),(1.593,.46,.85),(2.15,.22,.46),(2.72,.23,.49),(3.50,.24,.31),(4.77,.091,.2)]
 elif tone=='shell':
  modes=[(1,.70,1),(1.477,.55,.73),(2.64,.58,.64),(3.01,.36,.25),(5.76,.18,.46)]
 else:
  modes=[(1,1,1),(2,.26,.56),(4.01,.35,.72),(9.90,.11,.21)]
 output=np.zeros_like(t)
 for rate,volume,tail in modes:
  phi=rng.uniform(-.48,.48)
  freq=f*rate
  contact=.0015*rng.uniform(.49,1.)
  arc=t+weight*contact*(1-np.exp(-183*t))
  env=np.exp(-t*(6.35/length)/tail)
  output+=volume*np.sin(2*np.pi*freq*arc+phi)*env
 scrape=rng.standard_normal(len(t),dtype='f')
 scrape=bp(scrape,260,5240,N=2)
 output+=weight*.49*scrape*np.exp(-314*t)
 output*=(1-np.exp(-t/attack))
 return Sound(cut(output,.00024,.018),secs(.00071),'felt '+str(num))
def wood(num=60,speed=.8,which=4,variant=0,scale=1.):
 # The same gesture, voiced differently for each choice.
 a=key(which,speed,7570)
 b=felt(num,.85,.215*scale,seed=which,tone='wood')
 c=felt(num-12,.68,.193*scale,seed=which+2,tone='skin')
 pieces=[(a.db(-29.5,-11),0.),(b.db(-30.8),.9),(c.db(-28.5),-.7)]
 if variant==1:
  release=key(7,speed*1.37,5900)
  pieces.append((release.db(-38.3),67.5))
 elif variant==2:
  co=felt(num+7,.72,.112,seed=9,tone='shell')
  pieces.append((co.db(-35.7),39.0))
 return layers(pieces,'printed choice')
def page_note(number,speed,midi,depth=0.,travel=0,low=80,high=9300):
 # The room follows the leaning surface. No phase-opposed layers.
 a=page(number,speed,high,low)
 tt=lin(len(a.samples))
 motion=travel*np.cos(tt*np.pi)
 a=Sound(pan(a.samples,motion),a.hit,a.label)
 b=felt(midi,1.10,.228,seed=17+abs(number),tone='skin')
 return layers([(a.db(-27.6),0),(b.db(-30.4+depth),-1.6)],'inclined '+a.label)

def rub(duration=.60,speed=1.08,seed=43,low=120):
 # Overlap-add grains taken across a turning sheet. Speed is independent
 # of duration. No substitute noise in this layer.
 y=raw('heavy')
 start=secs(.354);end=secs(.536)
 y=playback(y[start:end],speed)
 rng=np.random.default_rng(seed)
 size=secs(.029)
 hop=secs(.007)
 w=np.hanning(size).astype('f')
 output=np.zeros(secs(duration)+size,'f')
 for i in range(0,len(output)-size,hop):
  p=i/(len(output)-size)
  u=p*(len(y)-size)
  n=max(0,min(len(y)-size,round(u)+rng.integers(-secs(.012),secs(.012))))
  g=.71+rng.uniform(-.26,.26)
  output[i:i+size]+=g*w*y[n:n+size]
 return bp(output[size//2:-size//2],low,11500)

def ride(variant=0):
 # The extra n, from pressure on its left stroke to both feet at rest.
 # The beam and its changing resonance are heard only during the quick arc.
 n=at(45);q=lin(n);duration=n/S
 arc=4*q*(1-q)
 v=np.sin(2*np.pi*q)
 r=rub(duration,.832+variant*.05,seed=19+variant,low=240)
 a=q*(1.-q)
 env=(np.sin(np.pi*q).clip(min=0)**.85)*(.9+.12*v)
 if variant==0:
  breath=bp(r,870,4200,N=1)
  breath=breath/max(rms(breath),1.e-4)*env
  return Sound(pan(cut(breath,.03,.04),.28*v),int(np.argmax(env)),'paper through air')
 # Frequency-selective bridge hum out of the texture of the original paper.
 # Two moving complex bandpass modes, with no free-running whistle.
 hertz=note(65.)*(.92+arc*.66)
 if variant==2:hertz*=1.43
 out=np.zeros_like(q)
 for j,(f0,volume,bandwidth) in enumerate([(hertz,.84,36),(hertz*2.35,.49,78),(hertz*4.11,.26,184)]):
  phase=2.*np.pi*np.cumsum(f0,dtype='f8')/S
  carrier=np.exp(1j*phase)
  a=signal.butter(1,bandwidth,fs=S)
  mod=signal.lfilter(a[0],a[1],r*carrier.conj())
  y=(mod*carrier).real
  out+=volume*y/max(.000001,rms(y))
 out+=r*.34/max(1e-5,rms(r))
 if variant==2:
  # More resonant alternate for listening comparisons.
  pluck=np.sin(2*np.pi*np.cumsum(hertz,dtype='f8')/S)
  out+=.61*pluck
 out*=env
 return Sound(pan(cut(out,.013,.028),.23*v),at(22),'curved sheet resonance')
def arc_pickup(variant=0):
 # A one-frame spring pickup is followed by a much quieter tension change.
 a=page(7,1.68,9800,255)
 b=felt(72.97,.78,.26,seed=34,tone='wood')
 k=layers([(a.db(-31.8),0),(b.db(-29),2.3)],'left stem released')
 if variant:
  v=felt(61,.83,.26,seed=26,tone='shell')
  k=layers([(k,0),(v.db(-35.1),-.7)],'lifted shoulder')
 return k
def arc_landing(variant=0):
 a=page(8,1.52,8400,126)
 b=felt(61,1.24,.39,seed=22,tone='wood')
 c=felt(49,.59,.26,seed=47,tone='skin')
 pts=[(a.db(-29.2),0),(b.db(-27.2),1.1),(c.db(-26.8),-.42)]
 if variant:
  pts.append((key(8,1.13,6918).db(-35.4),48.4))
 return layers(pts,'landing')

