"""Matched stills. Then compare a stereo-driven glass field against the luminous strands."""
from render import *
from scoreglass import Glass
from dailies import Strip
import argparse

class Cut:
    def __init__(self,width=800,samples=4):
        self.film=Film(width,samples)
        self.glass=Glass(self.film.lens)
        self.stage=self.film.scorestage
        self.lens=self.film.lens
    def look(self,num):
        self.stage.glass=self.glass if num>0 else None
        gain,axis,scale={0:(1.,1.,1.),1:(1.,1.,1.),2:(.93,.74,.72),3:(1.,1.12,1.31)}[num]
        self.glass.gain=gain
        self.glass.axis=axis
        self.glass.scale=scale
    def frame(self,t,temporal=1):
        return self.film.frame(t,temporal)
def looks(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    camera=Cut(args.width,args.samples)
    beats=[54.38,54.95,55.82,56.43,57.59,58.74,59.67,60.46,61.61,62.43,63.17,
           63.91,64.64,65.48,66.39,67.48,68.59,69.64,70.43,70.89,71.38,71.95,72.18,73.38,74.59]
    for batch in range(3):
        frames=[round(b*BEAT*FPS) for b in beats[batch*9:(batch+1)*9]]
        s=Strip(f'look-{batch}',list(range(len(frames)*4)),352,4)
        for i,f in enumerate(frames):
            for j in [0,1,2,3]:
                budget(HERE)
                camera.look(j)
                rgb=camera.frame(f/FPS,1)
                s.add(i*4+j,rgb)
                x=6+j*(s.width+6);y=6+i*(s.h+24)+s.h
                s.pen.rectangle((x,y,x+s.width,y+22),(12,13,16))
                s.pen.text((x,y+3),f'f{f}    {f/FPS/BEAT:.2f}    {["Line","Glass","Slim","Full"][j]}',(205,207,212))
                if i%3==0:Image.fromarray(np.ascontiguousarray(rgb)).save(folder/f'f{f}-{j}.png',compress_level=2)
        s.save(folder)
        print(batch,report(HERE),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='glass-d')
    p.add_argument('--width',type=int,default=704)
    p.add_argument('--samples',type=int,default=4)
    looks(p.parse_args())
