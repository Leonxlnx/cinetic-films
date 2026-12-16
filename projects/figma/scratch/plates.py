"""1080p interop test, short cuts through broad and intricate camera moves."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from edit import frame,shutter
from render import Stage
import argparse
p=argparse.ArgumentParser()
p.add_argument('--width',type=int,default=1920)
p.add_argument('--quality',type=int,default=1)
p.add_argument('--span',type=int,default=7)
p.add_argument('--vectors',choices=['raster','gl'],default='gl')
p.add_argument('--name',default='plate')
p.add_argument('--cap',type=float,default=180.)
a=p.parse_args()
out=S/(a.name+'.mp4')
samples=[2.04,8.67,11.44,16.9,20.72,24.84,29.4,33.43,37.7,42.85,47.9,50.4,54.1,59.42,71.4,72.27,81.49,83.75,89.3]
def decode(b):
    pos=b*FPS*B
    j=min(len(samples)-1,max(0,floor((pos+.5)/a.span)))
    return samples[j]+(pos-a.span*j-(a.span-1.)*.5)/(B*FPS)
def still(g,b):
    old=g.center
    g.center=decode(g.center)
    frame(g,decode(b))
    g.center=old
def n(b,q):return shutter(decode(b),q)
studio=Stage(a.width,a.quality,a.vectors)
try:
    studio.film(still,n,str(out),FPS,0,a.span*len(samples),13,0,a.cap)
finally:studio.close()
