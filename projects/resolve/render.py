"""Deterministic 60 Hz render and shared-range native finishing.

Run from the shared job launcher. No image sequences are written. A successful
picture segment is reusable, including the contiguous opening common to both
variants. Each range starts on an independent I-frame.
"""
from paper import *
import finish,vent,cyanotype
from datetime import datetime,timezone
import argparse,subprocess as sp,hashlib,time,shutil
import json
from dataclasses import dataclass

DATA=R/'data'
FRAMES=2700
FPS=60
PROMPT_IN=477
PROMPT_OUT=855
COMMON=finish.CHANGE
LOCK=finish.LOCK
FULL=1920
PICFILES=['studio.py','vent.py','paper.py','origin.py','sheet.py','handoff.py','elevation.py',
          'ironwork.py','tips.py','cyanotype.py','shavings.py','ignition.py','fountain.py','iron.py','finish.py',
          'Kilauea-2025.csv','ref/claude.svg','ref/Figtree.ttf','render.py']
SOUND=['trailer.mp3','bing1.wav','clink1_0.wav','clink2.wav','clink3.wav','thud2.wav','thud3.wav',
       'pencil_write.flac','fire-1.wav']
IMAGES=['plates/ep05.mp4']
# Opening and soft location colour for the illustrated macro cut. Native
# camera always reads 4K. Only the defocused bed uses the proxy at both sizes.
SHORTCUTS=['plates/small/%03d.jpg'%i for i in [*range(106,199),*range(203,248)]]
PICFILES=PICFILES+IMAGES+SHORTCUTS
AUDIOFILES=['score.py','mix.py']+IMAGES+['sound/'+n for n in SOUND]
WEB_NOTE='How high? An independent application study. Simulated interface and original illustration.'
KEYS=[0,95,221,309,438,PROMPT_IN,537,616,782,PROMPT_OUT,861,967,1074,1274,1445,1541,1661,1719,1810,1911,2040,2133,2305,2419,2501,2592]
def filehash(path):
 h=hashlib.sha256()
 with path.open('rb') as fp:
  for block in iter(lambda:fp.read(2**19),b''):h.update(block)
 return h.hexdigest()
@memo(256)
def checked_hash(name,size,stamp):
 return filehash(R/name)
def fingerprint(name):
 st=(R/name).stat()
 return checked_hash(name,st.st_size,st.st_mtime_ns)
def digest(files):
 h=hashlib.sha256()
 for name in files:
  h.update(name.encode())
  h.update(fingerprint(name).encode())
 return h.hexdigest()
def info(path,video_only=False):
 args=['ffprobe','-v','error']
 if video_only:args+=['-select_streams','v:0']
 args+=['-show_streams','-show_format','-of','json',str(path)]
 return json.loads(sp.check_output(args))
def number(path):
 stream=info(path,True)['streams'][0]
 return int(stream['nb_frames'])
def write_json(path,body):
 path.write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n','utf-8')
def ff(args,log=None):
 cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','1']+list(map(str,args))
 if log is None:sp.run(cmd,check=True)
 else:
  with log.open('wb') as fp:sp.run(cmd,stdout=sp.DEVNULL,stderr=fp,check=True)
def camera_off():
 vent.camera4.reset()
 vent.camera4.cache.clear()

def exposure(f,width):
 # In units of one 60 Hz interval. Keep edits hard. The photographed insert
 # and hand-drawn splash strokes already have their own exposure.
 if f in (0,221,PROMPT_IN-1,PROMPT_IN,PROMPT_OUT-1,PROMPT_OUT,2304,2305) or f>=LOCK:return (0.,)
 if (384<=f<=445 or 476<=f<=529) and width>=1280:
  return (-.192,-.096,0.,.096,.192)
 if 1666<=f<=1750:
  if width>=1280:return (-.235,-.157,-.078,0.,.078,.157,.235)
  return (-.203,0.,.203)
 if 1449<=f<1497 or 2311<=f<=2367:
  return (-.176,0.,.176)
 if (277<=f<331 or 380<=f<=446 or 477<=f<=535 or 559<=f<600 or 786<=f<850 or
     1502<=f<=1537 or 1611<=f<1666 or 1812<=f<=1875 or 2370<=f<=2418 or 2488<=f<2553):
  return (-.187,.187)
 return (0.,)

class Page:
 def __init__(self,width,variant=0,native=False):
  self.width=width;self.height=width*9//16
  self.variant=variant;self.native=native
  self.s,self.c,self.im=canvas(width,self.height)
  self.total=np.empty(self.im.shape,np.uint16)
  self.still=None
 def sample(self,f):
  c=self.c
  c.save()
  try:finish.paint(c,f,self.width,variant=self.variant,full=self.native)
  finally:c.restore()
  return self.im
 def __call__(self,f):
  if self.still is not None and f>=LOCK:return self.still
  taps=exposure(f,self.width)
  if len(taps)==1:out=self.sample(f)
  elif len(taps)==2:
   prev=self.sample(f+taps[0]).copy()
   out=cv.addWeighted(prev,.5,self.sample(f+taps[1]),.5,0.)
  else:
   self.total[:]=self.sample(f+taps[0])
   for t in taps[1:]:np.add(self.total,self.sample(f+t),out=self.total)
   out=cv.convertScaleAbs(self.total,alpha=1/len(taps))
  if cyanotype.HIT<=f<cyanotype.END:cyanotype.press(out,f)
  if f>=LOCK:self.still=out.copy()
  return out

