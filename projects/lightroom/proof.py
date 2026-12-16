"""One scored 8.5 s move from a sky selection into the color instrument."""
from device import *
from lift import Lift
from emulsion import Emulsion,sort_time
from register import SEED_TIME
import argparse,subprocess as sp
class Prism:
    def __init__(self,width=960,version=1):
        self.lens=Device(width)
        self.lift=Lift(self.lens)
        self.color=Emulsion(self.lens,peaks=version!=0)
        self.version=version
    def expose(self,t,tm):
        if t<SEED_TIME:self.lift.open(t,tm,design=0 if self.version==0 else 3)
        else:
            local=t-SEED_TIME
            self.color.expose(sort_time(local),tm,live=local)
    def frame(self,k,samples=3):
        t=k/60.
        moving=1
        if t<.84 or 2.2<t<3.52:moving=samples
        elif 3.52<=t<4.22 or 5.005<t<5.96 or 6.24<t<7.38:moving=max(2,samples-1)
        elif t<2.2:moving=1
        return self.lens.output(self.expose,t,moving,.52)
def encoder(size,out,first,stop,mix='prism.wav',crf=13):
    filt='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
         '-s',f'{size[0]}x{size[1]}','-r','60','-i','pipe:0']
    if mix:
        cmd+=['-ss',str(first/60.),'-i',str(ROOT/mix),'-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ar','48000']
    else:cmd+=['-an']
    cmd+=['-t',str((stop-first)/60.),'-vf',filt,'-codec:v','libx264','-preset','fast','-threads','5','-crf',str(crf),'-colorspace','bt709',
         '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    return sp.Popen(cmd,stdin=sp.PIPE)
def build(a):
    version=a.version
    scene=Prism(a.width,version)
    out=ROOT/(a.name+'.mp4')
    proc=encoder(scene.lens.size,out,a.first,a.stop,mix=a.sound)
    stamp=time.monotonic()
    try:
        for i,k in enumerate(range(a.first,a.stop)):
            budget(ROOT)
            pic=scene.frame(k,a.samples)
            proc.stdin.write(pic)
            if i%60==0:print(k,'of',a.stop,round((i+1)/(time.monotonic()-stamp),2),'fps',flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise ValueError('Encode failed')
    print(out.name,out.stat().st_size,round(time.monotonic()-stamp,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--version',type=int,default=1)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--stop',type=int,default=510)
    p.add_argument('--name',default='plate-b')
    p.add_argument('--sound',default='prism-b.wav')
    p.add_argument('--samples',type=int,default=3)
    build(p.parse_args())
