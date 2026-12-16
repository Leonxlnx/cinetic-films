"""Check if a line fleck erroneously draws in front of the current ellipsoid."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import court
from types import SimpleNamespace
class Blank:
    def __getattr__(self,key):
        return lambda *a,**kw:None
g=SimpleNamespace(c=Blank(),fg=Blank(),ball=lambda *a,**q:None)
court.chalk=g.ball
for first in [2.,54.]:
    for dt in [.025,.052,.077,.105,.14,.18,.24,.31,.4]:
        b=first+dt
        g.center=b;court.court(g,b)
        shot=g.ground
        if first==2.:power=.82;seed=.38;x=0.
        else:power=1.;seed=2.15;x=55.
        z=-191.
        rise,sweep,offset,scale,tintKey,lag,bright,radial,turn,whirl=court.motes()
        phi=offset*2.*pi+seed
        age=np.maximum(0.,dt-lag*.046)
        height=(1.45+5.88*rise**1.61)*age*power-7.9*age*age
        drag=(1.-np.exp(-3.44*age))/3.44
        radius=.37+.29*radial+(1.30+8.91*sweep**1.16)*drag*power
        p=np.column_stack((x+radius*np.cos(phi)+drag*.29,height,z+radius*np.sin(phi)))
        camera=np.asarray(shot['basis']).reshape((3,3))
        eye=np.asarray(shot['eye'])
        depth=((p-eye)@camera.T)[:,2]
        ball=np.asarray(shot['center'])
        ball_depth=(ball-eye)@camera[2]
        sq=shot['squish'][1]
        dent=.34*max(0.,1.-sq)*(1.-ramp(ball[1]-sq,0.,.13))
        h=sq+dent
        cap=2.*dent/h
        fill=1.-.75*cap**2*(1.-cap/3.)
        w=1./sqrt(h*fill)
        origin=ball-np.array((0.,dent,0.))
        shape=np.array((w,h,w))
        o=(eye-origin)/shape
        q=(p-origin)/shape
        exterior=np.linalg.norm(q,axis=1)>1.
        active=height>.035
        fast=active&(depth<ball_depth-.37)
        accurate=active&exterior&(np.sum(q*(o-q),axis=1)>0.)
        print('%6.3f active %3d currently in front %3d inside %3d hidden %3d revised front %3d'%(b,active.sum(),fast.sum(),(fast&~exterior).sum(),(fast&~accurate).sum(),accurate.sum()))