@dataclass(frozen=True)
class Range:
 name:str
 start:int
 end:int
 width:int
 variant:int=0
 crf:float=16.2
 preset:str='medium'
 native:bool=True
 def __post_init__(self):
  assert 0<=self.start<self.end<=FRAMES and self.width%32==0
 @property
 def path(self):return DATA/(self.name+'-picture.mp4')
 @property
 def frames(self):return self.end-self.start
 @property
 def height(self):return self.width*9//16
 @property
 def stamp(self):return DATA/(self.name+'-picture.json')
 def encode(self,force=False):
  guard.budget(R,10)
  stamp={'source':digest(PICFILES),'settings':vars(self)}
  if not force and self.path.exists() and self.stamp.exists():
   last=json.loads(self.stamp.read_text('utf-8'))
   if all(last.get(k)==v for k,v in stamp.items()) and last.get('sha256')==filehash(self.path) and number(self.path)==self.frames:
    print('Reusing checked range',self.name,self.frames,flush=True)
    return self.path
  temporary=self.path.with_name(self.name+'-working.mp4')
  page=Page(self.width,self.variant,self.native)
  log=DATA/(self.name+'-encoder.log')
  keys=sorted({self.start}|{f for f in KEYS if self.start<f<self.end})
  times=','.join('%.9f'%((f-self.start)/FPS) for f in keys)
  vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp+lanczos,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
  cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','1','-filter_threads','1',
       '-f','rawvideo','-pixel_format','bgra','-video_size',str(self.width)+'x'+str(self.height),
       '-color_range','pc','-color_primaries','bt709','-color_trc','bt709','-framerate','60','-i','pipe:0','-an','-sn','-dn','-map_metadata','-1',
       '-vf',vf,'-fps_mode','passthrough','-frames:v',str(self.frames),
       '-c:v','libx264','-threads:v','2','-preset',self.preset,'-crf',str(self.crf),
       '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p','-bf','3','-refs','4',
       '-g','120','-keyint_min','1','-force_key_frames',times,'-x264-params','open-gop=0:scenecut=34:force-cfr=1:deblock=-1,-1:colorprim=bt709:transfer=bt709:colormatrix=bt709',
       '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
       '-chroma_sample_location','left','-video_track_timescale','60000','-movie_timescale','60000',
       '-movflags','+faststart+write_colr',str(temporary)]
  then=time.monotonic()
  print('Starting',self.name,self.start,self.end,'UTC',datetime.now(timezone.utc).isoformat(),flush=True)
  with log.open('wb') as fp:
   proc=sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=fp,bufsize=2**20)
   try:
    for offset,f in enumerate(range(self.start,self.end)):
     if f==222:camera_off()
     if offset%45==0:guard.budget(R,10)
     im=page(f)
     if not im.flags.c_contiguous:im=np.ascontiguousarray(im)
     n=proc.stdin.write(memoryview(im).cast('B'))
     if n!=im.nbytes:raise OSError(f'Short frame write at {f}')
     if offset%120==0 or offset+1==self.frames:
      speed=(offset+1)/max(.001,time.monotonic()-then)
      print(self.name,'frame',f,'%.2f frames/s'%speed,'ETA %.1fs'%((self.frames-offset-1)/speed),flush=True)
    proc.stdin.close()
    if proc.wait()!=0:raise OSError('Encoder failed. See '+log.name)
   except BaseException:
    if proc.poll() is None:proc.terminate()
    proc.wait()
    print(log.read_text('utf-8',errors='replace')[-860:],flush=True)
    raise
   finally:camera_off()
  if number(temporary)!=self.frames:raise ValueError('Missing picture frames in '+temporary.name)
  temporary.replace(self.path)
  stamp['sha256']=filehash(self.path)
  stamp['duration_s']=round(self.frames/FPS,9)
  stamp['elapsed_s']=round(time.monotonic()-then,2)
  write_json(self.stamp,stamp)
  print('Finished',self.name,self.path.stat().st_size,stamp['elapsed_s'],'s',flush=True)
  return self.path

def sound(force=False):
 guard.budget(R,10)
 wave=DATA/'master.wav'
 stamp=DATA/'audio.json'
 audio_id=digest(AUDIOFILES)
 exists=stamp.exists() and wave.exists() and (R/'cues.json').exists() and (DATA/'gestures.npz').exists()
 old=json.loads(stamp.read_text('utf-8')) if exists else {}
 if force or not exists or old.get('hash')!=audio_id or old.get('wav')!=filehash(wave):
  from mix import assemble
  assemble(publish=True)
  write_json(stamp,dict(hash=audio_id,wav=filehash(wave)))
 return wave
