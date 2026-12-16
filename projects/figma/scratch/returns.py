"""A/B the original frontal take and the physical return. Use the same mix."""
import argparse, sys, json, time, subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from edit import frame,shutter
import rally
from render import Stage
import return_b,return_c
p=argparse.ArgumentParser()
p.add_argument('name')
p.add_argument('--width',type=int,default=1920)
p.add_argument('--quality',type=int,default=2)
p.add_argument('--variants',default='AC')
p.add_argument('--start',type=int,default=1970)
p.add_argument('--end',type=int,default=2143)
p.add_argument('--cap',type=float,default=475.)
a=p.parse_args()
st=time.time()
ref=(rally.volley,rally.spin)
out=S/a.name
out.mkdir(exist_ok=True)
def count(path):
    if not path.exists():return 0
    return int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(path)]))

def encode(letter):
    print(letter,flush=True)
    file=out/(letter+'.mp4')
    if count(file)==a.end-a.start:return
    per=sorted(out.glob(letter+'-*.mp4'))
    i=a.start+sum(map(count,per))
    if i<a.end:
        path=out/('%s-%04d.mp4'%(letter,i))
        if letter=='A':rally.volley,rally.spin=ref
        elif letter=='B':return_b.attach()
        elif letter=='C':return_c.attach()
        else:raise KeyError(letter)
        cap=max(2.,a.cap-(time.time()-st))
        stage.film(frame,shutter,str(path),FPS,i,a.end,13,0,cap)
        i+=count(path)
        per.append(path)
    if i!=a.end:
        print('resume at frame',i,flush=True)
        return
    parts=out/(letter+'.ffconcat')
    parts.write_text('ffconcat version 1.0\n'+''.join("file '%s'\nduration %.9f\n"%(part.name,count(part)/FPS) for part in per),encoding='utf-8')
    sp.run(['ffmpeg','-loglevel','error','-n','-f','concat','-safe','1','-i',str(parts),
         '-ss',str(a.start/FPS),'-t',str((a.end-a.start)/FPS),'-i',str(S/'master.wav'),
         '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',str(file)],check=True)
    assert count(file)==a.end-a.start
    return file

stage=Stage(a.width,a.quality,'gl')
try:
    for letter in a.variants:
        encode(letter)
        if time.time()-st>a.cap:break
finally:stage.close()
