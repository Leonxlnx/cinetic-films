"""Score, sample and compare the private experiment. No master-writing paths.
Run once through projects/queue_run.py from the workspace. The approved
cut and its working receipts are read-only to this test.
"""
from leaf import HERE
import assembly,shutter,build,expose
from build import Pass,guard,export_arguments,HIDDEN,send
import sys,time,json,math,importlib,subprocess
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
W,H=1920,1080
def render(module,mode,name='page',start=648,stop=1158,width=1152):
 assert 600<=start<780 and 1050<stop<1185 and width in (960,1152,1280)
 assert name.replace('-','').isalnum() and name.lower()!='final'
 shot=Pass(name,width,start,stop,14,'veryfast')
 lib=importlib.import_module(module)
 def draw(c,t):lib.frame(c,t,mode)
 class View(expose.Exposure):
  def pose(self,t):
   self.c.clear(expose.WHITE)
   draw(self.c,t)
   return self.pixels
 motion=shutter.read()
 # This change remains in the private interpreter. The geometry probe uses
 # the same local drawing function as the frames below.
 previous=shutter.frame
 shutter.frame=draw
 notes=[]
 try:
  for i in range(792,988):
   speed,top,bottom,what=shutter.speeds(i)
   # All moving selections can reach the top or bottom of the picture.
   motion[i]=[speed,0,H]
   notes.append([i,speed,what])
 finally:shutter.frame=previous
 view=View(width,1.,motion)
 argv=export_arguments(shot)
 out=HERE/(shot.name+'.mp4')
 tmp=HERE/(shot.name+'-watch.mp4')
 argv[-1]=str(tmp)
 argv[argv.index('-metadata')+1]='title=Which you? | Private '+name+' movement study'
 log=HERE/(shot.name+'.log')
 receipt=dict(module=module,variant=mode,width=width,start=start,stop=stop,
    score_sha=build.digest(build.PREMIX),movement=notes,native_count=0)
 exposure=0
 then=time.monotonic()
 with log.open('wb') as err:
  process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,
                           bufsize=0,**HIDDEN)
  try:
   for i in range(start,stop):
    arr=view.draw(i)
    send(process.stdin,arr)
    exposure+=view.n
    if i%100==0 or i+1==stop:
     free=guard.budget(HERE,10)
     print(i,'of',stop-1,'seconds',round(time.monotonic()-then,2),'exposures',exposure,flush=True)
   process.stdin.close()
   result=process.wait()
  except BaseException:
   with __import__('contextlib').suppress(BrokenPipeError,OSError):process.stdin.close()
   if process.poll() is None:process.wait()
   raise
  if result:raise RuntimeError('Encode failed. Review '+str(log))
 # Decode both full streams. Count presentation frames and inspect timestamps.
 flags=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-i',str(tmp),'-f','null','-']
 subprocess.run(flags,stdout=subprocess.DEVNULL,check=True,**HIDDEN)
 query=['ffprobe','-v','error','-show_streams','-count_packets','-of','json',str(tmp)]
 data=json.loads(subprocess.check_output(query,**HIDDEN))['streams']
 video=next(x for x in data if x['codec_type']=='video')
 audio=next(x for x in data if x['codec_type']=='audio')
 assert int(video['nb_frames'])==int(video['nb_read_packets'])==shot.count
 assert video['r_frame_rate']==video['avg_frame_rate']=='60/1'
 assert int(video['width'])==width and int(video['height'])==shot.height
 assert video['color_space']=='bt709' and audio['sample_rate']=='48000'
 for tr in (video,audio):
  assert float(tr['start_time'])==0 and abs(float(tr['duration'])-shot.count/60)<.00003
 receipt.update(bytes=tmp.stat().st_size,sha256=build.digest(tmp),exposures=exposure,
     video=video,audio=audio,native_count=shot.count)
 build.log(HERE/(shot.name+'.json'),receipt)
 tmp.replace(out)
 print(out.name,out.stat().st_size,receipt['sha256'],flush=True)
 return out
if __name__=='__main__':
 module,mode,name=sys.argv[1:4]
 render(module,int(mode),name)

