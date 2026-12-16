"""The offline, resumable export. Run only as the child of projects/queue_run.py."""
from pathlib import Path
import sys,os,time,json,subprocess,hashlib,datetime
from dataclasses import dataclass,asdict
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import psutil
from sensor import Sensor,profile,HARD
from listening import DIR,RATE,FRAME,put,pick
CACHE=ROOT/'encodes'
EVIDENCE=ROOT/'evidence'
PUBLIC=ROOT/'public.txt'
TITLE='Huekin | Keep your pink'
# All pictures originate on an RGB raster at this exact output size. Conversion
# to legal 8-bit 4:2:0 Rec.709 occurs once in this explicit output filter.
CONVERT=('scale=w=iw:h=ih:in_range=pc:out_range=tv:out_color_matrix=bt709:'
 'flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,'
 'format=yuv420p,setsar=1,'
 'setparams=field_mode=prog:range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
TAG=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
SCALE=['-video_track_timescale','60000','-movie_timescale','60000','-use_editlist','1']
FF=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','1','-filter_threads','1']
@dataclass(frozen=True)
class Format:
 name:str
 width:int
 shutter:int
 preset:str
 crf:float
 ceiling:int
 cuts:tuple
 @property
 def height(self):return self.width*9//16
 @property
 def count(self):return self.cuts[-1]-self.cuts[0]
 @property
 def first(self):return self.cuts[0]
 @property
 def output(self):return ROOT/(self.name+'.mp4')
 @property
 def folder(self):return CACHE/self.name
 @property
 def ranges(self):return list(zip(self.cuts,self.cuts[1:]))
 @property
 def full(self):return self.count==2700 and self.first==0

FORMATS={
 'proof':Format('proof',1280,2,'fast',15.0,9050,(896,1440)),
 'arrow':Format('arrow',1280,2,'fast',15.0,9050,(1856,2272)),
 'preview':Format('preview',960,1,'faster',16.25,6750,(0,988,1724,2409,2700)),
 'final':Format('final',1920,2,'medium',13.5,13800,(0,466,988,1355,1724,2049,2409,2603,2700))}

def in_gate():
 # The Windows .venv redirector is an extra Python process between the
 # actual interpreter and the job supervisor.
 for parent in psutil.Process().parents()[:3]:
  if parent.name().lower() not in ('python.exe','python','python3','pythonw.exe'):break
  for j,q in enumerate(parent.cmdline()[:-1]):
   if Path(q).name=='queue_run.py':
    return Path(q).resolve()==ROOT.parent/'queue_run.py' and parent.cmdline()[j+1]=='huekin'
 return False
def now():
 return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def identify(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(2*1024*1024),b''):h.update(block)
 return h.hexdigest()
def decode_json(cmd):
 return json.loads(subprocess.check_output([str(x) for x in cmd]).decode('utf8'))
def probe(path):
 return decode_json(['ffprobe','-v','error','-show_format','-show_streams','-show_data_hash','SHA256','-of','json',path])
def packet_info(path,selector='v:0'):
 cmd=['ffprobe','-v','error','-select_streams',selector,'-show_entries','packet=pts,dts,duration,flags,size','-of','json',path]
 return decode_json(cmd)['packets']
def movie_shape(path):
 return next(a for a in probe(path)['streams'] if a['codec_type']=='video')
def shape_check(path,fmt,count,packets=True):
 v=movie_shape(path)
 needed={'codec_name':'h264','profile':'High','level':42,'width':fmt.width,'height':fmt.height,
  'sample_aspect_ratio':'1:1','pix_fmt':'yuv420p','color_range':'tv','color_space':'bt709',
  'color_transfer':'bt709','color_primaries':'bt709','field_order':'progressive',
  'r_frame_rate':'60/1','avg_frame_rate':'60/1','time_base':'1/60000','start_pts':0,
  'duration_ts':count*1000,'nb_frames':str(count)}
 for k,t in needed.items():
  if v.get(k)!=t:raise ValueError((path.name,k,v.get(k),'expected',t))
 if packets:
  p=packet_info(path)
  assert len(p)==count and 'K' in p[0]['flags']
  assert sorted(a['pts'] for a in p)==list(range(0,count*1000,1000))
  assert all(a['duration']==1000 and a['dts']==p[0]['dts']+i*1000 for i,a in enumerate(p))
 assert v.get('extradata_hash')
 return v['extradata_hash']

def sources(fmt):
 # Reuse completed chapters only when their inputs and binary parameters agree.
 files='palette typecase identity hinge shows first rose join inspector bond collapse hold lifter printshop cuts inverse uses places transfers single delivery seal picture sensor build'.split()
 key={tag+'.py':identify(ROOT/(tag+'.py')) for tag in files}
 key['instrument']=identify(ROOT/'source'/'instrumentsans.ttf')
 key['shaper']=identify(ROOT.parents[1]/'cinetic-studio'/'scripts'/'lettering.py')
 key['target']=asdict(fmt)
 key['encoder']=subprocess.check_output(['ffmpeg','-version']).decode(errors='ignore').splitlines()[0]
 return hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()
def arguments(fmt,n,path,lock=False):
 cmd=FF+['-f','rawvideo','-pixel_format','bgra','-video_size',f'{fmt.width}x{fmt.height}',
  '-framerate','60','-i','pipe:0','-an','-sn','-frames:v',str(n),'-map_metadata','-1',
  '-vf',CONVERT,'-c:v','libx264','-preset',fmt.preset,'-crf',str(fmt.crf),
  '-profile:v','high','-level:v','4.2','-g','120','-keyint_min','15','-bf','3',
  '-maxrate',str(fmt.ceiling)+'k','-bufsize',str(round(fmt.ceiling*1.22))+'k',
  '-threads:v','2','-x264-params','lookahead-threads=1:open-gop=0:scenecut=40:aud=1',
  '-fps_mode:v','passthrough','-pix_fmt','yuv420p',*TAG,*SCALE,
  '-metadata','title='+TITLE,'-metadata:s:v:0','handler_name=Huekin picture',str(path)]
 if lock:
  # On a completely static signature, normal predictive encoding still
  # leaves changing edge pixels. Constant-quantizer IDR pictures keep all
  # decoded samples identical. Same parameter sets and timing throughout.
  j=cmd.index('-crf')
  cmd[j:j+2]=['-qp','13']
  cmd[cmd.index('-x264-params')+1]+=':scenecut=0'
  cmd[-1:-1]=['-force_key_frames','expr:gte(t,0)','-forced-idr','1']
 return cmd
def encode(fmt,a,b,key):
 stem=f'{a:04d}-{b-1:04d}'
 path=fmt.folder/(stem+'.mp4')
 record=path.with_suffix('.json')
 if path.exists() and record.exists():
  row=pick(record)
  if row.get('fingerprint')==key and row.get('sha256')==identify(path):
   shape_check(path,fmt,b-a)
   print('Keeping',stem,flush=True)
   return row
 temp=fmt.folder/(stem+'-work.mp4')
 log=fmt.folder/(stem+'.log')
 eye=Sensor(fmt.width,fmt.shutter)
 started=now();begin=time.monotonic()
 print('Encoding',fmt.name,stem,started,flush=True)
 with log.open('wb') as err:
  locked=fmt.name=='final' and a==2603 and b==2700
  process=subprocess.Popen(arguments(fmt,b-a,temp,locked),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,bufsize=1<<20)
  try:
   for f in range(a,b):
    if (f-a)%120==0:
     guard.budget(ROOT,10)
     if f>a:print(f'  to {f-1}, {(f-a)/max(.001,time.monotonic()-begin):.2f} fps',flush=True)
    pixels=eye.read(f,opaque=f in HARD or f==b-1 or (f-a)%43==0)
    assert pixels.flags.c_contiguous
    assert pixels[::12,::12,3].min()==255
    written=process.stdin.write(memoryview(pixels))
    if written!=pixels.nbytes:raise OSError(f'Incomplete pipe at {f}')
   process.stdin.close()
   if process.wait()!=0:raise OSError(f'Encoding {stem} failed')
  except BaseException:
   if process.poll() is None:process.terminate()
   process.wait()
   err.flush()
   print(log.read_text(encoding='utf8',errors='replace')[-1900:],flush=True)
   raise
 elapsed=time.monotonic()-begin
 data=shape_check(temp,fmt,b-a)
 row={'file':path.name,'from':a,'until':b,'fingerprint':key,'codec_parameters':data,
   'sha256':identify(temp),'bytes':temp.stat().st_size,'started':started,'ended':now(),
   'evaluations':eye.evaluations,'seconds':round(elapsed,3),'fps':round((b-a)/elapsed,3)}
 temp.replace(path)
 put(record,row)
 print('Wrote',stem,round(row['bytes']/1048576,2),'MiB',row['fps'],'fps',flush=True)
 return row
def stream(fmt):
 if fmt.full:return DIR/'mix.m4a'
 source=DIR/'mix.wav';clip=fmt.folder/'clock.m4a'
 first,last=fmt.first*FRAME,fmt.cuts[-1]*FRAME
 subprocess.run(FF+['-i',str(source),'-map','0:a:0','-map_metadata','-1','-af',
  f'atrim=start_sample={first}:end_sample={last},asetpts=N/SR/TB','-c:a','aac',
  '-ar',str(RATE),'-ac','2','-b:a','256k','-threads','1','-movie_timescale','60000',str(clip)],check=True)
 return clip
def stitch(fmt,parts):
 old={row['codec_parameters'] for row in parts}
 if len(old)!=1:raise ValueError(('SPS/PPS mismatch',old))
 lines=['ffconcat version 1.0']
 for q in parts:
  lines.append("file '"+q['file']+"'")
  lines.append("duration %.12f"%((q['until']-q['from'])/60))
 playlist=fmt.folder/'timeline.ffconcat'
 playlist.write_text('\n'.join(lines)+'\n',encoding='utf8')
 wave=stream(fmt)
 temporary=fmt.folder/'joined.mp4'
 args=FF+['-f','concat','-safe','0','-auto_convert','0','-i',str(playlist),'-i',str(wave),
  '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1','-c','copy',
  *TAG,*SCALE,'-movflags','+faststart','-metadata','title='+TITLE,
  '-metadata','comment='+PUBLIC.read_text(encoding='utf8').strip(),
  '-metadata:s:v:0','handler_name=Huekin picture','-metadata:s:a:0','handler_name=Huekin stereo',str(temporary)]
 subprocess.run(args,check=True)
 assert shape_check(temporary,fmt,fmt.count) in old
 actual=probe(temporary)
 a=next(j for j in actual['streams'] if j['codec_type']=='audio')
 assert a['start_pts']==0 and abs(a['duration_ts']-FRAME*fmt.count)<=1,a
 assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac'
 result={'file':fmt.output.name,'profile':asdict(fmt),'created':now(),'source_mix':identify(wave),
          'chapters':parts,'sha256':identify(temporary),'bytes':temporary.stat().st_size}
 temporary.replace(fmt.output)
 put(EVIDENCE/(fmt.name+'-assembly.json'),result)
 print('Joined',fmt.output.name,result['bytes'],result['sha256'],flush=True)
 return result
def produce(fmt):
 assert in_gate(),'Use projects/queue_run.py for this long job.'
 guard.budget(ROOT,10)
 fmt.folder.mkdir(parents=True,exist_ok=True)
 EVIDENCE.mkdir(exist_ok=True)
 key=sources(fmt)
 print('Start',now(),fmt,'picture fingerprint',key,flush=True)
 parts=[encode(fmt,a,b,key) for a,b in fmt.ranges]
 if key!=sources(fmt):raise RuntimeError('Picture source changed while running.')
 return stitch(fmt,parts)
if __name__=='__main__':
 fmt=FORMATS[sys.argv[1]]
 produce(fmt)
 if '--verify' in sys.argv:
  import verify
  verify.inspect_cut(fmt,poster=next((int(v.split('=')[1]) for v in sys.argv[2:] if v.startswith('--poster=')),None))
 if '--inspect' in sys.argv:
  import examine
  examine.scan(fmt)
 if '--review' in sys.argv:
  import examine
  examine.critical_review(fmt)
