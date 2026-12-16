"""CFR picture pipeline for Track it once. Run only through projects/queue_run.py after design lock.

A single bounded render job. Two CPU rasterizers feed one encoder through four small slots.
Chapter boundaries coincide with full frames and even multiples of one millisecond.
"""
from obtain import proj,guard
from pathlib import Path
from dataclasses import dataclass
from contextlib import contextmanager,ExitStack
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import shared_memory,get_context
from collections import deque
import os,json,sys,hashlib,time,math,atexit,subprocess as sp,psutil

FPS=60
N=2700
AUDIO=proj/'output'/'score.m4a'
RATE=60000
BEATS=(0,261,651,948,1194,1518,1644,1944,2166,2451,2586,2700)
VIDEO_SOURCES=('ink','plates','opening','product','triage','material','foil','merge','chart','cycle','branch',
 'link','rules','shards','commit','intercom','hinge','news','reply','illumination','exposure')
DRAW_PROCESSES=2
SLOTS=4
SCALE='scale=w=iw:h=ih:in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
FILTER=SCALE+',format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
COLOR=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-chroma_sample_location','left']
ENC=['ffmpeg','-hide_banner','-nostdin','-v','warning','-nostats','-y','-threads','1','-filter_threads','1']
X264='colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=120:min-keyint=16:scenecut=35:bframes=2:ref=3:rc-lookahead=18:aq-mode=3:aq-strength=0.82'
MOV=['-video_track_timescale',str(RATE),'-movflags','+faststart+write_colr']
TITLE='Linear — Track it once'
PIXEL='bgra'
@dataclass(frozen=True)
class Cut:
 name:str
 file:str
 width:int
 start:int
 stop:int
 crf:float
 preset:str
 @property
 def height(self):return self.width*9//16
 @property
 def area(self):return self.width*self.height
 @property
 def dest(self):return proj/self.file
 @property
 def folder(self):return proj/'output'/('frames-'+str(self.width))
 @property
 def chapters(self):
  return [(a,b) for a,b in zip(BEATS,BEATS[1:]) if self.start<=a and b<=self.stop]
 def segment(self,lo,hi):return self.folder/f'f{lo:04d}-{hi:04d}.mp4'
 @property
 def count(self):return self.stop-self.start
 @property
 def duration(self):return self.count/FPS

CUTS={
 'proof':Cut('proof','proof/contacts.mp4',960,1518,2451,14.4,'fast'),
 'preview':Cut('preview','proof/preview.mp4',960,0,N,14.4,'fast'),
 'master':Cut('master','final.mp4',1920,0,N,13.2,'fast')}

def video_args(c,lo,hi):
 if c.width%32 or c.height%2:raise ValueError((c.width,c.height))
 return [*ENC,'-f','rawvideo','-pixel_format',PIXEL,'-framerate',str(FPS),'-video_size',f'{c.width}x{c.height}',
  '-i','pipe:0','-an','-map','0:v:0','-map_metadata','-1','-vf',FILTER,
  '-fps_mode:v','passthrough','-pix_fmt','yuv420p','-codec:v','libx264','-preset',c.preset,
  '-profile:v','high','-level:v','4.2','-crf',str(c.crf),'-x264-params',X264,'-threads:v','2',
  *COLOR,*MOV]
def digest(p):
 q=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1<<20),b''):q.update(block)
 return q.hexdigest()
def jsonfile(p,doc):
 p.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def version(c,base=False):
 key=hashlib.sha256()
 key.update(json.dumps(video_args(c,0,1)).encode('utf-8'))
 key.update(sp.check_output(['ffmpeg','-version']).splitlines()[0])
 paths=[proj/'src'/(n+'.py') for n in VIDEO_SOURCES]
 paths.extend([proj/'assets'/'Inter.ttf',proj/'assets'/'PlexMono-Regular.ttf',proj/'assets'/'wordmark-light.svg',
  proj.parent.parent/'cinetic-studio'/'scripts'/'lettering.py'])
 # The comparison is drawn exclusively between f341 and f496. Keep every other chapter on
 # the unmodified source fingerprint so its signed first-edition bitstream can be reused.
 if not base and c.start<496 and c.stop>342:
  paths.extend([proj/'src'/'duet.py',proj/'src'/'choice.py'])
 for p in paths:key.update(bytes.fromhex(digest(p)))
 return key.hexdigest()
