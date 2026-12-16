"""Stereo print bus, direct-source cue checks and optional AAC proof."""
import bench as b
from conduction import *
import parts
import stage
import json
import os,sys,subprocess
from scipy import ndimage
import pyloudnorm as pyln

TARGET=-14.53
LIMIT=-2.13
AAC=['-c:a','aac','-b:a','256k','-aac_pns','0','-aac_tns','0','-ar',str(R),'-ac','2']
def detect(x):
 # Split the 4× meter into overlapping windows with thirty-two guard
 # samples. Kaiser filter is fully inside the guards.
 y=np.zeros(len(x),np.float32)
 n=R*4
 for j in range(0,len(x),n):
  u=max(0,j-32)
  z=min(len(x),j+n+32)
  a=signal.resample_poly(x[u:z],4,1,axis=0,window=('kaiser',7.4))
  k=np.abs(a).reshape(-1,4,2).max(axis=(1,2))
  y[j:j+n]=k[j-u:j+n-u]
 return y
def limiter(x,peak4,amount,limit):
 # The short release is inaudible between kick attacks. Both channels share
 # exactly one envelope. Guard a fast onset with two anticipatory passes.
 goal=level(limit)
 maxenv=ndimage.maximum_filter1d(peak4,size=samples(.023)+1,origin=samples(.006),mode='nearest')
 gain=np.minimum(1,goal/(1e-10+maxenv*amount))
 hold=gain.copy()
 for _ in range(3):hold=ndimage.uniform_filter1d(hold,size=samples(.0026),mode='nearest')
 # A second, slower release only after reductions greater than half a dB.
 slow=ndimage.minimum_filter1d(hold,size=samples(.024)+1,origin=samples(.011),mode='nearest')
 broad=ndimage.uniform_filter1d(slow,size=samples(.015),mode='nearest')
 shape=np.minimum(hold,1-.707*(1-broad))
 return x*(shape*amount)[:,None],shape
def meter(x,rate=R):
 return float(pyln.Meter(rate).integrated_loudness(x))
def path(key):
 return b.path('private/'+key+'.wav')
def write(key,x):
 sf.write(path(key),x,R,'PCM_24')
def tail(x,finish=2614,wet_db=-35.6):
 # Gate the two later guitar pickups. A quiet reflection of the real chord
 # continues under the end card and no new impulses enter the picture.
 a,z=2579*SPF,finish*SPF
 phrase=shaped(x[a:z],.155,.124)
 rng=np.random.default_rng(12819)
 t=np.arange(samples(1.69))/R
 impulse=np.zeros((len(t),2),np.float32)
 for n,(lo,hi,life,dbv)in enumerate([(155,835,.266,-2),(830,2596,.182,-6),(2751,7283,.077,-11)]):
  noise=rng.standard_normal(impulse.shape,dtype=np.float32)
  bands=eq(noise,lo,hi)
  env=smooth(np.clip((t-.03)/.047,0,1))*np.exp(-t/life)
  impulse+=scaled(bands,-.4)*level(dbv)*env[:,None]
 wet=signal.fftconvolve(phrase,impulse,axes=0)[:len(x)-a]
 natural=shaped(x[:z],0,.153)
 y=np.zeros_like(x)
 y[:z]=natural
 y[a:]+=scaled(wet,wet_db)
 return y
def musical(finish=2614,wet_db=-35.1):
 x=b.decode('private/cutA.wav')[:b.AUDIO_FRAMES].copy()
 assert x.shape==(b.AUDIO_FRAMES,2)
 # Retain the natural original body while letting short foreground details
 # speak. The strings return at the end with a gently lifted level.
 u=np.arange(len(x),dtype=np.float32)/SPF
 knots=[(0,0),(1104,0),(1152,.38),(1385,.15),(1420,-.65),(1462,.17),(1632,.38),
        (1692,.02),(2010,0),(2238,-.25),(2318,0),(2414,.82),(2510,1.08),
        (2542,1.27),(2593,1.79),(2636,-1.8),(2657,-9),(2670,-18),(2690,-39),(2700,-90)]
 y=np.interp(u,*zip(*knots)).astype(np.float32)
 x*=np.power(10,y/20)[:,None]
 return tail(highpass(x,23,2),finish,wet_db)
def contact_ref(take,name):
 f=b.path('private/references')
 f.mkdir(exist_ok=True)
 sf.write(f/(name+'.wav'),take,R,'FLOAT')
