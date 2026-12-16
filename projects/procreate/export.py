"""Windward | deterministic native 60-position renderer.

All commands that paint animation, compile a library or encode media are run
from the workspace root by projects/queue_run.py. Nothing is sent to a desktop.
"""
from pathlib import Path
import os,sys,subprocess,json,time,hashlib,struct,math
from datetime import datetime,timezone
from dataclasses import dataclass
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from design import Frame,draw
from flight import LOCK,PLATES,location,bake,assert_budget,compile_kernel,DLL,source
R=D/'review'
FPS=60
LENGTH=2700
AUDIO=R/'mix.m4a'
TIMESCALE=60000
SPS=48000
GOP=120
TITLE='Nibsail | Windward'
TERRITORY='Nibsail'
LAUNCH={'proof':(960,2126,LENGTH),'preview':(960,0,LENGTH),'final':(1920,0,LENGTH)}
# Each chapter begins with its own closed GOP and a fully independent IDR.
# The chapter after the close-up starts only while the breaker covers the frame.
REELS=[0,514,1029,1543,1846,2126,2396,LENGTH]
HANDOFFS=['dry','wind','eye','float','loop','tern','word']
TESTS=R/'capture'
EXPOSURES={
 'mast':(132,170),'first':(0,104),'ink':(334,459),'word':(521,676),
 'flag':(921,969),'bead':(1270,1350),'wave':(1459,1594),'lock':(1634,1711),
 'foam':(1785,1897),'wing':(2163,2254),'sign':(2410,2609)}
MODULES=('atelier','cutter','horizon','sea','pigment','press','nibsail','editor','strokes','opening',
         'wind','skipper','down','listening','tide','current','brine','tern','flight','tips','design')
def hhmm():
 return datetime.now(timezone.utc).isoformat(timespec='seconds')
def public():
 return (D/'public.txt').read_text('utf-8-sig').strip()
