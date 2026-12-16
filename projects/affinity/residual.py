"""Supplementary listening check on two weak direct hits.

Use the actual final AAC mix minus an independently re-encoded omission mix.
Keep all musical automation, master gain and the original limiter envelope.
The two displaced controls are genuine new mixes, encoded before measuring.
No result from this file changes the program or the direct matches.
"""
import bench as b
from conduction import R,F,SPF,level,shaped,peak,db
import parts,stage,mastering as m
import os,json,io,sys,hashlib,subprocess
import numpy as np
import soundfile as sf
from scipy import signal

TARGETS=(939,1678)
SHIFTS=(-641,1223)
N=b.AUDIO_FRAMES
PATH=b.path('private/forensics')
AAC=['ffmpeg','-hide_banner','-v','error','-y','-nostdin',
     '-threads','1','-filter_threads','1','-f','wav','-i','pipe:0',
     '-map','0:a:0','-map_metadata','-1',*m.AAC,'-use_editlist','1']

def digest(x):
 return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()

def audio(path):
 a=b.decode(path)
 assert len(a)>=N and a.shape[1]==2 and np.isfinite(a).all()
 return a[:N]

def encode(tag,samples):
 b.budget()
 path=PATH/(tag+'.m4a')
 data=io.BytesIO()
 assert peak(samples)<1.,('Clip',tag,peak(samples))
 sf.write(data,samples,R,subtype='PCM_24',format='WAV')
 raw=data.getvalue()
 proc=subprocess.run([*AAC,str(path)],input=raw,stdout=subprocess.PIPE,
      stderr=subprocess.PIPE,creationflags=b.CREATION_FLAGS)
 if proc.returncode:raise RuntimeError(proc.stderr.decode('utf8','replace')[-550:])
 decoded=audio(path)
 data.seek(0)
 quantized,sr=sf.read(data,dtype='float32')
 assert sr==R and len(quantized)==N
 return decoded,quantized,dict(input_hash=digest(quantized),aac=b.sha(path),decoded_hash=digest(decoded),
                               input_peak=round(db(peak(samples)),6))

def build(sources,music,subject=None,offset=0):
 effects=np.zeros_like(music)
 for s in sources:
  if s.frame!=subject:s.add(effects)
  elif offset is not None:s.take.mix(effects,(s.frame*SPF+offset)/R)
 # Same two bus taps, panning, timing and taper as mastering.engine().
 return shaped(music+effects,.002,.212)

def direct(data,source,ref):
 return stage.find_hit(data,ref,source.frame/F,source.take.hit/R)

def normalized(data,ref,where):
 # Independent ordinary two-channel normalized correlation across the whole
 # take, without the pre-emphasis or short window used in the direct check.
 # Each lag has its own energy. No delay is supplied to this estimator.
 radius=round(.085*R)
 take=ref.astype(np.float64)
 n=len(ref)
 seg=data[where-radius:where+n+radius].astype(np.float64)
 assert len(seg)==n+2*radius
 numerator=sum(signal.correlate(seg[:,k],take[:,k],method='fft',mode='valid') for k in (0,1))
 power=np.r_[0,np.cumsum((seg**2).sum(axis=1))]
 denom=np.sqrt(np.maximum(1e-18,(power[n:]-power[:-n])*np.sum(take**2)))
 rho=numerator/denom
 i=int(np.argmax(rho))
 lag=i-radius
 alt=np.abs(np.arange(len(rho))-i)>round(.004*R)
 return dict(lag_samples=lag,delay_ms=round(lag*1000/R,6),
             correlation=round(float(rho[i]),7),outside_4ms=round(float(rho[alt].max()),7))

def analyze(data,omit,subject,ref,fixed,control=None):
 # The same reference and neutral zero are used for every tested program.
 base=subject.frame*SPF-subject.take.hit
 expect=ref*fixed[base:base+len(ref),None]
 res=data-omit
 score=direct(res,subject,ref)
 all_take=normalized(res,expect,base)
 i=base+all_take['lag_samples']
 observed=res[i:i+len(expect)]
 noise=observed-expect
 snr=10*np.log10(float(np.sum(expect**2))/max(1e-18,float(np.sum(noise**2))))
 record=dict(source='master' if control is None else 'displaced control',
          residual_test=score,full_take=all_take,whole_take_snr_db=round(float(snr),4),
          residual_peak_db=round(db(peak(observed)),4))
 if control is not None:
  record.update(known_samples=control,known_ms=round(control*1000/R,6),
                full_take_error_samples=all_take['lag_samples']-control,
                window_error_samples=round(score['delay_ms']*R/1000)-control)
 return record

