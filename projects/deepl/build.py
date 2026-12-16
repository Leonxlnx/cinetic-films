"""Produce a scored proof, the review cut or the native master of Which you?

Run inside queue_run.py from the workspace. All artifacts stay inside this
study. Each output is a single continuous encode, followed by verification.
"""
from expose import *
import folio
from dataclasses import dataclass,asdict
import argparse,os,subprocess
from datetime import datetime,timezone

MUSIC=ROOT/'work'/'mix1'
AUDIO=MUSIC/'program.m4a'
PREMIX=MUSIC/'program.wav'
TITLE='Which you? | DeepL Pro'
META='Independent concept film. No affiliation or sponsorship.'
WORK=ROOT/'work'
HIDDEN={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {}
def time_now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def log(path,val):
 path.write_text(json.dumps(val,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
@dataclass(frozen=True)
class Pass:
 name:str
 width:int
 start:int=0
 stop:int=2700
 quality:int=14
 preset:str='medium'
 @property
 def height(self):return self.width*9//16
 @property
 def count(self):return self.stop-self.start
 @property
 def seconds(self):return self.count/FPS
 @property
 def path(self):return ROOT/(self.name+'.mp4')
 @property
 def temporary(self):return WORK/(self.name+'.staging.mp4')
 @property
 def record(self):return WORK/(self.name+'-build.json')
 @property
 def level(self):return '4.2' if self.width==1920 else '4.1'
PASSES={'proof':Pass('proof',1280,1467,1964,15,'veryfast'),
        'preview':Pass('preview',1152,quality=16,preset='veryfast'),
        'final':Pass('final',1920,quality=10)}
def export_arguments(p):
 credits=(ROOT/'public.txt').read_text(encoding='utf-8-sig').strip()
 complete=p.start==0 and p.stop==DURATION
 input_args=[
  'ffmpeg','-hide_banner','-nostdin','-nostats','-loglevel','warning','-y',
  '-filter_threads','1','-filter_complex_threads','1','-threads','1',
  '-f','rawvideo','-pixel_format','bgra','-video_size',f'{p.width}x{p.height}',
  '-framerate',str(FPS),'-color_range','pc','-color_primaries','bt709','-color_trc','bt709',
  '-i','pipe:0','-threads','1','-i',str(AUDIO if complete else PREMIX),
  '-map','0:v:0','-map','1:a:0','-map_metadata','-1']
 filters=('scale=in_range=full:out_range=tv:out_color_matrix=bt709:'
  'flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,format=yuv420p,setsar=1,'
  'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
 compression=('colorprim=bt709:transfer=bt709:colormatrix=bt709:open-gop=0:force-cfr=1:'
    'threads=2:lookahead-threads=1:aq-mode=3:aq-strength=0.78:qcomp=0.7')
 picture=[
   '-vf',filters,'-fps_mode:v','cfr','-enc_time_base:v','1:60',
   '-c:v','libx264','-preset',p.preset,'-crf',str(p.quality),'-pix_fmt','yuv420p',
   '-threads:v','2','-profile:v','high','-level:v',p.level,
   '-g','120','-keyint_min','15','-sc_threshold','35','-bf','3','-refs','4',
   '-x264-params',compression,'-color_range','tv','-colorspace','bt709',
   '-color_trc','bt709','-color_primaries','bt709','-chroma_sample_location','left']
 if complete:
  # Random access on actual palette cuts and on the first locked mark.
  # A fresh closed GOP for the still removes motion references from the
  # tiny strokes at the end of the move.
  marks=sorted(set(HARD_CUTS).union([HOLD])-{0})
  picture+=['-force_key_frames:v',','.join(f'{i/FPS:.9f}' for i in marks),'-forced-idr','1']
  sound=['-c:a','copy']
 else:
  # The proof isolates a few bars from the same sample clock. Only its
  # first 12.5 and final 30 milliseconds get new fades to prevent clicks.
  k=48000//FPS
  af=(f'atrim=start_sample={p.start*k}:end_sample={p.stop*k},asetpts=PTS-STARTPTS,'
      f'afade=t=in:ss=0:ns=600,afade=t=out:ss={p.count*k-1440}:ns=1440')
  sound=['-af',af,'-c:a','aac','-b:a','256k','-ar','48000','-ac','2']
 trailer=['-metadata','title='+TITLE,'-metadata','comment='+META,
    '-metadata','description='+credits,'-brand','mp42','-movie_timescale','60000',
    '-video_track_timescale','60000','-movflags','+faststart+write_colr',
    '-f','mp4',str(p.temporary)]
 return input_args+picture+sound+trailer
def motion_table():
 if TRAJECTORY.exists():
  try:return read()
  except (ValueError,KeyError):pass
 return measure()
def send(pipe,pixels):
 data=memoryview(pixels).cast('B')
 while len(data):
  n=pipe.write(data)
  if not n:raise BrokenPipeError('FFmpeg closed the picture pipe.')
  data=data[n:]
def encode(p,video_command=None):
 guard.budget(ROOT,10)
 started=time_now()
 table=motion_table()
 viewer=Exposure(p.width,1.,table)
 argv=export_arguments(p) if video_command is None else video_command
 trace=WORK/(p.name+'-ffmpeg.log')
 inputs=folio.record()
 manifest={'requested':asdict(p),'started':started,'motion':key(),
           'edit':inputs['edit'],'score':inputs['score'],'tools':inputs['tools'],
           'sound_sha256':digest(AUDIO if p.name!='proof' else PREMIX) if video_command is None else None,
           'arguments':[s.replace(str(ROOT),'.') for s in argv],
           'progress':[],'scratch':p.temporary.name}
 log(p.record,manifest)
 print(p.name,p.width,p.height,p.start,p.stop,p.preset,'CRF',p.quality,flush=True)
 start=time.perf_counter();integrations=0
 with trace.open('wb') as err:
  proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
                        stderr=err,bufsize=0,**HIDDEN)
  try:
   for i in range(p.start,p.stop):
    pixels=viewer.draw(i)
    integrations+=viewer.n
    send(proc.stdin,pixels)
    done=i+1-p.start
    if done==1 or done%120==0 or done==p.count:
     elapsed=time.perf_counter()-start
     free=guard.budget(ROOT,10)
     progress=dict(frames=done,integrations=integrations,sec=round(elapsed,3),
                   fps=round(done/max(.01,elapsed),2))
     manifest['progress'].append(progress)
     log(p.record,manifest)
     print(f"{done:4d}/{p.count}  {integrations:5d} samples  {elapsed:7.1f}s"
           f"  {progress['fps']:4.1f} fps  {free:.1f} GiB available",flush=True)
   proc.stdin.close()
   result=proc.wait()
  except BaseException:
   with __import__('contextlib').suppress(BrokenPipeError,OSError):proc.stdin.close()
   if proc.poll() is None:proc.wait()
   raise
 if result:
  raise RuntimeError(f'FFmpeg exited {result}. See {trace.name}.')
 manifest.update(finished=time_now(),sha256=digest(p.temporary),bytes=p.temporary.stat().st_size)
 log(p.record,manifest)
 print('Staged',p.temporary.name,manifest['bytes'],manifest['sha256'],flush=True)
 return manifest
def produce(p,verify_only=False,resume_audit=False):
 from verify import audit
 if verify_only:
  audit(p,p.path)
  return
 if not resume_audit:encode(p)
 manifest=json.loads(p.record.read_text(encoding='utf-8'))
 if manifest.get('sha256')!=digest(p.temporary):raise RuntimeError('No matching recovery checkpoint.')
 if manifest.get('edit')!=folio.edit_key() or digest(AUDIO if p.name!='proof' else PREMIX)!=manifest['sound_sha256']:
  raise RuntimeError('The picture or soundtrack changed since staging. Rebuild this pass.')
 result=audit(p,p.temporary)
 os.replace(p.temporary,p.path)
 manifest.update(verified=time_now(),checks=result['status'],output=p.path.name)
 log(p.record,manifest)
 print('Verified',p.path.name,p.path.stat().st_size,manifest['sha256'],flush=True)
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('stage',choices=tuple(PASSES)+('review',))
 parser.add_argument('--verify-only',action='store_true',help='Check the delivered output without encoding.')
 parser.add_argument('--resume-audit',action='store_true',help='Check and promote a completed staged output.')
 args=parser.parse_args()
 if args.stage=='review':
  if args.resume_audit:parser.error('For recovery, name either proof or preview.')
  for name in ('proof','preview'):
   guard.budget(ROOT,10)
   produce(PASSES[name],args.verify_only)
   __import__('gc').collect()
 else:produce(PASSES[args.stage],args.verify_only,args.resume_audit)
if __name__=='__main__':main()