def engine(spots,style):
 dry=musical()
 y=dry.copy()
 fx=np.zeros_like(y)
 for s in spots:
  s.duck(y)
  s.add(fx)
 x=y+fx
 # The taper only touches the support decay and the already-faded last echo.
 x=shaped(x,.002,.212)
 if style=='main':
  write('effects',fx)
 b.budget()
 vol=meter(x)
 meter4=detect(x)
 dbt=db(peak(meter4))
 print('Input',round(vol,3),round(dbt,3),flush=True)
 total=TARGET-vol
 for k in range(3):
  b.budget()
  out,limit=limiter(x,meter4,level(total),LIMIT)
  actual=meter(out)
  if abs(actual-TARGET)<.012:break
  total+=TARGET-actual
 print('Output',round(actual,3),round(db(peak(out)),3),
       'trim',round(total,3),'limit',round(db(limit.min()),3),flush=True)
 info=dict(style=style,input_LUFS=vol,input_true_peak=dbt,master_db=total,loudness=actual,
           peak_db=db(peak(out)),true_peak=db(peak(detect(out))),gain_cap_db=LIMIT,
           max_reduction=db(limit.min()),reduction_percent=float(100*np.mean(limit<.97)),
           p99_reduction=db(np.percentile(limit,1)))
 if style=='main':
  write('score',out)
  b.write('cues.json',[s.cue()for s in spots])
  times=[s.timing()for s in spots]
  for s in spots:contact_ref(s.take.buf,str(s.frame))
  b.write('tests/timings.json',times)
 else:write(style,out)
 b.write('tests/'+style+'-mix.json',info)
 return out,info

def matches(movie,public=False):
 # This tests the decoded file itself. No measured offsets are forced to zero.
 x=b.decode(movie)
 events=b.read('tests/timings.json')
 detailed=[]
 general=[]
 for note in events:
  k=note['frame']
  r,sr=sf.read(b.path(f'private/references/{k}.wav'),dtype='float32')
  assert sr==R
  result=stage.find_hit(x,r,k/F,note['hit']/R)
  row=dict(frame=k,action=note['action'],**result)
  detailed.append(row)
  data=dict(row)
  data.pop('next_peak')
  if data['evidence']!='match':data['delay_ms']=None
  general.append(data)
 b.write('tests/'+b.path(movie).stem+'-measured.json',detailed)
 if public:b.write('matches.json',general)
 print('Direct',len(general),'matched',sum(s['evidence']=='match'for s in general),
       [(s['frame'],s['evidence'],s['delay_ms']) for s in general
        if s['evidence']!='match' or abs(s['delay_ms'])>.5],flush=True)
 return general

def verify_audio(movie,public=False):
 b.budget()
 checks=matches(movie,public=public)
 values=b.decode(movie)
 N=min(len(values),b.AUDIO_FRAMES)
 q=values[:N]
 # EBU values in FFmpeg are used for final authority. These are working meters.
 m=mono(q)
 likely=stereo(m)
 correlation=float(np.corrcoef(q.T)[0,1])
 info=dict(samples=len(values),clock=b.AUDIO_FRAMES,measured=N,
           loudness=meter(q),mono_stereo_LUFS=meter(likely),ratio=correlation,
           peak_db=db(peak(q)),true_peak=db(peak(detect(q))),finite=bool(np.all(np.isfinite(values))),
           head_first=db(peak(q[:8])),tail_50ms=db(peak(q[-samples(.05):])),
           last_100ms=db(peak(q[-samples(.1):])),tail_last_sample=db(peak(q[-1])),
           overshoot_max=db(peak(values[N:])) if N<len(values)else None)
 b.write('tests/'+b.path(movie).stem+'-audio.json',info)
 print('Measured',json.dumps(info),flush=True)
 return info

def aac_check():
 out=b.path('private/mix-test.m4a')
 b.pipe(['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','1',
         '-filter_threads','1','-i',path('score'),*AAC,out])
 return verify_audio(out)
def build(aac=True):
 spots=list(parts.score())
 assert all(i.frame<j.frame for i,j in zip(spots,spots[1:]))
 print(b.utc(),'Start',len(spots),'gestures',flush=True)
 arr,info=engine(spots,'main')
 if aac:aac_check()
 print(b.utc(),'End',flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 if len(sys.argv)==1:build()
 elif sys.argv[1]=='scan':verify_audio(sys.argv[2],len(sys.argv)>3 and sys.argv[3]=='public')
 else:raise SystemExit('Unknown sound operation')
