"""The private 5.75 s insert. Never writes to the approved film or its source directory."""
from duet import EX,guard,sys,Desk
import render as r
import exposure as camera
import importlib
import cv2
cv2.setNumThreads(1)
import subprocess as sp
START=312
STOP=657
def drawing_at(group,f,w):
 if f>group.START and f<group.END:
  d=Desk(w)
  group.scene(d,float(f))
  return camera.memory(d.image())
 return camera.frame(f,w)
def plate(group,f,w):
 if f<=group.START or f>=group.END:
  return drawing_at(group,f,w)
 span=.0
 for a,b,vel in ((347,364,55.),(376,417,30.),(419,444,62.),(445,472,47.)):
  if a<=f<=b:span=(1.87/vel)*camera.between(f,a-.7,a+2.7,b-2.7,b+.7)
 base=drawing_at(group,f,w)
 if span<.004:return base
 before=drawing_at(group,f-span*.5,w)
 after=drawing_at(group,f+span*.5,w)
 return cv2.addWeighted(base,.5,cv2.addWeighted(before,.5,after,.5,0.),.5,0.)
def main(group,name):
 assert name.isalnum() or name.replace('-','').isalnum()
 variant=importlib.import_module(group)
 cut=r.Cut('private',str(EX/(name+'.mp4')),960,START,STOP,14.4,'fast')
 silent=EX/(name+'-art.mp4')
 args=r.video_args(cut,START,STOP)
 with sp.Popen(args+[str(silent)],stdin=sp.PIPE,stdout=sp.DEVNULL,bufsize=2**20) as p:
  for f in range(START,STOP):
   if f%45==0:guard.budget(EX,10)
   pixels=plate(variant,f,cut.width)
   if int(pixels[::97,::89,3].min())!=255:raise RuntimeError(('coverage',f))
   p.stdin.write(memoryview(pixels).cast('B'))
  p.stdin.close()
  if p.wait():raise RuntimeError('picture')
 r.exact(silent,cut,cut.count)
 filt=f'atrim=start_sample={START*800}:end_sample={STOP*800},asetpts=PTS-STARTPTS'
 tmp=EX/(name+'-pending.mp4')
 msg=(EX.parent/'public.txt').read_text(encoding='utf-8-sig').strip()
 cmd=[*r.ENC,'-i',str(silent),'-i',str(r.AUDIO),'-map','0:v:0','-map','1:a:0',
  '-map_metadata','-1','-codec:v','copy','-af',filt,'-codec:a','aac','-b:a','256k','-ac','2','-ar','48000',
  '-metadata','title=Linear private insert','-metadata','comment='+msg,*r.MOV,str(tmp)]
 sp.run(cmd,check=True)
 r.exact(tmp,cut,cut.count)
 audio=r.probe(tmp)['streams'][1]
 assert audio['start_pts']==0 and audio['duration_ts']==cut.count*800
 r.strict(tmp)
 tmp.replace(cut.dest)
 print(name,cut.count,cut.duration,cut.dest.stat().st_size,r.digest(cut.dest))
if __name__=='__main__':main(*sys.argv[1:])