def run():
 assert os.getenv('CINETIC_JOB_CAPPED'),'Submit through projects/queue_run.py'
 b.budget()
 PATH.mkdir(exist_ok=True)
 started=b.utc()
 movie=b.path('final.mp4')
 source_hash=b.sha(movie)
 assert source_hash==b.read('tests/native-verified.json')['sha256']
 direct_hash=b.sha('matches.json')
 ratings={j['frame']:j for j in b.read('matches.json')}
 notes={j['frame']:j for j in b.read('tests/timings.json')}
 assert all(ratings[f]['evidence']=='weak' and ratings[f]['delay_ms'] is None for f in TARGETS)
 meta=b.read('tests/main-mix.json')
 amount=level(meta['master_db'])
 sources=list(parts.score())
 assert len(sources)==30
 y=m.musical()
 for s in sources:
  # Retain ALL original dips, including those underneath the omitted action.
  s.duck(y)
  ref,sr=sf.read(b.path(f'private/references/{s.frame}.wav'),dtype='float32')
  assert sr==R and notes[s.frame]['hit']==s.take.hit
  assert np.array_equal(ref,s.take.buf.astype(np.float32)),s.frame
 x=build(sources,y)
 b.budget()
 original,curve=m.limiter(x,m.detect(x),amount,meta['gain_cap_db'])
 fixed=curve*amount
 assert np.array_equal(x*fixed[:,None],original)
 master=audio(movie)
 base,pcm,base_record=encode('unity',original)
 prev,sr=sf.read(b.path('private/score.wav'),dtype='float32')
 assert sr==R and len(prev)==N
 pni=int(np.count_nonzero(prev!=pcm))
 nui=int(np.count_nonzero(base!=master))
 base_record.update(pcm_mismatches=pni,aac_decode_mismatches=nui,
        max_pcm_change=peak(prev-pcm),max_aac_decode_change=peak(master-base))
 print('Rebuild',base_record,flush=True)
 assert pni==0 and nui==0,base_record
 result=dict(started=started,source_sha256=source_hash,raw_sha256=b.sha('private/score.wav'),
     original_matches_sha256=direct_hash,control=base_record,peak_reduction_db=db(curve.min()),
     master_gain_db=meta['master_db'],envelope_hash=digest(fixed),
     rate=R,frame_rate=F,clock_samples=N,verified_takes=len(sources),
     conditions='Original sidechain, limiter envelope and gain. Omission and shifted controls encoded as AAC-LC. Correlation in a plus or minus 85 ms search.',
     cases=[])
 del x,original,curve,base,pcm,prev
 for frame in TARGETS:
  b.budget()
  s=next(q for q in sources if q.frame==frame)
  ref,_=sf.read(b.path(f'private/references/{frame}.wav'),dtype='float32')
  minus=build(sources,y,frame,None)*fixed[:,None]
  omit,_,spec=encode('omit-'+str(frame),minus)
  before=direct(master,s,ref)
  assert before['evidence']==ratings[frame]['evidence']
  trial=dict(frame=frame,action=s.action,anchor=frame*SPF,source_hit=s.take.hit,take_samples=len(ref),
     source_hash=digest(ref),direct=ratings[frame],omission=spec,omission_only=direct(omit,s,ref),
     residual=analyze(master,omit,s,ref,fixed),controls=[])
  print(frame,'Residual',trial['residual'],flush=True)
  del minus
  for delta in SHIFTS:
   b.budget()
   shifted=build(sources,y,frame,delta)*fixed[:,None]
   new,_,spec=encode(f'{frame}-control-{delta:+d}',shifted)
   item=analyze(new,omit,s,ref,fixed,control=delta)
   item.update(encoding=spec)
   trial['controls'].append(item)
   print(frame,delta,'lag',item['full_take']['lag_samples'],'window',item['residual_test'],flush=True)
   del shifted,new
  result['cases'].append(trial)
  b.write('tests/residual.json',result)
  del omit
 assert source_hash==b.sha(movie) and direct_hash==b.sha('matches.json')
 result['completed']=b.utc()
 result['control_sample_errors']=[(c['window_error_samples'],c['full_take_error_samples'])
                                  for trial in result['cases'] for c in trial['controls']]
 b.write('tests/residual.json',result)
 print('Control errors',result['control_sample_errors'],'direct results unchanged',flush=True)
if __name__=='__main__':run()
