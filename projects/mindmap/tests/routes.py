"""Independent projection checks for the three optical endpoints."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import triad as tr
from math import *
def project(t,x,y):
    cx,z,angle,depth,*_=tr.generation(t)
    stretch=1.+1.06*tr.scope(t)
    dx=(x-cx)*z;dy=y*z/stretch
    lens=1./(1.-dx*depth/960.)
    return (dx*cos(angle)-dy*sin(angle))*lens,(dx*sin(angle)+dy*cos(angle))*lens
def point(t,index):
    end=tr.RIGHT
    hit=29.813+.139*index
    on=tr.soft(t,hit-.261,hit+.031)*tr.soft(t,30.615,30.261)
    surge=tr.pulse(t,hit,.149)
    x=end+3.*on;y=(index-1)*119.
    w=5.96*on*(1.+.26*surge);h=20.42*on*(1.+.19*surge)
    corners=[project(t,x+sx*w,y+sy*h) for sx in (-1,1) for sy in (-1,1)]
    dx=min(960.-abs(u) for u,v in corners)
    dy=min(540.-abs(v) for u,v in corners)
    u,v=project(t,end,y)
    pos,z=tr.generation(t)[:2]
    shift=hypot(u-(end-pos)*z,v-y*z)
    front=-1240.+2520.*tr.ease(t,29.996,30.709)
    remaining=tr.soft(front,u+243.,u-243.)
    return dict(beat=t,x_safe=dx,y_safe=dy,error_px=shift,dim=1.-remaining,iris=remaining,level=on*remaining)
def analyze():
    for k,color in enumerate(('yellow','cyan','magenta')):
        rows=[point(29.545+.001*i,k) for i in range(1170)]
        visible=[r for r in rows if r['level']>.2]
        crossing=min(rows,key=lambda r:abs(r['dim']-.5))
        margin=min(min(r['x_safe'],r['y_safe']) for r in visible)
        print(color,'minimum clear edge',round(margin,2),'px, center of wipe',round(crossing['beat'],4),
              'separation from connector',round(crossing['error_px'],3),'px')
        assert margin>44. and crossing['error_px']<3.
if __name__=='__main__':analyze()
