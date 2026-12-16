"""Stereo mix, isolated cue records and decoded-master tests.

The cue list is not a beat grid. Each named event is a start of a specific
physical gesture or a contact. Further texture runs between these contacts.
Levels of the small source excerpts in hits() are peak targets before bus gain.
"""
from score import *
from dataclasses import dataclass

TARGET=-14.53
MEMO=R/'data'
PUBLIC=R/'public.txt'
HEADROOM=-2.18

def air(length,seed=7,lo=88,hi=980,crest=.79):
 # Screen movement with a little of the air pressure released at the joint.
 n=sec(length)
 rng=np.random.default_rng(seed)
 z=rng.standard_normal((n,2),dtype=np.float32)
 z=band(z,lo,hi,order=2)
 t=np.linspace(0,1,n,dtype=np.float32)
 e=np.where(t<crest,(t/crest)**2.1,((1-t)/(1-crest))**1.8)
 return topeak(z*e[:,None],0)
def focus(z,field=False):
 # Preserve the recorded center. Reduce excessive side information most at the
 # bottom and a little in the body of this unusually wide original recording.
 m=.5*(z[:,0]+z[:,1]);s=.5*(z[:,0]-z[:,1])
 def shelf(freq):
  low=signal.butter(2,freq/(F/2),btype='lowpass',output='sos')
  return signal.sosfiltfilt(low,s).astype('float32')
 if field:s=.53*s-.16*shelf(197)
 else:s=.86*s-.17*shelf(1295)-.15*shelf(172)
 return np.column_stack([m+s,m-s])
def stroke(v,pan=.1):
 # A pressure change along one line, with a different near and far response.
 d=len(v)
 mov=np.linspace(.15,1,d,dtype=np.float32)
 z=stereo(v)
 return np.column_stack((z[:,0]*np.sqrt(1.-pan*mov),z[:,1]*np.sqrt(1.+pan*mov)))
def tick_hush(frequency=835,length=.205,seed=8):
 # A short, damped resonance with a weak upper inharmonic.
 t=np.arange(sec(length),dtype=np.float32)/F
 attack=1.-np.exp(-t/.00143)
 phase=2*np.pi*frequency*(t+.00096*(1-np.exp(-t/.0026)))
 x=.85*np.sin(phase)*np.exp(-t/.039)
 x+=.24*np.sin(phase*2.424)*np.exp(-t/.024)
 x+=.12*np.sin(phase*.496)*np.exp(-t/.065)
 scratch=air(length,seed,1000,5300,crest=.023)
 return edges(topeak(x*attack+.15*mono(scratch),0),.0014,.045)
def pulse(hz=58,seconds=.44):
 t=np.arange(sec(seconds),dtype=np.float32)/F
 x=np.sin(2*np.pi*(hz*t+1.52*(1-np.exp(-28*t))))*np.exp(-t/.133)
 x+=.35*np.sin(2*np.pi*hz*1.98*t)*np.exp(-t/.056)
 return edges(topeak(x,0),.006,.095)
def duo(primary,secondary,level=-8,at=.009):
 a=sec(at);out=np.zeros((max(len(primary),a+len(secondary)),2),np.float32)
 add(out,0,stereo(topeak(primary,0)))
 add(out,a,stereo(topeak(secondary,level)))
 return topeak(out,0)
def tap(which=0,rate=1,frequency=693):
 z=excerpt('fire-1',.761 if not which else 2.302,.932 if not which else 2.467,rate,260,8500)
 z=body(z,.002)
 return duo(z,tick_hush(frequency),-9,.001)
def impact(name,rate=1,hi=13300,lo=76,stop=.22,flip=False):
 q=body(excerpt(name,0,None,rate,lo,hi,flip=flip),.0012)
 if stop and len(q)>sec(stop):q=edges(q[:sec(stop)],.0009,min(.045,stop/3))
 return q
