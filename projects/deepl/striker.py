"""Tuned contact sounds for the typographic hand-offs.

For the pair of grammatical changes, excite short, damped modes with the
spectrum of an actual recorded attack. Their pitches follow the score.
"""
from arrange import *

def tine(num,contact,material=.3,pos=.248,ring=.36,loosen=.08,detune=0.):
 # Frequency-dependent losses and slight stiffness separate the modes.
 # Contact time is the first ascent of the measured source hit.
 x=mono(contact.samples)
 hit=contact.hit
 lo=max(0,hit-secs(.0015));hi=min(len(x),hit+secs(.0082))
 tick=x[lo:hi].copy()*np.sqrt(np.hanning(hi-lo)).astype('f')
 tick/=max(1e-8,rms(tick))
 t=np.arange(secs(ring),dtype='f')/S
 f=note(num+detune)
 v=t+(.00084*loosen)*(1.-np.exp(-258.*t))
 current=np.zeros_like(t)
 fine=material*.00032+.000031
 for harmonic in range(1,18):
  fr=f*harmonic*math.sqrt(1.+fine*harmonic*harmonic)
  if fr>10600:break
  # The picked position sets nodes of the standing wave. The impulse
  # spectrum weights the partials, following the recorded paper or key.
  theta=2*np.pi*fr*(np.arange(len(tick))-hit+lo)/S
  mode=np.sum(tick*np.exp(1j*theta))/np.sqrt(len(tick))
  energy=min(1.,.51+abs(mode)*.19)
  phase=float(np.angle(mode))*.52
  volume=math.sin(pos*harmonic*np.pi)*energy/harmonic**(.79+.56*material)
  length=(1.+.034*harmonic**1.79+.22*(harmonic%2==0))*6.04/ring
  g=1.-np.exp(-t*(2091+300*harmonic))
  current+=volume*g*np.exp(-t*length)*np.sin(2*np.pi*fr*v+phase)
 # Audible initial contact, drawn from the actual local strike.
 tick=bp(tick,510,6910,N=2)
 tick/=max(1e-6,peak(tick))
 current[:len(tick)]+=tick*.182*max(1e-2,peak(current))
 return Sound(cut(current,.00038,.023),max(0,hit-lo),'tine '+str(num))

def load_press(variant):
 if variant==0:
  source=key(9,.77,8310)
  resonator=tine(53,source,material=.44,pos=.26,ring=.374)
  body=felt(41,.48,.284,tone='skin')
  brush=page(17,.99,6110)
  hand=layers([(source.db(-30.8),0),(resonator.db(-27.3),1.6),
          (body.db(-31.8),.6),(brush.db(-35.6),7.4)],'first impression')
  return event(5,hand,-24.4,-.062,.18)
 if variant==1:
  source=page(13,1.16,8610)
  resonator=tine(56,source,material=.44,ring=.53)
  body=felt(44,.55,.31,tone='skin')
  hand=layers([(source.db(-27.4),0),(resonator.db(-26.1),1.1),(body.db(-31.8),-.4)],'first impression')
  return event(5,hand,-23.9,-.03,.22)
 source=key(6,.63,7200)
 body=felt(48,.52,.509,tone='wood')
 hand=layers([(source.db(-27.6),0),(body.db(-30.),1.81)],'first impression')
 return event(9,hand,-24.1,.04,.16)

def ride_high():
 # Short bright sympathetic vibration, peaking at release rather than the apex.
 v=ride(0);n=len(v.samples)
 q=lin(n);wave=4*q*(1.-q)
 x=mono(v.samples)
 x/=rms(x)
 t=np.arange(n)/S
 hertz=note(68)*(1+.343*wave)
 glow=np.sin(np.cumsum(hertz)*2*np.pi/S)
 glow+=.43*np.sin(np.cumsum(hertz*2.013)*2*np.pi/S)
 glow*=np.sqrt(np.maximum(0.,wave))*np.exp(-q*2.8)
 y=.78*x+glow*.84
 y*=np.exp(-q*.8)
 return Sound(pan(cut(y,.012,.021),.25*np.cos(np.pi*q)),at(20),'flutter')
def new_lift(which):
 src=page(7,1.39,9980,214)
 base=tine(68 if which!=2 else 73,src,material=.48,pos=.273,ring=.32,loosen=.21)
 tine2=tine(73,src,material=.61,pos=.218,ring=.218,loosen=.3)
 release=key(6,.84,5820)
 if which==0:return arc_pickup(0)
 return layers([(src.db(-29.5),-.40),(base.db(-27.6),0),(tine2.db(-33.7),25.1),
                (release.db(-37.1),3)],'arched n release')
def new_land(which):
 src=page(8,1.45,8100)
 contact=key(8,1.1,6800)
 base=tine(61,src,material=.51,pos=.31,ring=.45)
 low=felt(49,.43,.365,tone='skin')
 light=tine(73,contact,material=.64,pos=.181,ring=.188)
 if which==0:return arc_landing(0)
 return layers([(src.db(-29.7),.4),(base.db(-27),0),(low.db(-27.4),.84),
    (contact.db(-32.8),38.5),(light.db(-35.1 if which==1 else -31.4),42.4)],'twin landing')
def gift_arc(which=1):
 t0=1747;t1=1788
 air=ride_high() if which==2 else ride(0)
 y=air.db(-30.65 if which==1 else -29.8)
 return [event(t0,new_lift(which),-24.65,.094,.121),
   ((at(1744)+y.hit)/SPF,y),
   event(t1,new_land(which),-23.74,-.08,.157)]

def answer_knob(which=1):
 variants=[]
 for i,(frame,num,speed,index,pos) in enumerate([(704,55,.696,4,.171),
                          (1045,61,.817,5,-.06),(1680,66,.89,6,-.123)]):
  a=wood(num,speed,index,0 if i==0 else 1)
  b=tine(num+12,a,material=.46,ring=.194)
  c=layers([(a.db(-26.1),.0),(b.db(-32.7 if which==1 else -29.5),1.65)],'choice '+str(i))
  variants.append(event(frame,c,-24.48,pos,.103))
 return variants

def corners(which=0):
 # One rising, one falling. Two little packets of air follow the exchange.
 out=[]
 for j,(f,base,dest) in enumerate([(1286,56,64),(1387,66,61)]):
  a=page(9 if j else 5,1.58,7010)
  b=tine(base,a,ring=.237,material=.66,pos=.242)
  c=tine(dest,a,ring=.304,material=.41,pos=.214)
  take=layers([(a.db(-30),0),(b.db(-27),0),(c.db(-28),126 if not j else 92)],'exchange')
  if which==1:take=layers([(take,0),(page(6,.83,6600).flip().db(-30.8),-38)],'exchange')
  out.append(event(f,take,-24.5,.117 if j==0 else -.121,.19))
 return out

def studies():
 guard.budget(ROOT,10)
 m=bed(variant=5)
 join_reel('air-final',[project([],1419,1645,m),project([],1419,1645,bed(variant=2))])
 join_reel('starts',[project([load_press(i)],0,116,m) for i in (0,1,2)])
 join_reel('n-final',[project(gift_arc(i),1702,1810,k) for k in (None,m) for i in (0,1,2)])
 join_reel('n-quieter',[project(gift_arc(i),1696,1855,m,push=-1.85) for i in (0,1,2)])
 join_reel('knobs',[project(answer_knob(i),f-25,f+29,m) for i in (1,2) for f in (704,1045,1680)])
 join_reel('voice',[project(corners(i),1247,1438,k) for k in (None,m) for i in (0,1)])
if __name__=='__main__':studies()

