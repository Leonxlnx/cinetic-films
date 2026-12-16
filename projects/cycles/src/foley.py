"""Original short sound designs made from the CC0 BWF recordings. All contact times refer to picture."""
from music import *
from dataclasses import dataclass,replace
from functools import lru_cache

S=48000
SPF=800
# The editing marks are approximate raw capture transients, not the final placement. Sound is cut, filtered
# and tuned first. The exact attack is measured again in the resulting 48 kHz stereo waveform.
TAKES={
 'first':('2240',70.,11.,107.),
 'second':('2240',344.75,11.,109.),
 'third':('2240',612.5,13.,99.),
 'small':('2240',2070.25,8.,92.),
 'scatter':('2240',3976.,25.,886.),
 'key':('2842',157.5,13.,196.),
 'key_tip':('2842',157.5,11.,100.),
 'press':('0025',273.,13.,128.),
 'lift':('0025',462.,14.,126.),
 'set':('0025',2119.,11.,119.),
 'apply':('0025',2259.,12.,132.),
 'paper':('0362',134.75,24.,324.),
 'bend':('0362',598.5,12.,325.),
 'air':('0362',1029.,18.,344.),
 'return':('0164',126.,28.,355.),
 'shut':('0164',204.75,23.,204.),
 'felt':('2650',1578.5,19.,93.),
 'touch':('2650',1944.25,15.,121.),
 'feather':('2650',2910.,13.,80.),
 'tip':('2650',6205.5,13.,91.),
 'tick':('2650',6630.75,14.,105.),
}
def ramp(a,b,t):
 u=np.clip((t-a)/(b-a),0.,1.)
 return u*u*(3.-2.*u)
def scalar(y):
 return max(.000001,float(np.max(np.abs(y))))