def graphite(index=1,rate=1,back=False):
 a,b=[(.01,.266),(.276,.677),(.718,.950),(.944,1.297)][index]
 return body(excerpt('pencil_write',a,b,rate,550,9050,flip=back),.002)
def click_release():
 # Leave less pre-noise than the recording has. The small second strike
 # follows this click by a few hundredths as the selector changes.
 s=impact('clink2',1.21,9100,751,.128)
 return edges(s[sec(.017):],.0018,.021)
def synthetic_glass():
 a=impact('bing1',1.31,6400,210,.17)
 b=tick_hush(1262,.25)
 return duo(b,a,-14,.006)
def lacing():
 # The leading rails, then the small cross braces and final pinwork.
 seq=np.zeros((sec(1.37),2),np.float32)
 rng=np.random.default_rng(864)
 for i,t in enumerate((.000,.041,.092,.17,.256,.306,.354,.433,.497,.615,.711,.746,.793,.84,.88,.903,.935,.96)):
  rate=.58+.94*t+float(rng.random()*.32)
  name=['clink1_0','clink2','fire-1','clink3','thud2'][i%5]
  if name=='fire-1':q=tap(i%2,rate,713)
  else:q=impact(name,rate,9000,269,.13)
  amp=-6.-2*math.cos(3*t)-6.*rng.random()
  pan=np.clip((.3+.23*t)*(-1 if i%2 else 1),-.63,.63)
  add(seq,sec(t),spread(topeak(q,amp),pan))
 return topeak(edges(seq,.0014,.14),0)
def foil_sweep():
 n=sec(.66);z=np.zeros((n,2),np.float32)
 for j in range(5):
  cut=graphite(j%4,1.28+j*.163,bool(j%2))
  add(z,sec(.133*j),spread(topeak(cut,-5.-j*.86),-.4+j*.21))
 return edges(z,.004,.046)
def low_roll(length,rate=.86):
 room=excerpt('vent',4.58,4.58+length*rate,rate,46,690,collapse=False)
 n=len(room);q=np.linspace(0,1,n,dtype=np.float32)
 return focus(room,True)*(np.maximum(0.,np.sin(q*np.pi))**1.39)[:,None]

@dataclass
class Cue:
 frame:int
 action:str
 signal:np.ndarray
 direct:bool=True
 music:bool=False
 def stamp(self):return dict(frame=self.frame,action=self.action)
 def dry(self):return self.signal
