"""Projected locations on the unbroken 6/6 print, in the camera's own units."""
from paper import edge,fan
from math import *
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guard import gentle
gentle()
import numpy as np
def bernstein(s):
    v=1.-s
    return np.array([v*v*v,3*s*v*v,3*s*s*v,s**3])

def source_pt(j,x=.46,y=.805,margin=1,sign=-1):
    b=bernstein(y)
    a,c=fan(6)[j][margin:margin+2]
    return (1-x)*b@np.array(edge(a,sign,0.))+x*b@np.array(edge(c,sign,0.))
def point(j,x=.46,y=.805,margin=1,sign=-1,curl=0.,wind=.0,slit=0.,release=0.,plane=1420.):
    base=source_pt(j,x,y,margin,sign)
    phase=2*pi*(j+.5)/6.
    v=-cos(phase-.73)
    h=44.*v+103.*y*(1.-y)+12.*cos(y*4.3)-x*14.*margin
    h+=12.*sin(y*4.4)*curl
    wave=sin(phase+wind*3.)*y*y
    h+=curl*182.*wave+release*32.*y
    base+=np.array([curl*47.*wave+release*55.*((j+.5)/6.-.5),sign*(slit+46.*curl*wave)])
    offset=np.array([960.,540.])
    p=offset+(base-offset)*(1.-h/plane)
    return np.array([*p,h])
def project(view,p):
    xyz=view['turn']@(p-view['aim'])
    d,z=view['extent']
    return np.array([1920.,1080.])*view['balance']+xyz[:2]*z/(1.-xyz[2]/d)

if __name__=='__main__':
    for j in range(6):
        p=point(j)
        print(j,p.round(1),((point(j,.461)-p)*1000.).round(1),((point(j,.46,.806)-p)*1000.).round(1))