def probe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_data_hash','sha256','-of','json',str(path)]))
def exact(path,c,frames):
 doc=probe(path);v=doc['streams'][0]
 expect={'width':c.width,'height':c.height,'codec_name':'h264','profile':'High','level':42,
  'field_order':'progressive','r_frame_rate':'60/1','avg_frame_rate':'60/1','sample_aspect_ratio':'1:1',
  'nb_frames':str(frames),'time_base':f'1/{RATE}','duration_ts':frames*(RATE//FPS),'start_pts':0,
  'color_space':'bt709','color_primaries':'bt709','color_transfer':'bt709','color_range':'tv',
  'pix_fmt':'yuv420p'}
 bad={slot:(want,v.get(slot)) for slot,want in expect.items() if v.get(slot)!=want}
 if bad:raise ValueError((path.name,bad))
 if not v.get('extradata_hash'):raise ValueError('H.264 parameter-set fingerprint missing')
 return v
def cache_valid(path,c,lo,hi,key):
 note=path.with_suffix('.json')
 if not (note.exists() and path.exists()):return False
 try:
  meta=json.loads(note.read_text(encoding='utf-8'))
  return meta['revision']==key and meta['frames']==[lo,hi] and meta['sha256']==digest(path)
 except (ValueError,KeyError,OSError):return False

# The workers live in the parent ticket and inherit the CPU limit. They never create files.
def _start(name,width):
 global _pool,_width,_bytes,_photograph,_plate
 from duet import frame
 _pool=shared_memory.SharedMemory(name=name)
 _width=width
 _bytes=width*(width*9//16)*4
 _photograph=frame
 _plate=None
 atexit.register(_pool.close)
def _draw(f,slot):
 global _plate
 if f>=2586 and _plate is not None:pixels=_plate
 else:
  pixels=_photograph(f,_width)
  if f>=2586:_plate=pixels
 if not pixels.flags.c_contiguous or pixels.nbytes!=_bytes:raise RuntimeError('Frame layout')
 if int(pixels[::97,::89,3].min())!=255:raise RuntimeError(f'Uncovered image at {f}')
 i=slot*_bytes
 _pool.buf[i:i+_bytes]=memoryview(pixels).cast('B')
 return f,slot

class Rasters:
 def __init__(self,width):
  self.width=width
  self.bytes=width*(width*9//16)*4
 def __enter__(self):
  self.mem=shared_memory.SharedMemory(create=True,size=SLOTS*self.bytes)
  try:
   self.workers=ProcessPoolExecutor(max_workers=DRAW_PROCESSES,mp_context=get_context('spawn'),
    initializer=_start,initargs=(self.mem.name,self.width))
  except BaseException:
   self.mem.close();self.mem.unlink();raise
  return self
 def __exit__(self,kind,value,traceback):
  self.workers.shutdown(wait=True,cancel_futures=True)
  self.mem.close();self.mem.unlink()
 def pipe(self,file,lo,hi):
  watch=time.monotonic();last=watch;shown=lo
  handle=psutil.Process()
  pending=deque(self.workers.submit(_draw,j,(j-lo)%SLOTS) for j in range(lo,min(lo+SLOTS,hi)))
  for k in range(lo,hi):
   f,slot=pending.popleft().result()
   if f!=k:raise RuntimeError((f,k))
   if (k-lo)%45==0:guard.budget(proj,10)
   ready=time.monotonic()
   if k==lo or ready-last>=12.:
    elapsed=max(.00001,ready-watch)
    memory=handle.memory_info().rss
    for p in handle.children(recursive=True):
     try:memory+=p.memory_info().rss
     except psutil.Error:pass
    print(f'{k:04d} / {hi:04d}   {elapsed:6.1f}s   {(k-lo)/elapsed:5.1f} fps   {memory/(1<<20):.0f} MiB',flush=True)
    last=ready;shown=k
   offset=slot*self.bytes
   with self.mem.buf[offset:offset+self.bytes] as data:
    n=file.write(data)
    if n!=self.bytes:raise OSError((n,self.bytes))
   if f+SLOTS<hi:pending.append(self.workers.submit(_draw,f+SLOTS,slot))

def encode(c,lo,hi,rasters,key):
 path=c.segment(lo,hi)
 if cache_valid(path,c,lo,hi,key):
  print('verified cache',path.name,flush=True)
  return path
 print('raster',path.name,flush=True)
 start=time.monotonic()
 tmp=c.folder/(path.stem+'.pending.mp4')
 log=path.with_suffix('.log')
 args=video_args(c,lo,hi)+[str(tmp)]
 with log.open('wb') as err:
  job=sp.Popen(args,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=err,bufsize=2**20)
  try:
   rasters.pipe(job.stdin,lo,hi)
   job.stdin.close()
   result=job.wait()
  except BaseException as ex:
   if job.poll() is None:job.terminate()
   job.wait()
   if isinstance(ex,BrokenPipeError):
    print(log.read_text(encoding='utf-8',errors='replace')[-1300:],flush=True)
   raise
 warnings=log.read_text(encoding='utf-8',errors='replace').strip()
 if warnings:print(warnings[:800],flush=True)
 if result:raise RuntimeError(('encode',path.name,result))
 if 'Error parsing' in warnings:raise ValueError(warnings)
 v=exact(tmp,c,hi-lo)
 tmp.replace(path)
 span=time.monotonic()-start
 jsonfile(path.with_suffix('.json'),dict(revision=key,frames=[lo,hi],sha256=digest(path),
  avcc=v['extradata_hash'],seconds=round(span,3),bytes=path.stat().st_size))
 print('encoded',path.name,f'{span:.2f}s  {(hi-lo)/span:.2f} fps  {path.stat().st_size/2**20:.2f} MiB',flush=True)
 return path
def sound_args(c):
 if c.start==0 and c.stop==N:return ['-codec:a','copy']
 filt=f'atrim=start_sample={c.start*800}:end_sample={c.stop*800},asetpts=PTS-STARTPTS'
 return ['-af',filt,'-codec:a','aac','-b:a','256k','-ac','2','-ar','48000']
def strict(path):
 cmd=['ffmpeg','-hide_banner','-nostdin','-threads','2','-filter_threads','1','-xerror','-err_detect','explode',
  '-loglevel','error','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-']
 sp.run(cmd,check=True)
def join(c,paths):
 print('checking H.264 configuration',flush=True)
 hashes=set()
 text=['ffconcat version 1.0']
 if len(paths)!=len(c.chapters):raise RuntimeError('Chapter count')
 for (lo,hi),path in zip(c.chapters,paths):
  stream=exact(path,c,hi-lo)
  hashes.add(stream['extradata_hash'])
  text.extend([f'file {path.name}',f'duration {(hi-lo)/FPS:.6f}'])
 if len(hashes)!=1:raise RuntimeError(('configuration mismatch',hashes))
 print('uniform',next(iter(hashes)),flush=True)
 track=c.folder/(c.name+'.ffconcat')
 track.write_text('\n'.join(text)+'\n',encoding='ascii')
 comment=(proj/'public.txt').read_text(encoding='utf-8-sig').strip()
 temp=proj/'output'/(c.name+'.pending.mp4')
 cmd=[*ENC,'-f','concat','-safe','1','-auto_convert','0','-i',str(track),'-i',str(AUDIO),
  '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-codec:v','copy',
  *sound_args(c),'-metadata','title='+TITLE,'-metadata','comment='+comment,*MOV,str(temp)]
 sp.run(cmd,check=True)
 exact(temp,c,c.count)
 doc=probe(temp)
 video,audio=doc['streams']
 if int(audio['start_pts'])!=0 or int(audio['duration_ts'])!=c.count*800:raise ValueError(('audio timing',audio))
 if abs(float(doc['format']['duration'])-c.duration)>.000001:raise ValueError('Container timing')
 if doc['format']['tags']['comment'].strip()!=comment:raise ValueError('Credit mismatch')
 print('strict decode',c.name,flush=True)
 strict(temp)
 temp.replace(c.dest)
 recap={'name':c.dest.name,'bytes':c.dest.stat().st_size,'sha256':digest(c.dest),'frames':c.count,
  'seconds':c.duration,'strict_decode':'pass','avcc':next(iter(hashes)),'chapters':c.chapters,'score_sha256':digest(AUDIO)}
 print(json.dumps(recap,ensure_ascii=True),flush=True)
 jsonfile(proj/'output'/(c.name+'-delivery.json'),recap)
 return recap
def plan(c):
 assert sum(b-a for a,b in c.chapters)==c.count and c.start%3==0 and c.stop%3==0
 if not AUDIO.exists():raise FileNotFoundError('Prepare output/score.m4a')
 key=version(c)
 print(c.name,c.width,c.height,c.start,c.stop,c.chapters,key,flush=True)
 return key
def run(c):
 guard.budget(proj,10)
 key=plan(c)
 unchanged=version(c,base=True)
 c.folder.mkdir(parents=True,exist_ok=True)
 paths=[]
 with Rasters(c.width) as pool:
  for lo,hi in c.chapters:
   guard.budget(proj,10)
   revision=key if lo<496 and hi>342 else unchanged
   paths.append(encode(c,lo,hi,pool,revision))
 guard.budget(proj,10)
 return join(c,paths)
if __name__=='__main__':
 guard.budget(proj,10)
 action=sys.argv[1] if len(sys.argv)>1 else 'plan'
 if action=='plan':
  for cut in CUTS.values():plan(cut)
  print('Master settings',video_args(CUTS['master'],0,261))
 else:run(CUTS[action])