def hits():
 out=[]
 def put(f,desc,x,level,pan=0,direct=True):
  z=topeak(spread(x,pan),level)
  out.append(Cue(int(f),desc,z,direct))
 def bed(f,x,level,pan=0):
  out.append(Cue(f,'',spread(torms(x,level),pan),False))
 def airpass(f,x,level,pan=0):put(f,'',x,level,pan,False)
 guard.budget(R,10)
 # Native camera sound below the opening, high-passed against the source wind.
 z=excerpt('vent',4.24,8.17,1,39,1840,fi=.009,fo=1.15,collapse=False)
 bed(0,focus(z,True),-24.65)
 airpass(5,excerpt('fire-1',.178,2.77,.876,400,14400,fi=.074,fo=.34),-13.8,.1)
 airpass(67,air(1.322,141,100,1090,.72),-21,.13)
 put(119,'An ember breaks away from the vent.',duo(tap(0,.71,909),pulse(75),-3,.008),-12.6,.19)
 put(141,'The first copper print takes the shape of the cloud.',graphite(2,.697,True),-18.2,-.1)
 airpass(158,stroke(foil_sweep(),-.25),-21.1)
 airpass(182,air(.673,114,208,1560,.75),-20.2,-.08)
 put(221,'The falling ember lands in the question mark.',duo(tick_hush(851),impact('clink1_0',1.39,6800,450,.065),-7.6,.001),-13.55,.12)
 # Reading, collecting and posting the CSV.
 airpass(271,air(.776,11,330,2000,.44),-23.4)
 put(309,'The dated rows spread out from the January observation.',stroke(graphite(0,.845),-.47),-16.3,.16)
 put(385,'The January rule releases the measured profile.',foil_sweep(),-15.6,-.21)
 put(438,'The rows close into the point before the CSV suffix.',tap(1,1.28,581),-14.8,.11)
 put(473,'The small profile folds into the departing file point.',stroke(graphite(1,1.17,True),.44),-18.6)
 put(537,'The point completes the request for a plot.',duo(tap(0,1.33,743),pulse(122,.216),-4.9),-16.2)
 airpass(551,air(.995,37,177,2230,.41),-21.1,.18)
 put(615,'The chart baseline reaches under the first request.',stroke(graphite(3,1.3),-.42),-16.6,-.24)
 airpass(628,foil_sweep(),-19.4)
 airpass(668,stroke(excerpt('fire-1',.28,1.26,1.09,780,13000),.62),-17.5)
 put(782,'The January bar is picked out of the annual profile.',tap(1,1.1,665),-17.2,-.29)
 airpass(798,air(1.087,854,91,1703,.81),-17.2,-.08)
 # Close cut on the particles. More of the real field comes forward here.
 airpass(843,low_roll(2.07,.67),-10.6,.19)
 put(861,'The scale breaks to a close view of the molten fragment.',duo(pulse(69,.44),impact('thud3',.774,4600,103,.19),-2.6,.002),-11.4,.15)
 airpass(867,excerpt('fire-1',.252,2.01,1.12,180,15840,fo=.42),-10.8,.3)
 airpass(872,graphite(3,.621),-16.7,-.3)
 airpass(914,air(.86,158,180,2920,.71),-17.3,.24)
 put(967,'The charcoal field clears back to the full 41 m scale.',duo(graphite(0,1.6),tick_hush(472),-7,.002),-15.5,-.05)
 # Two related but different contacts with the selector.
 put(1074,'The pointer selects episode 16.',duo(tap(0,.842,665),impact('clink1_0',.95,9500,820,.107),-5,.001),-12.2,-.13)
 airpass(1078,low_roll(1.56,1.036),-16.1)
 airpass(1081,air(.924,92,190,2240,.42),-21.1,-.16)
 airpass(1115,graphite(1,1.13),-18,.18)
 put(1274,'The pointer selects episode 35.',duo(tap(1,.919,801),click_release(),-5.3,.001),-11.55,.31)
 airpass(1276,low_roll(1.43,1.072),-14.4,.17)
 airpass(1277,air(.74,67,257,2051,.51),-21.2,.23)
 airpass(1322,graphite(1,1.245),-18.6,.23)
 # Leave the recorded mallets exposed as the words separate.
 airpass(1433,air(.987,515,93,2076,.5),-18.9)
 put(1474,'The annual strip releases the second request.',stroke(graphite(2,1.29,True),.48),-17.2,-.16)
 put(1609,'The first truss lifts from the outer corner of the E.',stroke(graphite(3,.734,True),-.4),-23.4)
 # The sound of iron gathers before the orchestral return.
 put(1661,'The lettering separates into iron members.',lacing(),-14.9)
 airpass(1667,air(.996,114,249,1617,.69),-20.7,-.09)
 put(1735,'The copper point reaches the tower antenna.',synthetic_glass(),-16.4,.02)
 airpass(1740,graphite(1,.758),-20.1,.22)
 airpass(1808,stroke(air(1.488,111,78,1294,.59),.34),-19.7)
 put(1882,'The October jet starts beside the tower.',duo(impact('thud3',.634,3700,102,.38),pulse(68,.39),-3,.005),-12.1,-.24)
 airpass(1888,low_roll(2.64,.772),-15.4,-.17)
 airpass(1905,excerpt('fire-1',.123,2.649,1.03,215,12400,fi=.31,fo=.655),-14.4,-.27)
 put(2040,'The lower guide departs from the antenna tip.',stroke(graphite(2,.732),-.3),-16.6,.16)
 airpass(2087,graphite(3,.98,True),-18.9)
 put(2133,'The measuring point stops at the higher mark.',duo(tap(1,1.33,921),synthetic_glass(),-6,.003),-14.8,-.01)
 airpass(2201,excerpt('fire-1',1.238,2.79,1.15,250,10900,fi=.17,fo=.41),-19.6,-.3)
 # The last orchestral punctuation supplies the stop. Leave a rest before the mark.
 airpass(2284,stroke(air(1.099,843,106,980,.48),-.58),-18.8)
 put(2330,'The opposing levels pass one another.',stroke(graphite(2,.924),.41),-18.7,.11)
 airpass(2333,stroke(air(.888,615,114,1494,.46),.6),-20.1)
 airpass(2469,air(.634,975,138,1213,.81),-24.1)
 put(2561,'The last copper point joins the centered signature.',duo(tick_hush(684,.319),impact('bing1',.715,4500,112,.82),-22,.004),-27.8)
 return sorted(out,key=lambda a:a.frame)