def sha(file):
 h=hashlib.sha256()
 with Path(file).open('rb') as src:
  for block in iter(lambda:src.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def note(path,value):
 tmp=path.with_suffix(path.suffix+'.tmp')
 tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 os.replace(tmp,path)
def snapshot(before_handoff=False):
 data={}
 for file in [D/(m+'.py') for m in MODULES]+[D/'ink.cpp',D/'src/Figtree.ttf']:
  data[str(file.relative_to(D))]=sha(file)
 if before_handoff:
  # Reel 5 ends before the bristle handoff can run. Preserve and compare an
  # independent digest of every input that remains active in this reel.
  src=(D/'flight.py').read_bytes()
  head=src.index(b'def handoff(frame,f):')
  tail=src.index(b'def fly(frame,f):',head)
  data['flight.py']=hashlib.sha256(src[:head]+src[tail:]).hexdigest()
  data.pop('tips.py',None)
 info=(D.parents[1]/'cinetic-studio'/'scripts'/'lettering.py')
 if info.is_file():data['lettering']=sha(info)
 # A correction to captions, metadata, sound, inspection or muxing should
 # not force seven verified high-resolution chapters through the encoder again.
 data['compressor']=[compressor('test.mp4',w) for w in (960,1920)]
 data['chapters']=REELS
 import inspect as introspection
 data['draw']=introspection.getsource(paint)
 # Exact compiled source and all plates are included in the resume signature.
 # Checking size and nanosecond mtime avoids a fresh full read during a resumed run.
 for k in sorted(PLATES):
  fp=location(k)
  if not fp.exists():raise FileNotFoundError(fp.name)
  stat=fp.stat()
  data[k]=[stat.st_size,stat.st_mtime_ns]
 return hashlib.sha256(json.dumps(data,sort_keys=True).encode('utf-8')).hexdigest()
def run(cmd,stdout=None,stderr=None):
 return subprocess.run(cmd,check=True,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,cwd=str(D))
def ff(fields):
 return ['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-y','-threads','1','-filter_threads','1',*fields]
def inspect(file,opts):
 b=run(['ffprobe','-v','error','-threads','1','-of','json',*opts,str(file)],stdout=subprocess.PIPE)
 return json.loads(b.stdout)
def streams(file):
 return inspect(file,['-show_streams','-show_format','-show_data_hash','sha256'])
def h264(file):
 return inspect(file,['-select_streams','v:0','-show_entries','packet=pts,dts,duration,size,flags','-show_packets'])['packets']
def video_parameters(file,w,h,frames):
 obj=streams(file)
 v=obj['streams'][0]
 attrs={'width':w,'height':h,'codec_name':'h264','profile':'High',
        'r_frame_rate':'60/1','avg_frame_rate':'60/1','time_base':'1/60000',
        'color_space':'bt709','color_primaries':'bt709','color_transfer':'bt709',
        'color_range':'tv','field_order':'progressive','sample_aspect_ratio':'1:1',
        'pix_fmt':'yuv420p','start_pts':0,'nb_frames':str(frames)}
 for k,t in attrs.items():
  if v.get(k)!=t:raise ValueError((file.name,k,v.get(k),t))
 assert v['duration_ts']==frames*1000
 assert v['level']>=40
 return v
def check_packets(file,count,keys=()):
 rows=h264(file)
 assert len(rows)==count,(len(rows),count)
 start=rows[0]['dts']
 assert abs(start)<=3*1000
 assert all(item.get('duration',1000)==1000 for item in rows)
 assert all(row['dts']==start+i*1000 for i,row in enumerate(rows))
 assert sorted(int(row['pts']) for row in rows)==list(range(0,count*1000,1000))
 keys_found=[row['pts']//1000 for row in rows if 'K' in row['flags']]
 assert all(f in keys_found for f in keys),(keys,keys_found)
 assert keys_found[0]==0 and max(b-a for a,b in zip(keys_found,keys_found[1:]+[count]))<=120,keys_found
 return dict(packets=len(rows),first_dts=start,keyframes=keys_found)
def write_safe(file):
 return file.with_name(file.stem+'-working'+file.suffix)
def output_file(mode):
 return D/'final.mp4' if mode=='final' else R/(mode+'.mp4')
def x264(native):
 profile='medium' if native else 'veryfast'
 opts=('ref=3:bframes=3:b-adapt=1:open-gop=0:scenecut=39:rc-lookahead=23:'
       'aq-mode=3:aq-strength=0.86:deblock=-1,-1:psy-rd=1.04,0.06')
 if not native:opts='ref=2:bframes=3:open-gop=0:scenecut=39:rc-lookahead=14:aq-mode=3:aq-strength=0.83'
 return ['-c:v','libx264','-preset',profile,'-profile:v','high','-level:v','4.2',
         '-crf','16.25' if native else '17.75','-maxrate','14200k' if native else '6300k',
         '-bufsize','15900k' if native else '7700k','-x264-params',opts,
         '-g',str(GOP),'-keyint_min','15','-threads','2','-pix_fmt','yuv420p',
         '-fps_mode:v','passthrough','-color_range','tv','-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-video_track_timescale',str(TIMESCALE)]
# The material is already display-referred RGB. Specify matrix and luma range separately.
YUV=('scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:in_range=pc:'
     'out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,'
     'setparams=field_mode=prog:range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
def compressor(path,width):
 height=width*9//16
 return ff(['-f','rawvideo','-pix_fmt','bgra','-video_size',f'{width}x{height}','-framerate',str(FPS),
            '-i','pipe:0','-an','-sn','-vf',YUV,*x264(width==1920),'-map_metadata','-1',
            '-movflags','+write_colr',str(path)])
def join_audio(paths,dst,start,stop,width):
 assert len(paths)>0
 staged=write_safe(dst)
 pathlist=paths[0].parent/'reels.ffconcat'
 # Use plain relative file names and a constant video track timescale. Durations are
 # kept at full precision so the concat demuxer's microseconds round back to frame ticks.
 lines=['ffconcat version 1.0']
 extradata=set()
 total=0;keys=[]
 for file in paths:
  assert file.is_file() and file.parent==pathlist.parent
  attrs=streams(file)['streams'][0]
  frames=int(attrs['nb_frames'])
  assert attrs['avg_frame_rate']=='60/1' and attrs['time_base']=='1/60000'
  assert file.name.replace('.','').replace('-','').isalnum()
  extradata.add(attrs['extradata_hash'])
  lines.extend(['file '+file.name,f'duration {frames/FPS:.9f}'])
  keys.append(total);total+=frames
 assert total==stop-start
 if len(extradata)!=1:raise RuntimeError('Different H.264 parameter sets across chapters.')
 pathlist.write_text('\n'.join(lines)+'\n','ascii')
 inputs=['-f','concat','-safe','1','-auto_convert','0','-i',str(pathlist)]
 if (start,stop)==(0,LENGTH):
  inputs+=['-i',str(AUDIO)]
  audio=['-c:a','copy']
 else:
  inputs+=['-i',str(R/'mix.wav')]
  lo=start*SPS//FPS;hi=stop*SPS//FPS
  audio=['-af',f'atrim=start_sample={lo}:end_sample={hi},asetpts=PTS-STARTPTS',
         '-c:a','aac','-b:a','256k','-ar',str(SPS),'-ac','2']
 fields=['-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
         '-metadata','title='+TITLE,'-metadata','comment='+public(),'-metadata:s:v:0','handler_name=Nibsail',
         '-metadata:s:a:0','handler_name=Windward','-c:v','copy',*audio,
         '-video_track_timescale',str(TIMESCALE),'-movflags','+faststart+write_colr',str(staged)]
 run(ff(inputs+fields))
 guard.budget(D,10)
 res=video_parameters(staged,width,width*9//16,total)
 packet_stats=check_packets(staged,total,keys)
 assert res['extradata_hash'] in extradata
 assert streams(staged)['format']['tags']['title']==TITLE
 os.replace(staged,dst)
 return dict(sha256=sha(dst),bytes=dst.stat().st_size,paramset_sha256=next(iter(extradata)),
             chapters=keys,video=packet_stats)
def paint(frame,width):
 # Every native frame is authored at the actual output resolution, including motion guides.
 picture=Frame(width)
 draw(picture,frame)
 return picture.pix
def colorcheck(pix):
 sample=pix[::4,::4]
 assert np.min(sample[:,:,3])>=253,'Unexpected transparency in motion picture'
 luma=cv.cvtColor(sample,cv.COLOR_BGRA2GRAY)
 return float(np.mean(luma)),float(np.std(luma)),float(np.min(luma)),float(np.max(luma))
def proofs(width):
 # Small lossless pre-encode samples. Keep only the demanding patches, never
 # a second uncompressed frame sequence. These allow visual codec comparisons.
 rows=json.loads((D/'details.json').read_text('utf-8-sig'))
 rows.extend([[0,518,483],[399,1345,1014],[578,795,514],[772,699,1014],[943,972,562],
              [1132,1200,540],[1662,1665,1014],[1846,1211,601],[1947,1356,1015],
              [2008,819,605],[2056,1471,566],[2185,668,423],[2357,1312,290],
              [2454,822,436],[2501,990,541],[2571,866,540],[LOCK,960,540]])
 crops={}
 k=width/1920
 w,h=round(384*k),round(216*k)
 for f,x,y in rows:
  l=max(0,min(width-w,round(x*k-w*.5)))
  t=max(0,min(width*9//16-h,round(y*k-h*.5)))
  crops[f]=(l,t,l+w,t+h)
 return crops
def raw_channel(file,mode,width,start,stop,sig):
 temporary=write_safe(file)
 t0=time.perf_counter();cpu0=time.process_time()
 history=[];stats=[]
 points=proofs(width)
 # Avoid a pipe stall on an unexpected diagnostic by keeping ffmpeg stderr in a local log.
 log=file.with_suffix('.log')
 with log.open('wb') as errors:
  cmd=compressor(temporary,width)
  proc=subprocess.Popen(cmd,cwd=str(D),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=errors,bufsize=2**20)
  try:
   fixed=None
   last_print=t0
   for f in range(start,stop):
    if (f-start)%60==0:guard.budget(D,10)
    tick=time.process_time()
    if f<LOCK or fixed is None:
     pix=paint(f,width)
     if f>=LOCK:fixed=pix
    else:pix=fixed
    cost=time.process_time()-tick
    assert pix.shape==(width*9//16,width,4) and pix.flags.c_contiguous
    if f%15==0 or f in (start,stop-1,LOCK):
     row=colorcheck(pix)
     assert row[0]>25. and row[1]>2.,(f,row)
     stats.append([f,*[round(x,3) for x in row]])
    if f in points:
     l,t,r,b=points[f]
     exact=file.parent/f'paint-{f:04d}.png'
     if not cv.imwrite(str(exact),pix[t:b,l:r,:3],[cv.IMWRITE_PNG_COMPRESSION,2]):
      raise IOError(exact.name)
    length=proc.stdin.write(memoryview(pix).cast('B'))
    if length!=pix.nbytes:raise RuntimeError('Short write to image pipe')
    history.append(cost)
    now=time.perf_counter()
    if (now-last_print)>28. or f==start or f+1==stop:
     last_print=now
     print(f'[{hhmm()}] {mode} {file.stem} f{f} of {stop-1}, {(f-start+1)/(now-t0):.2f} frames/s',flush=True)
   proc.stdin.close()
   result=proc.wait(timeout=180)
   if result!=0:raise subprocess.CalledProcessError(result,cmd)
  except BaseException:
   if not proc.stdin.closed:
    try:proc.stdin.close()
    except OSError:pass
   if proc.poll() is None:proc.kill();proc.wait()
   errors.flush()
   print(log.read_text('utf-8',errors='replace')[-1700:],flush=True)
   raise
 attrs=video_parameters(temporary,width,width*9//16,stop-start)
 packet_stats=check_packets(temporary,stop-start,[0])
 os.replace(temporary,file)
 meta=dict(signature=sig,start=start,stop=stop,frames=stop-start,sha256=sha(file),
           width=width,bytes=file.stat().st_size,extradata_sha256=attrs['extradata_hash'],
           stream=packet_stats,minutes=round((time.perf_counter()-t0)/60,3),
           process_seconds=round(time.process_time()-cpu0,3),
           slowest_frames=[int(i+start) for i in np.argsort(history)[-6:][::-1]],luma=stats)
 note(file.with_suffix('.json'),meta)
 return meta
def routine(mode,force=False):
 width,start,stop=LAUNCH[mode]
 inputs=[R/'mix.m4a',R/'mix.wav',D/'public.txt']
 for f in inputs:
  if not f.exists():raise FileNotFoundError(f.name)
 assert_budget()
 if not DLL.is_file():raise RuntimeError('Run --assets before export.')
 assert width%32==0 and 0<=start<stop<=2700
 out=output_file(mode)
 work=TESTS/mode
 work.mkdir(parents=True,exist_ok=True)
 sig=snapshot()
 print(hhmm(),TITLE,mode,width,stop-start,'frames',sig[:13],flush=True)
 files=[];reports=[]
 t0=time.perf_counter()
 for i,tag in enumerate(HANDOFFS):
  lo=max(start,REELS[i]);hi=min(stop,REELS[i+1])
  if hi<=lo:continue
  name=work/f'{i}-{tag}.mp4'
  meta=name.with_suffix('.json')
  report=None
  # A scored proof consists of complete 960-pixel reels from the same
  # timebase. Preserve those exact exposures when the editorial review leaves
  # their picture untouched. Native delivery always uses fresh 1920-pixel work.
  if mode=='preview' and not force and lo>=LAUNCH['proof'][1]:
   import shutil
   proof=TESTS/'proof'/name.name
   record=proof.with_suffix('.json')
   if proof.is_file() and record.is_file():
    state=json.loads(record.read_text('utf-8'))
    same=state['signature']==sig
    scope=R/'proof-tern-scope.json'
    if not same and (lo,hi)==(2126,2396) and scope.exists():
     prior=json.loads(scope.read_text('utf-8'))
     same=(prior['prior_signature']==state['signature'] and prior['prior_movie_sha256']==state['sha256']
           and prior['tern_scope']==snapshot(True))
    if same and state['sha256']==sha(proof) and (lo,hi,width)==(state['start'],state['stop'],state['width']):
     video_parameters(proof,width,width*9//16,hi-lo)
     check_packets(proof,hi-lo,[0])
     shutil.copyfile(proof,write_safe(name));os.replace(write_safe(name),name)
     note(meta,{**state,'signature':sig,'original_proof_signature':state['signature']})
     for f in proofs(width):
      ref=proof.parent/f'paint-{f:04d}.png'
      if lo<=f<hi and ref.exists():shutil.copyfile(ref,work/ref.name)
     print('Verified same-size scored picture',tag,flush=True)
  if not force and name.exists() and meta.exists():
   job=json.loads(meta.read_text('utf-8'))
   if job['signature']==sig and job['sha256']==sha(name) and (lo,hi,width)==(job['start'],job['stop'],job['width']):
    report=job
    print('Resuming from',tag,flush=True)
  if report is None:report=raw_channel(name,mode,width,lo,hi,sig)
  files.append(name);reports.append(report)
 assert sig==snapshot(),'Production inputs changed during export'
 obj=join_audio(files,out,start,stop,width)
 entry=dict(title=TITLE,mode=mode,start=start,stop=stop,release=hhmm(),width=width,signature=sig,
            seconds=round(time.perf_counter()-t0,3),chapters=[row['frames'] for row in reports],result=obj)
 note(R/(mode+'-render.json'),entry)
 print(hhmm(),out.name,'ready',obj['bytes'],'bytes',obj['sha256'],flush=True)
 return out
def assets(force=False):
 (D/'cache').mkdir(exist_ok=True)
 R.mkdir(exist_ok=True)
 (D/'stills').mkdir(exist_ok=True)
 compile_kernel(force=force)
 for k in PLATES:
  if not location(k).is_file() or force:
   assert_budget();bake(k)
 print('Compiled and checked',len(PLATES),'paint surfaces.',flush=True)
def main():
 import argparse
 p=argparse.ArgumentParser(description=__doc__)
 d=p.add_mutually_exclusive_group(required=True)
 d.add_argument('--assets',action='store_true',help='Compile and prepare the ink plates.')
 d.add_argument('--mode',choices=tuple(LAUNCH))
 p.add_argument('--force',action='store_true')
 p.add_argument('--check',action='store_true',help='Run the full verification for this file.')
 args=p.parse_args()
 if args.assets:
  assets(args.force);return
 movie=routine(args.mode,args.force)
 if args.check:
  from inspect_master import audit
  audit(args.mode)
if __name__=='__main__':main()