def soundcut(a,b,force=False):
 wav=sound(force)
 dst=DATA/f'sound-{a}-{b}.m4a'
 if not force and dst.exists() and dst.stat().st_mtime>=wav.stat().st_mtime:
  try:
   meta=info(dst)['streams'][0]
   if int(meta['duration_ts'])==(b-a)*800:return dst
  except (ValueError,KeyError,sp.CalledProcessError):pass
 cut=f'atrim=start_sample={a*800}:end_sample={b*800},asetpts=PTS-STARTPTS'
 ff(['-i',wav,'-vn','-sn','-map_metadata','-1','-af',cut,'-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
     '-movie_timescale','60000','-movflags','+faststart',dst])
 return dst

def mux(ranges,dest,title,public=False,rebuild=False):
 assert ranges and all(a.end==b.start for a,b in zip(ranges,ranges[1:]))
 guard.budget(R,10)
 start,end=ranges[0].start,ranges[-1].end
 audio=soundcut(start,end,rebuild)
 tmp=DATA/(dest.stem+'-check.mp4')
 if len(ranges)==1:
  images=['-i',ranges[0].path]
 else:
  manifest=DATA/(dest.stem+'.ffconcat')
  lines=['ffconcat version 1.0']
  for part in ranges:
   if not part.path.exists():raise FileNotFoundError(part.path)
   lines+=["file '"+part.path.name+"'",'duration %.12f'%(part.frames/FPS)]
  manifest.write_text('\n'.join(lines)+'\n','ascii')
  images=['-f','concat','-safe','1','-i',manifest]
 credits=(R/('public-share.txt' if public else 'public.txt')).read_text('utf-8-sig').strip()
 out=[*images,'-i',audio,'-map','0:v:0','-map','1:a:0','-c','copy','-map_metadata','-1',
      '-metadata','title='+title,'-metadata','description='+WEB_NOTE,'-metadata','comment='+credits,
      '-video_track_timescale','60000','-movie_timescale','60000','-movflags','+faststart+write_colr',tmp]
 ff(out)
 v,a=info(tmp)['streams']
 assert int(v['nb_frames'])==end-start and abs(float(v['duration'])-(end-start)/60)<.00001
 assert both_start_zero(v,a),[(st['start_time'],st['duration']) for st in (v,a)]
 assert int(a['duration_ts'])==(end-start)*800,(a['duration_ts'],(end-start)*800)
 tmp.replace(dest)
 print('Muxed',dest.name,dest.stat().st_size,'bytes',flush=True)
def both_start_zero(video,audio):
 return int(video['start_pts'])==0 and int(audio['start_pts'])==0

TEST=Range('score-proof',1434,1878,1280,0,15.9,'veryfast',False)
CUT=Range('rough',0,FRAMES,960,0,16.3,'veryfast',False)
CLOSE=Range('solo',COMMON,FRAMES,960,1,16.3,'veryfast',False)
OPENING=Range('opening',0,PROMPT_IN,FULL,0)
LOCAL_PROMPT=Range('branded-request',PROMPT_IN,PROMPT_OUT,FULL,0)
STUDY_PROMPT=Range('neutral-request',PROMPT_IN,PROMPT_OUT,FULL,1)
COMMON_RANGE=Range('common',PROMPT_OUT,COMMON,FULL,0)
PRIVATE_RANGE=Range('local',COMMON,FRAMES,FULL,0)
PUBLIC_RANGE=Range('independent',COMMON,FRAMES,FULL,1)
def master(force=False,reuse=False,check=True):
 if not reuse:
  for part in (OPENING,LOCAL_PROMPT,STUDY_PROMPT,COMMON_RANGE,PRIVATE_RANGE,PUBLIC_RANGE):part.encode(force)
 mux([OPENING,LOCAL_PROMPT,COMMON_RANGE,PRIVATE_RANGE],R/'final.mp4','How High? · Claude custom visuals · Independent application study')
 mux([OPENING,STUDY_PROMPT,COMMON_RANGE,PUBLIC_RANGE],R/'public-share.mp4','How High? · Kīlauea · Independent application study',public=True)
 if check:
  import verify
  verify.all_masters()

def short(part,dest,title,force=False):
 part.encode(force)
 mux([part],R/dest,title,part.variant==1)

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('stage',choices=['proof','preview','master','remux','audio','closing'])
 p.add_argument('--force',action='store_true',help='Rebuild that stage even if the source signature matches.')
 p.add_argument('--quick',action='store_true',help='Mux only. Run verify.py separately afterward.')
 args=p.parse_args()
 if args.stage=='audio':sound(args.force)
 if args.stage=='proof':short(TEST,'proof.mp4','How High? · Structural lettering study',args.force)
 if args.stage=='preview':short(CUT,'preview.mp4','How High? · Independent application study preview',args.force)
 if args.stage in ('closing','preview'):short(CLOSE,'review/public-close.mp4','How High? · Closing study',args.force)
 if args.stage in ('master','remux'):master(args.force,args.stage=='remux',not args.quick)