# These are measured musical attacks, already present in the selected score.
SCORE_MARKS=[
 (7,'The orchestral attack opens over the real fountain.'),
 (647,'The ink columns climb with the new string phrase.'),
 (1514,'Eiffel lifts into the space between the two halves of the request.'),
 (1554,'The point lands on the i as the second word settles.'),
 (1714,'The returning brass turns the tower drawing into a blue negative.'),
 (2420,'The sentence settles as the orchestra stops.'),
 (2501,'A final gong releases the copper drop.')]
AUTOMATION=[(0,-1.7),(68,-.52),(141,-1.63),(206,-1.51),(221,0.),(397,-.57),(632,-.45),
 (671,.2),(788,-1.05),(851,-1.43),(919,-1.35),(974,-.98),(1027,.1),(1270,-.8),
 (1397,.0),(1488,-1.45),(1560,-1.92),(1648,-.77),(1696,-1.08),(1739,.19),(1900,.59),
 (2091,-.26),(2183,.27),(2380,.26),(2446,-.31),(2480,-2.74),(2517,-3.18),
 (2574,-3.04),(2650,-4.58),(2699,-13.6)]
def bus():
 score=focus(underscore())
 env=automate(len(score),AUTOMATION)
 score=score*env[:,None]
 score*=gain(-15.53-loud(score))
 fx=hits()
 sfx=np.zeros((N,2),np.float32)
 for h in fx:add(sfx,h.frame*SPF,h.signal)
 marks=[a for a in fx if a.direct]
 for f,action in SCORE_MARKS:
  pos=f*SPF
  marks.append(Cue(f,action,score[pos:pos+sec(.24)],True,True))
 marks.sort(key=lambda h:h.frame)
 assert len({h.frame for h in marks})==len(marks)
 return score,sfx,marks
def dbtp(z):
 return peak(signal.resample_poly(z,4,1,axis=0))
