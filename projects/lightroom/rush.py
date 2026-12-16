"""Rapid encoded checks for the photographic sequence."""
from bench import *
from proof import encoder
import argparse
class Opening:
    def __init__(self,width=960):
        self.lens=Device(width)
        self.scene=Bench(self.lens)
    def frame(self,k,samples=4):
        t=k/60.
        count=1
        if t<.859 or 2.393<t<3.696 or DOT_ON<t<6.57:count=samples
        elif .859<t<1.084 or 3.696<=t<3.99:count=2
        elif 6.57<=t<7.21 or 7.23<t<7.77 or 8.05<t<9.01 or 9.765<t<10.64 or 10.798<t<11.61 or 11.99<t<13.45 or 13.82<t<14.89:count=max(2,samples-1)
        return self.lens.output(self.scene.expose,t,count,.492)
def render(scene,name,sound,first,stop,samples=4,crf=14):
    out=ROOT/(name+'.mp4')
    proc=encoder(scene.lens.size,out,first,stop,mix=sound,crf=crf)
    stamp=time.monotonic()
    try:
        for i,k in enumerate(range(first,stop)):
            budget(ROOT)
            pic=scene.frame(k,samples)
            proc.stdin.write(pic)
            if i%60==0:print(k,'of',stop,round((i+1)/(time.monotonic()-stamp),2),'fps',flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise ValueError('Encode failed')
    print(out.name,out.stat().st_size,round(time.monotonic()-stamp,2),'s',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--stop',type=int,default=496)
    p.add_argument('--name',default='gate-a')
    p.add_argument('--sound',default='prelude.wav')
    p.add_argument('--samples',type=int,default=5)
    a=p.parse_args()
    from leadscore import test
    test(a.stop/60.)
    scene=Opening(a.width)
    render(scene,a.name,a.sound,a.first,a.stop,a.samples,13)
