"""Frame-accurate picture and sound delivery. Always use projects/queue_run.py.

A checkpoint contains H.264 elementary content in a silent one-track MP4 and a
manifest for a half-open frame range. The manifests include all rendering code
and the actual prepared ink and font files. Changed motion invalidates affected
output, while a revision to the music or its credits only needs a new mux.
"""
import bench as b
from pathlib import Path
from dataclasses import dataclass
import argparse, hashlib, json, os, sys, time, subprocess, threading
from functools import lru_cache
import numpy as np
from cut import Sensor, schedule
import mastering

TITLE='One file in Affinity'
UNIT=1000
SCALE=UNIT*b.FPS
TAG=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
FILTER=('scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_inp,'
        'format=yuv420p,setsar=1,'
        'setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
BASE=['ffmpeg','-hide_banner','-nostdin','-v','error','-y','-threads','1','-filter_threads','1']
CUTS=(0,294,534,747,915,1134,1269,1497,1704,1968,2217,2511,2592,2700)
# All chapter durations are whole milliseconds and whole frame counts. The
# edit list only needs to remove the normal initial AAC encoder delay.
assert all(q%3==0 for q in CUTS)
PROOF=(1497,1785,1854,1977)
assert all(q%3==0 for q in PROOF)
STARTS=(0,PROOF[0])
PROBES={
 144:(1010,129,'ink'), 280:(312,211,'page'),398:(564,136,'Vector'),
 628:(1082,974,'caption'),837:(46,98,'paper'),1125:(721,61,'curve poster'),
 1512:(341,934,'request'),1621:(203,144,'selection'),1756:(311,896,'cream'),
 1972:(137,956,'result'),2333:(1602,83,'press'),
 2592:(235,148,'field'),2674:(1422,852,'field')}
DRIVERS=('bench banks binding coda composition controls cut dotgain edits exchange film headlines '
         'impression inkshade inlet journal last leaves measure plate pressflow request retouch selective stock system_frame tangent water wind').split()

@dataclass(frozen=True)
class Delivery:
 name:str
 path:str
 width:int
 cuts:tuple
 crf:float=18.45
 variant:str='A'
 preset:str='fast'
 shutter:str='film'
 @property
 def height(self):return self.width*9//16
 @property
 def first(self):return self.cuts[0]
 @property
 def last(self):return self.cuts[-1]
 @property
 def count(self):return self.last-self.first
 @property
 def folder(self):return b.path('cache/renders')/('proof'if self.cuts==PROOF else self.name)
 def prepare(self):self.folder.mkdir(parents=True,exist_ok=True)
 @property
 def prefix(self):return 'tests/'+self.name
 @property
 def output(self):return b.path(self.path)
 def chapters(self):
  return tuple(Chapter(self,a,z) for a,z in zip(self.cuts,self.cuts[1:]))
 def items(self):return {**vars(self),'height':self.height,'count':self.count}

DELIVERIES={
 'test-a':Delivery('test-a','proof/pull-a.mp4',1280,PROOF,18.15,'A','veryfast'),
 'test-b':Delivery('test-b','proof/pull-b.mp4',1280,PROOF,18.15,'B','veryfast'),
 'preview':Delivery('preview','preview.mp4',960,CUTS,17.4,'A','veryfast'),
 'native':Delivery('native','final.mp4',1920,CUTS,18.3,'A','fast')}

@lru_cache(1)
def press_quality():
 # Optically difficult passages can be given an extra quality pass without
 # touching any other chapters. The command is part of each checkpoint key.
 filename=b.path('chapter_quality.json')
 if not filename.exists():return {}
 spec=b.read(filename)
 assert isinstance(spec,dict)
 values={int(k):float(v)for k,v in spec.items()}
 assert len(values)==len(spec)
 assert all(k in CUTS[:-1]and 12<=v<=25 for k,v in values.items())
 return values

@lru_cache(1)
def inputs():
 files=[b.P/(name+'.py')for name in DRIVERS]
 files.extend([b.SKILL/'lettering.py',b.SKILL/'kinetic.py'])
 files.extend(b.path('assets').glob('*.ttf'))
 files.extend(b.path('cache').glob('*.png'))
 key=hashlib.sha256()
 for f in sorted(files):
  key.update(f.name.encode())
  with f.open('rb') as q:key.update(hashlib.file_digest(q,'sha256').digest())
 key.update(b.pipe(['ffmpeg','-version']).splitlines()[0])
 key.update(sys.version.encode())
 return key.hexdigest()

def probe(file):
 js=b.pipe(['ffprobe','-v','error','-show_format','-show_streams',
           '-show_data_hash','sha256','-of','json',file])
 return json.loads(js)
def video_stats(file,d,num):
 data=probe(file)
 v=next(x for x in data['streams']if x['codec_type']=='video')
 slots=dict(codec_name='h264',profile='High',width=d.width,height=d.height,pix_fmt='yuv420p',
      sample_aspect_ratio='1:1',field_order='progressive',r_frame_rate='60/1',avg_frame_rate='60/1',
      time_base='1/'+str(SCALE),start_pts=0,duration_ts=UNIT*num,nb_frames=str(num),
      color_range='tv',color_primaries='bt709',color_space='bt709',color_transfer='bt709')
 for k,x in slots.items():assert v.get(k)==x,(str(file),k,v.get(k),x)
 assert v.get('extradata_hash','').startswith('SHA256:')
 return dict(extradata=v['extradata_hash'],bitrate=int(v.get('bit_rate',0)),
             first=int(v['start_pts']),clock=v['time_base'],count=int(v['nb_frames']),
             width=v['width'],height=v['height'],profile=v['profile'],level=v['level'])

def capture_colors(frame,img,width):
 x,y,n=PROBES[frame]
 col=round(x*width/1920)
 row=round(y*width/1920)
 g=img[row-2:row+3,col-2:col+3,2::-1].astype(np.int16)
 m=np.mean(g,axis=(0,1))
 return dict(frame=frame,x=col,y=row,name=n,value=np.round(m,3).tolist(),
             spread=np.round(np.std(g,axis=(0,1)),4).tolist())

@dataclass(frozen=True)
class Chapter:
 d:Delivery
 a:int
 z:int
 @property
 def variant(self):
  # Only the second chapter differs. Both study reels must have identical
  # picture packets before and after the two passes on the same score.
  if self.d.cuts==PROOF and (self.a,self.z)!=PROOF[1:3]:return 'A'
  return self.d.variant
 @property
 def slug(self):
  change='_direct'if self.variant=='B'else''
  return f'part_{self.a:04d}_{self.z:04d}{change}'
 @property
 def path(self):return self.d.folder/(self.slug+'.mp4')
 @property
 def manifest(self):return self.d.folder/(self.slug+'.json')
 @property
 def temp(self):return self.d.folder/'stage.working.mp4'
 @property
 def quality(self):
  if self.d.name!='native':return self.d.crf
  return press_quality().get(self.a,self.d.crf)
 def command(self):
  d=self.d
  params=('threads=3:lookahead-threads=1:open-gop=0:bframes=3:b-adapt=1:ref=3:'
          'keyint=120:min-keyint=24:scenecut=38:rc-lookahead=24:aq-mode=2:aq-strength=0.87:'
          'repeat-headers=0:force-cfr=1')
  if self.a==2592 and self.z==2700:
   # Render every frame, with an especially accurate first reference.
   # Leave identical predictions alone for the remainder of this GOP.
   # The final decode compares all three planes over all 108 positions.
   params+=':zones=0,0,q=6/1,107,q=32'
  return [*BASE,'-f','rawvideo','-framerate','60','-pixel_format','bgra','-video_size',f'{d.width}x{d.height}',
          '-i','pipe:0','-an','-sn','-map_metadata','-1','-vf',FILTER,
          '-c:v','libx264','-preset',d.preset,'-crf',str(self.quality),'-x264-params',params,
          '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p','-fps_mode:v','passthrough',
          '-threads:v','3','-video_track_timescale',str(SCALE),*TAG,'-movflags','+write_colr',str(self.temp)]
 def identity(self):
  key=hashlib.sha256()
  key.update(inputs().encode())
  params={k:v for k,v in self.d.items().items()if k not in ('path','name')}
  params['variant']=self.variant
  key.update(json.dumps([self.a,self.z,params,self.command()[:-1]],sort_keys=True).encode())
  return key.hexdigest()
 def result(self):
  if not (self.path.exists() and self.manifest.exists()):return None
  try:r=b.read(self.manifest)
  except (ValueError,OSError):return None
  if r['checksum']!=self.identity()or r['bytes']!=self.path.stat().st_size:return None
  if r['file']!=b.sha(self.path):return None
  return r

 def build(self,sensor):
  b.budget()
  started=time.perf_counter()
  d=self.d
  print(b.utc(),d.name,'frames',self.a,self.z-1,flush=True)
  prior=sensor.num
  marks=[]
  flat_signature=None
  log=d.folder/'encoder.log'
  with log.open('wb')as err:
   proc=subprocess.Popen(self.command(),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,
                         bufsize=1024*1024,creationflags=b.CREATION_FLAGS)
   try:
    for f in range(self.a,self.z):
     if f%45==0:b.budget()
     image=sensor.still(f,self.variant)
     if f>=2592:
      if flat_signature is None:flat_signature=image.copy()
      elif not np.array_equal(flat_signature,image):raise ValueError(('Moving title',f))
     if f in PROBES:marks.append(capture_colors(f,image,d.width))
     if f%120==0 or f in (self.a,self.z-1):
      if int(image[...,3].min())!=255:raise RuntimeError(('Transparent RGB frame',f))
     proc.stdin.write(memoryview(image).cast('B'))
     if (f-self.a+1)%90==0:
      rate=(f-self.a+1)/max(1e-6,time.perf_counter()-started)
      print(b.utc(),f'frame {f} at {rate:.2f} fps',flush=True)
    proc.stdin.close()
    code=proc.wait(timeout=180)
   except BaseException as e:
    if proc.poll() is None:proc.kill()
    proc.wait(timeout=60)
    if log.exists():print(log.read_text(encoding='utf8',errors='replace')[-1600:],file=sys.stderr)
    raise
  if code:
   raise RuntimeError(log.read_text(encoding='utf8',errors='replace')[-1600:])
  info=video_stats(self.temp,d,self.z-self.a)
  digest=b.sha(self.temp)
  self.temp.replace(self.path)
  elapsed=time.perf_counter()-started
  state=dict(checksum=self.identity(),inputs=inputs(),file=digest,bytes=self.path.stat().st_size,
             duration=round(elapsed,4),fps=round((self.z-self.a)/elapsed,4),
             t0=self.a,t1=self.z,crf=self.quality,samples=sensor.num-prior,probe=info,colors=marks,ended=b.utc())
  b.write(self.manifest,state)
  print('checkpoint',self.slug,round(state['bytes']/1048576,2),'MiB',
        f"{state['fps']:.2f} fps",flush=True)
  return state

def title_text(d):
 src=b.path('public.txt')
 if src.is_file():return src.read_text('utf8').strip()
 if d.name=='native':raise FileNotFoundError('Final credits are required for the native movie.')
 return 'Independent concept study. Original page and illustrated controls. Private review copy.'

def mux(d,results):
 chapters=d.chapters()
 assert len(chapters)==len(results)
 # A single bit-identical AVC parameter set at all scene boundaries.
 assert len({r['probe']['extradata']for r in results})==1,'Different H.264 headers'
 manifest=d.folder/'parts.ffconcat'
 rows=['ffconcat version 1.0']
 for ch in chapters:
  rows.append('file '+ch.path.name)
  rows.append('duration '+format((ch.z-ch.a)/60,'.6f'))
 manifest.write_text('\n'.join(rows)+'\n',encoding='ascii')
 out=d.folder/'mux.working.mp4'
 opts=[]
 if d.first:opts.extend(['-ss',f'{d.first/b.FPS:.6f}'])
 opts.extend(['-t',f'{d.count/b.FPS:.6f}'])
 args=[*BASE,'-f','concat','-safe','1','-auto_convert','0','-i',manifest,*opts,
       '-i',b.path('private/score.wav'),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
       '-c:v','copy',*mastering.AAC,'-video_track_timescale',str(SCALE),*TAG,
       '-use_editlist','1','-movflags','+faststart+write_colr',
       '-metadata','title='+TITLE,'-metadata','comment='+title_text(d),out]
 b.pipe(args)
 stat=video_stats(out,d,d.count)
 audio=next(x for x in probe(out)['streams']if x['codec_type']=='audio')
 assert audio['start_pts']==0 and audio['time_base']=='1/48000'
 assert audio['duration_ts']==d.count*b.SPF, audio['duration_ts']
 key=b.sha(out)
 out.replace(d.output)
 info=dict(delivery=d.items(),checksum=key,bytes=d.output.stat().st_size,
           seconds=d.count/b.FPS,created=b.utc(),video=stat,
           frames=sum(q['probe']['count']for q in results),
           samples=sum(q['samples']for q in results),
           colors=[m for q in results for m in q['colors']],
           chapters=[dict(a=q['t0'],end=q['t1'],file=q['file'],size=q['bytes'],
                          crf=q['crf'],seconds=q['duration'])for q in results])
 b.write(d.prefix+'-delivery.json',info)
 print(d.path,info['bytes'],key,'duration',info['seconds'],'s',flush=True)
 return info

def make(name,first=None,last=None,only_mux=False):
 d=DELIVERIES[name]
 d.prepare()
 camera=Sensor(d.width,style=d.shutter)
 results=[]
 for ch in d.chapters():
  b.budget()
  item=ch.result()
  if item is None:
   if only_mux:raise RuntimeError(f'{ch.slug} cannot be reused. Rebuild the picture.')
   if first is not None and ch.a<first:continue
   if last is not None and ch.a>=last:continue
   item=ch.build(camera)
  else:print(ch.slug,'reusing verified checkpoint',flush=True)
  results.append(item)
 if len(results)==len(d.chapters()):return mux(d,results)
 print('Partial checkpoints only',len(results),'of',len(d.chapters()),flush=True)
 return None
def cli():
 assert os.getenv('CINETIC_JOB_CAPPED'),'Use projects/queue_run.py'
 p=argparse.ArgumentParser()
 p.add_argument('stage',choices=['proof',*DELIVERIES])
 p.add_argument('--first',type=int)
 p.add_argument('--until',type=int)
 p.add_argument('--mux',action='store_true')
 a=p.parse_args()
 jobs=['test-a','test-b']if a.stage=='proof'else[a.stage]
 for name in jobs:make(name,a.first,a.until,a.mux)
if __name__=='__main__':cli()