def control(z,limit=HEADROOM):
 # A short transparent look-ahead on actual oversampled excursions. The gain
 # envelope is common to both channels, with a long, smooth release.
 four=signal.resample_poly(z,4,1,axis=0)
 peak_env=np.abs(four).reshape(len(z),-1).max(axis=1)
 max_peak=ndimage.maximum_filter1d(peak_env,size=sec(.073)+1,origin=sec(.029))
 del four
 target=gain(limit)

 env=np.minimum(1.,target/np.maximum(max_peak,1.e-7))
 h=np.hanning(sec(.012)+1).astype('float32');h/=h.sum()
 stable=signal.fftconvolve(np.pad(env,(len(h)//2,len(h)//2),mode='edge'),h,mode='valid')
 print('Limiter',round(db(env.min()),3),'dB at most,',round(100*np.mean(env<.997),3),'percent reduction time')
 return z*stable[:,None]
def assemble(publish=False):
 guard.budget(R,10)
 score,sfx,marks=bus()
 mix=score+sfx
 assert np.all(np.isfinite(mix))
 print('Integrated',loud(score),loud(sfx),loud(mix),'sample peak',peak(mix),flush=True)
 mix*=gain(TARGET-loud(mix))
 mix=control(mix)
 current=loud(mix)
 true=dbtp(mix)
 if true>-1.9:mix*=gain(-1.95-true)
 print('PCM',current,'LUFS,',peak(mix),'dBFS,',true,'dBTP, corr',np.corrcoef(mix.T)[0,1])
 for name,bounds in [('close',(13.53,18.18)),('iron',(24.12,29.88)),('fall',(37.6,45)),('liquid',(0,5.87))]:
  a,b=bounds
  write(R/f'review/{name}.wav',edges(mix[sec(a):sec(b)],.003 if a else 0,.012))
 if publish:
  write(MEMO/'master.wav',mix)
  save_cues(marks)
 return mix
def save_cues(marks):
 rows=[]
 templates={}
 for hit in marks:
  rows.append(hit.stamp())
  templates['f%d'%hit.frame]=hit.signal[:sec(.37)]
 np.savez(MEMO/'gestures.npz',**templates)
 (R/'cues.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n','utf-8')
def match(z,t):
 # A direct timing test on real stereo takes. Use the same analysis windows
 # for every take. Keep clipped or masked hits inconclusive. The pre-emphasis
 # and confidence criterion follow the local studio's find_hit convention.
 length=min(len(t),sec(.21))
 if length<64 or len(z)<len(t):raise ArithmeticError('Correlation window')
 offsets=len(z)-len(t)+1
 def correlation(y,x):
  y=np.ascontiguousarray(y,dtype=np.float64)
  x=np.ascontiguousarray(x,dtype=np.float64)
  cross=sum(signal.correlate(w,d,'valid',method='fft') for w,d in zip(y.T,x.T))
  power=np.r_[0,np.cumsum(np.einsum('ij,ij->i',y,y))]
  twice=(power[len(x):]-power[:-len(x)])*np.vdot(x.ravel(),x.ravel())
  cc=np.clip(cross/np.sqrt(np.maximum(twice,1.e-20)),-1.,1.)
  point=int(np.argmax(cc));mode=cc[point];m=np.median(cc)
  score=(mode-m)/max(.002,1.4826*np.median(np.abs(cc-m)))
  other=cc[np.abs(np.arange(len(cc))-point)>sec(.004)]
  delta=mode-max(0.,other.max(initial=0.))
  return point,mode,score,delta
 detail=lambda p:p[1:]-.95*p[:-1]
 tap=t[:length];audio=z[:offsets+length-1]
 alternatives=[correlation(audio,tap),correlation(detail(audio),detail(tap))]
 k,ratio,score,separation=max(alternatives,key=lambda a:a[2]*np.sqrt(a[3]))
 evidence='match'
 if ratio<.10 or score<5:evidence='weak'
 elif min(k,offsets-1-k)<2 or separation<max(.02,.08*ratio):evidence='ambiguous'
 return k,ratio,evidence,separation
def measure(filename='final.mp4',save=True):
 decoded=decode(R/filename)[:N]
 gestures=np.load(MEMO/'gestures.npz')
 rows=json.loads((R/'cues.json').read_text('utf-8'))
 report=[]
 for row in rows:
  f=row['frame'];tc_=f*SPF
  dry=gestures['f%d'%f]
  n=len(dry)
  before=min(tc_,sec(.079))
  window=decoded[tc_-before:tc_+n+sec(.079)]
  k,cc,evidence,sep=match(window,dry)
  item=dict(**row,delay_ms=round((k-before)*1000/F,3),correlation=round(float(cc),5),evidence=evidence)
  report.append(item)
  print(f,str(evidence).ljust(10),item['delay_ms'],item['correlation'])
 if save:(R/'matches.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf-8')
 return report
if __name__=='__main__':
 if '--measure' in sys.argv:measure()
 else:assemble('--master' in sys.argv)


