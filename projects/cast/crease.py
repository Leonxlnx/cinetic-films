"""A moving word crosses the exact edge between both windows."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from leaf import skin,draw_grid,coverage
from ink import *


def trip(c,q,p,kind="crease",edge=960):
    if kind=="plain" or p<=.001 or p>=.999:
        q.draw(c,WHITE)
        c.save()
        clip(c,0,0,edge,1080)
        q.draw(c,INK)
        c.restore()
        return
    x,y=q.center
    xx,yy,xr,yr,shader=skin(q.text,q.run.style,276,False,coverage(c,276,q.size))
    nx,ny=65,7
    u=np.linspace(-.5,.5,nx,dtype=np.float32)*q.w*xx
    v=np.linspace(-.5,.5,ny,dtype=np.float32)[:,None]*q.h*yy
    radius=96
    d=(x+u-edge)/radius
    power=np.sin(PI*min(1,p/.84))**.81
    k=min(1.,2.*power)
    if kind=="crease":
        theta=1.27*d*np.exp(.5-.5*d*d)*k
        contact=np.exp(-.86*d*d)*k
    elif kind=="seam":
        theta=np.arctan(2.48*d)*np.exp(-.5*d*d)*k
        contact=np.exp(-1.3*d*d)*k
    else:raise ValueError(kind)
    # Integrate each material tangent to preserve the body's arclength as it crosses.
    sx=np.cos(theta)
    travel=(sx+np.roll(sx,1))*(u[1]-u[0])*.5
    h=np.cumsum(travel)
    h-=h[nx//2]
    xp=x+h[None,:]
    point=np.empty((ny,nx,2),np.float32)
    rise=(51 if kind=="crease" else 23)*contact+19*power
    point[:,:,0]=xp+(v*.15*contact if kind=="seam" else -v*.16*contact)
    point[:,:,1]=y+v*(1-.18*contact)+rise
    shade=np.clip(.86+.14*sx,0,1)
    warm=np.exp(-np.power((d-.04)*1.75,2))*k
    # The paper casts onto the left pane alone.
    if power>.01 and x<1110:
        a,b,sw,sh,soft=skin(q.text,q.run.style,276,True)
        cast=point.copy()
        cast[:,:,0]+=7*power
        cast[:,:,1]+=4*power+9*contact
        x0=np.mean(cast[:,:,0],axis=1,keepdims=True)
        y0=np.mean(cast[:,:,1],axis=0,keepdims=True)
        cast[:,:,0]=x0+(cast[:,:,0]-x0)*a/xx
        cast[:,:,1]=y0+(cast[:,:,1]-y0)*b/yy
        c.save()
        clip(c,0,0,edge,H)
        draw_grid(c,cast,soft,[argb(0x26130F,.19*power)]*(nx*ny),sw,sh)
        c.restore()
    for i,base in enumerate((INK,WHITE)):
        if not i and np.min(point[:,:,0])>edge:continue
        if i and np.max(point[:,:,0])<edge:continue
        c.save()
        clip(c,edge if i else 0,0,W if i else edge,H)
        cols=[]
        for pigment,reflection in zip(split(base),split(RED if i else 0xD23741)):
            s=pigment*shade
            cols.append(np.rint(s+(reflection-s)*warm).astype(np.uint32))
        bits=0xFF000000|(cols[0]<<16)|(cols[1]<<8)|cols[2]
        draw_grid(c,point,shader,np.tile(bits,ny).tolist(),xr,yr)
        c.restore()
