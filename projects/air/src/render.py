from common import *
import subprocess as sp
import argparse,datetime
from release import Release as First
from release import RELEASE_CUTS
from cut_motion import BOUNDARIES
# Exposure boundaries, in 60Hz frames. The optical shutter never borrows from either neighboring shot.
CUTS=sorted(set([0,27,53,124,150,299,345,356,359,375,383,393,406,411,414,436,454,460,470,
 550,566,571,600,608,659,712,720,773,807,838]+[205,213,220,228,237,245]+BOUNDARIES+RELEASE_CUTS))
def samples(frame,q,width):
 if q==0:return 1,.0
 if frame==150:return 1,.0
 physical=[(0,150),(436,454),(930,968),(1053,1126),(1178,1200),(1498,1529),(1800,2700)]
 if not any(a<=frame<b for a,b in physical):
  if q<3:return 1,.0
  for a,b,n,d in [(151,156,7,.096),(156,161,5,.111),(161,167,3,.169),
                  (220,237,3,.152),(299,307,5,.107),(307,320,3,.135),(454,471,3,.188),
                  (530,547,4,.138),(668,702,3,.145),(972,1025,2,.128),(1126,1137,3,.132),
                  (1144,1171,3,.125),(1332,1355,3,.139),(1413,1443,2,.123),(1529,1544,3,.157),
                  (1558,1567,3,.125),(1642,1667,3,.136),(1742,1768,3,.157),(1779,1789,5,.108)]:
   if a<=frame<b:return n,d
  return 1,.0
 fast=[(0,140),(436,449),(930,938),(948,955),(1178,1186),(1499,1511),(1800,1826),(1931,1978),(1987,2014),(2052,2115),(2175,2268)]
 rush=[(19,31),(47,71),(125,132),(1800,1810),(2175,2195)]
 high=any(a<=frame<b for a,b in rush)
 medium=any(a<=frame<b for a,b in fast)
 n=(5 if high else 3 if medium else 2) if q>=3 else (3 if high else 2 if medium else 1) if q>=2 else (2 if high else 1)
 if 1053<=frame<1126:n=1
 if q>=3 and 2383<=frame<=2423:n=3
 if frame>=2496:n=1
 return n,.334
def exposure(rt,f,q,width):
 n,d=samples(f,q,width)
 if n==1:return rt.sample(float(f))
 a=max(f-d*.5,float(f) if f in CUTS else -1.)
 b=min(f+d*.5,f+1.-1.e-6)
 for i in range(n):
  t=mix(a,b,(i+.5)/n)
  im=rt.sample(t)
  if i==0:res=im
  else:res=cv.addWeighted(res,i/(i+1),im,1/(i+1),0)
 return res
def encode(path,width,q,start,end,rt):
 if path.exists():raise FileExistsError(path)
 h=round(width*9/16)
 vf='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','2','-f','rawvideo','-pixel_format','rgba','-framerate','60','-video_size',f'{width}x{h}','-i','pipe:0',
  '-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-threads','3','-preset','medium' if q>=3 else 'veryfast','-crf','15.7' if q>=3 else '18.5',
  '-pix_fmt','yuv420p','-field_order','progressive','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-x264-params','keyint=120:min-keyint=6:scenecut=42:aq-mode=3:colorprim=bt709:transfer=bt709:colormatrix=bt709','-video_track_timescale','60000','-movflags','+faststart',str(path)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 tm=time.monotonic();last=tm;accum=0
 try:
  for f in range(start,end):
   before=time.monotonic()
   im=exposure(rt,f,q,width)
   if im.shape!=(h,width,4):raise RuntimeError('Frame shape '+str(im.shape))
   p.stdin.write(memoryview(np.ascontiguousarray(im)))
   accum+=time.monotonic()-before
   if f==start or (f+1)%60==0 or f==end-1:
    now=time.monotonic()
    print(f'{f:04d} | {now-last:.2f} s | {(f-start+1)/(now-tm):.2f} fps total | {guard.report(proj)}',flush=True)
    last=now
 finally:
  p.stdin.close();err=p.wait()
 if err:raise RuntimeError('FFmpeg failed')
 return time.monotonic()-tm
def mux(src,path,start=0,end=2700,track=private/'mix.wav'):
 if path.exists():raise FileExistsError(path)
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','2','-i',str(src),'-ss',f'{start/60:.9f}','-i',str(track),
      '-map','0:v:0','-map','1:a:0','-t',f'{(end-start)/60:.9f}','-c:v','copy','-c:a','aac','-b:a','256k','-ac','2','-ar','48000',
      '-metadata','title=Take Flight','-metadata','comment=Independent editorial motion study. Music by Ketsa.uk • Too Fly by Ketsa • https://freemusicarchive.org/music/Ketsa/cc-by-free-to-use-for-anything/too-fly/ • https://creativecommons.org/licenses/by/4.0/ • Edited, sped up, mixed and synchronized.',
      '-movflags','+faststart',str(path)]
 sp.run(cmd,check=True)
def stats(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,width,height,sample_rate,channels,color_space,color_transfer,color_primaries,color_range,nb_frames,duration:format=duration,size','-of','json',str(path)]))
def receipt(path,info):
 return (path.with_suffix('.json')).write_text(json.dumps(info,indent=2),encoding='utf-8')
def assemble(frames,path,w=408,per=3):
 h=round(w*9/16);n=len(frames)
 im=Image.new('RGB',(per*(w+3)+3,ceil(n/per)*(h+21)+4),'#E6E9EC');dr=ImageDraw.Draw(im)
 for j,(f,a) in enumerate(frames):
  x=3+j%per*(w+3);y=3+j//per*(h+21)
  im.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,y))
  dr.text((x+3,y+h+2),f'{f:04d}    {f/60:05.2f}',fill='#38424D')
 im.save(path,quality=92,subsampling=0)
def index(path,start=0,frame_numbers=None,w=414,per=3):
 cap=cv.VideoCapture(str(path))
 images=[];f=start
 while True:
  valid,bgr=cap.read()
  if not valid:break
  if (f in frame_numbers) if frame_numbers is not None else (f-start)%18==8:
   images.append((f,Image.fromarray(cv.cvtColor(bgr,cv.COLOR_BGR2RGB))))
  f+=1
 cap.release()
 if images:assemble(images,path.with_suffix('.jpg'),w,per)
def run(name,start,end,width,q,mix=True,indexing=True):
 guard.budget(proj)
 if not 0<=start<end<=2700:raise ValueError((start,end))
 path=output/(name+'-video.mp4')
 dest=proof/(name+'.mp4')
 rt=First(width,quality=q)
 print('Rendering',name,start,end,width,q,guard.report(proj),flush=True)
 sec=encode(path,width,q,start,end,rt)
 print('Encoding wall time',round(sec,2))
 if mix:mux(path,dest,start,end)
 else:dest=path
 info=stats(dest)
 print(json.dumps(info,indent=1))
 receipt(dest,dict(start=start,end=end,width=width,quality=q,seconds=round(sec,3),date=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),info=info))
 if indexing:
  if end-start>1200:index(dest,start,{round(x) for x in np.arange(start+12,end,37.5)},322,6)
  else:index(dest,start)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('name');p.add_argument('start',type=int);p.add_argument('end',type=int);p.add_argument('--width',type=int,default=960);p.add_argument('--quality','-q',type=int,default=1)
 p.add_argument('--mute',action='store_true');p.add_argument('--noindex',action='store_true')
 a=p.parse_args()
 run(a.name,a.start,a.end,a.width,a.quality,not a.mute,not a.noindex)
