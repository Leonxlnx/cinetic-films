"""Stereo program. Master from the signed source edit, one stereo-linked, preemptive gain pass."""
from foley import *
from scipy import ndimage
import gc
sys.path.insert(1,str(proj.parent.parent/'cinetic-studio'/'scripts'))
import stage
OUT=proj/'output'
OUT.mkdir(exist_ok=True)
FF=['ffmpeg','-hide_banner','-nostdin','-threads','1','-filter_threads','1']
RAW=['-f','f32le','-ar',str(S),'-ac','2','-i','pipe:0']
ARR['tight']=[tuple(p) if p[0]!=14 else (14.,0.,5.72,31,-16) for p in ARR['ee']]
def jsonfile(path,data):
 path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def inspect(program):
 opts=FF+['-nostats']+RAW+['-af','ebur128=peak=true:framelog=verbose','-f','null','-']
 p=sp.run(opts,input=program.astype('f4',copy=False).tobytes(),stdout=sp.PIPE,stderr=sp.PIPE)
 if p.returncode:raise ValueError(p.stderr.decode()[-900:])
 s=p.stderr.decode('utf-8','replace')
 result=s.rsplit('Summary:',1)[-1]
 return {k:float(re.search(r'\b'+term+r':\s*([-0-9.]+)\s+',result)[1]) for k,term in [('integrated','I'),('range','LRA'),('true_peak','Peak')]}
def maxpeak(y):
 # Four-times oversampled stereo peak envelope. Pad neighboring blocks before measuring.
 n=len(y);step=S*2
 v=np.empty(n,'f4')
 for j in range(0,n,step):
  lo=max(j-128,0);hi=min(j+step+128,n)
  a=resample(y[lo:hi],4,1)
  last=min(step,n-j)
  track=a[(j-lo)*4:(j-lo+last)*4].reshape(-1,4,2)
  v[j:j+last]=np.maximum(np.max(track,axis=(1,2)),-np.min(track,axis=(1,2)))
 return v
def decay(x,ms):
 n=len(x);step=4800
 y=np.empty_like(x)
 horizon=np.exp(np.arange(step,dtype='f8')/(ms*.001*S))
 prev=0.
 factor=math.exp(-1./(ms*.001*S))
 for lo in range(0,n,step):
  v=x[lo:lo+step].astype('f8')
  rate=horizon[:len(v)]
  v[0]=max(v[0],prev*factor)
  z=np.maximum.accumulate(v*rate)/rate
  y[lo:lo+step]=z
  prev=z[-1]
 return y
def master(y,goal=-14.53,ceiling=-1.85):
 pre=inspect(y)
 peaks=maxpeak(y)
 desired=goal-pre['integrated']
 soft=1.36
 for i in range(2):
  guard.budget(proj,10)
  p=20.*np.log10(peaks+1.e-10)+desired-ceiling
  request=np.where(p>soft,p,np.square(np.clip(p+soft,.0,soft*2.))/(4.*soft))
  hold=ndimage.maximum_filter1d(request,2*165+1)
  x=decay(hold,32.)
  sm=ndimage.gaussian_filter1d(x,37.,truncate=3.1)
  g=db((desired-sm).astype('f4'))
  out=y*g[:,None]
  post=inspect(out)
  if i or abs(goal-post['integrated'])<.095:break
  desired+=goal-post['integrated']
 details=dict(before=pre,after=post,pregain_db=round(float(desired),3),
  max_reduction_db=round(float(np.max(sm)),3),fraction_reduced_by_1dB=round(float((sm>1.).mean()),5),
  average_reduction_db=round(float(sm.mean()),4))
 return out,details

def cut():
 x=source(S,True)
 # The final release at source bar 120 is removed before it can enter the new phrase.
 y=weave(x,'tight',S)
 del x
 b=1806*SPF
 t=np.arange(-6000,100,dtype='f4')
 meter=np.interp(t,[-6000,-4030,-920,-335,0,100],[0.,0.,-5.8,-5.8,0.,0.])
 y[b-6000:b+100]*=db(meter)[:,None]
 # Preserve the measured dynamics across each phrase.
 y*=db(-18.4-level(y))
 return y
def encode(path,y,bitrate='256k'):
 args=FF+['-v','error']+RAW+['-map_metadata','-1','-c:a','aac','-aac_coder','twoloop','-b:a',bitrate,'-ar','48000','-movflags','+faststart','-y',str(path)]
 p=sp.run(args,input=y.astype('f4',copy=False).tobytes(),stdout=sp.PIPE,stderr=sp.PIPE)
 if p.returncode:raise RuntimeError(p.stderr.decode()[-800:])
 return decode(path,S,True)[:45*S]
def read_mix(path):
 return decode(path,S,True)[:45*S]
def evidence(program,items):
 assert len(program)>=45*S
 marks=[]
 for item in items:
  w,position=item.encode()
  result=stage.find_hit(program,w,item.frame/60.,position/S,search=.085)
  marks.append(dict(**item.row(),**result))
 return marks
def aac_report(program,items):
 direct=evidence(program,items)
 stats=inspect(program)
 mono=np.repeat(program.mean(axis=1,keepdims=True),2,axis=1)
 mono_stats=inspect(mono)
 end=level(program[-round(.064*S):])
 stereo=np.corrcoef(program.T)[0,1]
 stats.update(mono_integrated=mono_stats['integrated'],mono_peak=mono_stats['true_peak'],
  stereo_correlation=round(float(stereo),4),last64ms=round(float(end),1))
 return direct,stats
def version(tag,music,edition='open',gain=1.7,save=False,ceiling=-1.85):
 its=events(edition)
 track,duck,audit=place(its,gain)
 y=music*duck+track
 del track,duck
 full,info=master(y,ceiling=ceiling)
 del y;gc.collect()
 print(tag,'program',info,flush=True)
 path=(OUT/'score.m4a' if save else proof/(tag+'.m4a'))
 prog=encode(path,full)
 del full;gc.collect()
 table,report=aac_report(prog,its)
 print('AAC',report,flush=True)
 print('evidence',[(r['frame'],round(r['correlation'],3),r['delay_ms'],r['evidence']) for r in table],flush=True)
 savecheck(tag,prog,S)
 doc=dict(edition=edition,cue_gain=gain,master=info,decoded=report,takes=audit,matches=table)
 jsonfile(proof/(tag+'-meter.json'),doc)
 if save:
  assert -15<=report['integrated']<=-14. and report['true_peak']<=-1.2
  jsonfile(OUT/'score-check.json',doc)
  jsonfile(proj/'cues.json',[x.row() for x in its])
if __name__=='__main__':
 guard.budget(proj,10)
 src=cut()
 for arg in sys.argv[1:] or ['aud-A:open:1.75']:
  name,edition,gain,*options=arg.split(':')
  version(name,src,edition,float(gain),save='save' in options)