def normalize(y,magnitude=1.):return y*(magnitude/scalar(y))
def onset(wave,threshold=22.):
 # First short-window energy more than 22 dB below the strongest energy in the first 60 ms.
 y=np.asarray(wave[:round(S*.060)],'f8')
 e=np.mean(y*y,axis=1)
 w=24 # half a millisecond
 power=np.convolve(e,np.ones(w)/w,'valid')
 hot=power.max()*10.**(-threshold/10.)
 k=np.flatnonzero(power>=hot)
 return int(k[0]+w//3) if len(k) else 0
@lru_cache(maxsize=7)
def capture(code):
 return decode(private/f'fx{code}.wav',S,True)
def passband(a,lo,hi):
 if max(lo,hi)<=0:return a
 return signal.sosfilt(signal.butter(2,[lo,hi],'bandpass',fs=S,output='sos'),a,axis=0).astype('f4')
def bell(tone,trigger,micro,decay=58.,room=.0):
 """A few tuned modes driven by a real contact. The two sides share their fundamental."""
 outlen=round(S*.001*decay*5.25)
 seconds=np.arange(outlen,dtype='f8')/S
 harmonics=[(1.,.92,1.),(2.011,.32,.49),(3.86,.19,.28),(5.515,.071,.168)]
 body=[]
 for k in (-1.,1.):
  body0=0.
  for j,(r,a,l) in enumerate(harmonics):
   drift=1.+k*(j**1.5)*.0004
   theta=2*np.pi*tone*r*drift*seconds+.026*j
   body0+=a*np.exp(-seconds*(1000./(decay*l)))*np.sin(theta)
  body.append(body0)
 modes=np.stack(body,axis=1)
 excite=np.mean(trigger,axis=1)
 q=onset(trigger)
 burst=excite[q:q+round(.0048*S)]
 if len(burst)<4:return np.zeros_like(modes)
 burst*=np.linspace(1.,.0,len(burst))
 drive=signal.fftconvolve(modes,burst[:,None],axes=0)[:outlen]
 if room:
  off=round(room*S*.001)
  drive[off:]+=.13*drive[:-off,::-1].copy()
 return normalize(drive)*micro
def inverse(y):
 return y[::-1].copy()
def contact_tint(track,pan,width=.8):
 mid=track.mean(axis=1,keepdims=True)
 track=track*width+mid*(1.-width)
 # Equal-power pan with center compensated. The scene stays narrow on a phone.
 phi=np.pi*.25*(1.+pan)
 return track*np.array([math.cos(phi),math.sin(phi)])*math.sqrt(2.)

@dataclass(frozen=True)
class Event:
 frame:int
 action:str
 take:str
 rate:float
 peak:float
 pan:float=0.
 hz:float=0.
 mode:float=.36
 decay:float=49.
 lo:float=96.
 hi:float=10900.
 dip:float=.75
 width:float=.8
 room:float=0.
 def encode(self):
  code,time0,pre,post=TAKES[self.take]
  start=round((time0-pre)*.001*S);end=round((time0+post)*.001*S)
  cut=capture(code)[start:end]
  n0=100;d0=round(self.rate*n0);g=math.gcd(n0,d0)
  y=resample(cut,n0//g,d0//g)
  y=passband(y,self.lo,self.hi)
  n=min(144,len(y)//6)
  y[:n]*=np.linspace(.0,1.,n)[:,None]
  tail=min(len(y)//3,1330)
  y[-tail:]*=np.cos(np.linspace(.0,.5*np.pi,tail))[:,None]**2
  y=normalize(y)
  if self.hz>0.:
   body=bell(self.hz,y.copy(),self.mode,self.decay,self.room)
   k=onset(y)
   if len(body)+k>len(y):y=np.pad(y,((0,len(body)+k-len(y)),(0,0)))
   y[k:k+len(body)]+=body.astype('f4')
  y=contact_tint(y,self.pan,self.width).astype('f4')
  y=normalize(y,db(self.peak))
  pos=onset(y)
  return y,pos
 def row(self):return dict(frame=self.frame,action=self.action)

# The opening voices ascend through a tuned D-minor triad. Their notes return over C on the reopened word.
BASE=[
 Event(25,'The Pilot mark brings in the first report','first',.77,-17.6,-.19,597.,.51,48.,153.,9330.,.61),
 Event(36,'Circa adds a second report','second',.88,-18.3,.01,709.,.47,44.,141.,10010.,.57),
 Event(47,'Daymark joins the reports','third',1.04,-18.5,.18,894.,.42,49.,119.,9460.,.59),
 Event(97,'The three instances of blank meet on same','felt',.77,-14.8,.0,148.5,.58,72.,65.,6100.,.92),
 Event(185,'The leading face sweeps toward the word same','return',.94,-16.3,-.08,0.,lo=160.,hi=8200.,dip=.87),
 Event(284,'The line under once unfolds into Triage','air',1.24,-20.4,.08,0.,lo=361.,hi=5140.,dip=.35),
 Event(459,'The duplicate inspection rises to its pinned position','feather',1.13,-17.2,.08,592.,.32,38.,156.,8670.,.43),
 Event(569,'Mark as duplicate is pressed for ENG-433','press',1.11,-13.6,.02,0.,lo=117.,hi=8480.,dip=1.02),
 Event(650,'Apply is pressed for ENG-441','apply',1.2,-13.8,.17,0.,lo=137.,hi=7350.,dip=.9),
 Event(688,'The first indigo face turns past 45 degrees','paper',.84,-17.8,-.04,0.,lo=236.,hi=7470.,dip=.79),
 Event(865,'The title edge lifts off the three customer requests','shut',1.04,-17.2,.06,0.,lo=175.,hi=8100.,dip=.5),
 Event(1128,'The status control is pressed on ENG-421','set',.96,-13.9,-.21,0.,lo=111.,hi=9270.,dip=.93),
 Event(1236,'The arrow of the open pull request seats between the graph points','small',.81,-16.1,.07,533.,.57,70.,124.,9140.,.69),
 Event(1362,'The team prefix is typed in the pull request','key_tip',1.19,-17.4,.08,0.,lo=231.,hi=6610.,dip=.38),
 Event(1547,'The merge rule control is pressed','lift',1.07,-13.,.11,0.,lo=141.,hi=9830.,dip=.82),
 Event(1688,'The open and merged colors move through the outer letters','scatter',2.03,-19.5,.0,0.,lo=240.,hi=6100.,dip=.47),
 Event(1768,'The linked pull request changes from Opened to Merged','touch',.8,-13.7,.12,224.,.31,55.,83.,7430.,.91),
 Event(1964,'The enabled reopening track extends across the page','bend',1.2,-19.8,.07,0.,lo=270.,hi=6180.,dip=.63),
 Event(2054,'Pilot appears inside the o of reopen','third',.74,-15.6,-.16,532.,.53,67.,149.,9530.,.84),
 Event(2062,'Circa appears inside the p of reopen','second',.89,-15.8,.0,666.,.52,57.,138.,9750.,.85),
 Event(2070,'Daymark appears inside the second e of reopen','first',1.04,-15.5,.17,798.,.54,57.,152.,10130.,.74),
 Event(2094,'The aperture cuts through the three occupied counters','return',.68,-14.7,-.02,0.,lo=102.,hi=7660.,dip=1.05),
 Event(2245,'One opens out into everyone','tip',1.07,-15.9,.05,401.,.35,50.,131.,9420.,.63),
 Event(2358,'The first sheet picks up its customer ink','paper',1.29,-18.5,-.05,0.,lo=223.,hi=8260.,dip=.72),
 Event(2392,'The support reply begins','key_tip',1.16,-16.7,-.07,0.,lo=153.,hi=6800.,dip=.49),
 Event(2412,'The first two letters of fixed are typed','tick',1.26,-17.,.03,0.,lo=176.,hi=8100.,dip=.34),
 Event(2426,'The human reply is finished','key',.97,-14.9,.07,0.,lo=146.,hi=9960.,dip=.73)]
def events(edition='open'):
 if edition=='open':return BASE
 if edition=='spare':return [x for x in BASE if x.frame not in [284,459,865,1362,1964,2245,2412]]
 if edition=='concert':
  # Reserve space for the source cymbals and four dry beats at the bridge.
  # Give the first and returning trio longer, pitched bodies with lighter mechanical counterpoints.
  grade={
   25:dict(peak=-16.4,mode=.81,decay=68.,dip=1.63),
   36:dict(peak=-16.9,mode=.77,decay=60.,dip=1.39),
   47:dict(peak=-17.1,mode=.73,decay=63.,dip=1.42),
   97:dict(peak=-13.6,mode=.67,decay=84.,dip=1.54),
   185:dict(peak=-16.8,rate=.91,dip=1.23),
   569:dict(peak=-15.4,dip=1.23),
   650:dict(peak=-15.7,dip=1.14),
   688:dict(peak=-17.7,dip=1.18),
   1128:dict(peak=-14.4,dip=1.39),
   1236:dict(peak=-15.2,mode=.77,room=12.,dip=1.48),
   1362:dict(peak=-18.7,dip=.71),
   1547:dict(peak=-15.6,dip=1.26),
   1688:dict(peak=-18.7,dip=1.05),
   1768:dict(peak=-12.9,dip=1.68),
   2054:dict(peak=-15.3,mode=.84,decay=66.,dip=1.8),
   2062:dict(peak=-15.5,mode=.81,decay=62.,dip=1.66),
   2070:dict(peak=-15.7,mode=.78,decay=72.,dip=1.72),
   2094:dict(peak=-14.6,dip=1.49),
   2245:dict(peak=-15.3,mode=.55,dip=1.15),
   2358:dict(peak=-18.2,dip=.96),
   2392:dict(peak=-16.3,dip=.67),
   2412:dict(peak=-16.7,dip=.81),
   2426:dict(peak=-15.4,dip=.89)}
  return [replace(x,**grade[x.frame]) for x in BASE if x.frame in grade]
 raise ValueError(edition)

def place(events,gain=0.):
 n=45*S
 y=np.zeros((n,2),'f4')
 dips=np.ones((n,1),'f4')
 audit=[]
 for item in events:
  wave,k=item.encode()
  wave*=db(gain)
  ix=item.frame*SPF
  a=ix-k;b=a+len(wave)
  if a<0 or b>n:raise ValueError((item,a,b))
  y[a:b]+=wave
  pre=round(.022*S);post=round(.117*S)
  low=ix-pre;high=ix+post
  t=np.arange(-pre,post)
  env=ramp(-pre,-.003*S,t)*(1.-ramp(.012*S,post,t))
  dips[low:high,0]*=np.power(10.,-env*item.dip*.05)
  audit.append({**item.row(),'capture':TAKES[item.take][0],'take':item.take,
   'speed':item.rate,'measured_onset_samples':k,'take_start_sample':a,
   'attack_peak_ms':round(float((np.argmax(np.max(abs(wave),axis=1))-k)*1000/S),3),
   'duration_ms':round(float(len(wave)*1000/S),3),'peak_dbfs':round(float(20*np.log10(scalar(wave))),2)})
 return y,dips,audit
if __name__=='__main__':
 guard.budget(proj,10)
 z,d,c=place(BASE)
 print('dry',level(z),scalar(z))
 for i,r in enumerate(c):
  print(r['frame'],r['take'],'onset',r['measured_onset_samples'],'peak',r['attack_peak_ms'])
 savecheck('dry',z,S)
 (proof/'draft-cues.json').write_text(json.dumps(c,indent=2),encoding='utf-8')
