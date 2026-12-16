"""Masks and press effects. Every region comes from the bounds of real type."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from ink import *
from leaf import leaf


def facet(c,a,b,sign=1,baseline=540,pad=480):
    """Clip the area between two parallel 45-degree cuts."""
    y0,y1=-pad,1080+pad
    pts=[(x+sign*(y-baseline),y) for x,y in ((a,y0),(b,y0),(b,y1),(a,y1))]
    c.clipPath(path(pts),skia.ClipOp.kIntersect,True)


def iris(c,q,x,keep_left=True,angle=.88):
    c.save()
    if keep_left: facet(c,-4200,x,angle,q.center[1])
    else:facet(c,x,4200,angle,q.center[1])


def sweep(c,q,t,a,b,col=INK,new=RED,direction=1,theta=1):
    if t<=a:return q.draw(c,col)
    if t>=b:return q.draw(c,new)
    l,u,r,d=q.box
    w=(d-u)*.58*abs(theta)+1
    x=mix(l-w,r+w,smooth(t,a,b))
    if direction<0:x=l+r-x
    q.draw(c,col)
    iris(c,q,x,direction>0,theta)
    q.draw(c,new)
    c.restore()


def impression(c,q,pressure=1,dark=False):
    """Counter-relief on the blank paper. Keep the two edge tints small and close."""
    if pressure<.002:return
    q.draw(c,WHITE,(.25 if dark else .89)*pressure,dx=1.35,dy=2.1,blur=.53)
    q.draw(c,0,pressure*(.74 if dark else .29),dx=-1.05,dy=-1.65,blur=1.05)
    q.draw(c,color(BLACK if dark else PAPER,0x0F0F0F if dark else 0xD4D3D0,pressure))


def relief(c,q,col=INK,amount=1,a=1):
    if amount<.002:
        q.draw(c,col,a)
        return
    q.draw(c,0x261813,.17*amount*a,dx=2.6*amount,dy=6.2*amount,blur=2.7*amount)
    q.draw(c,color(col,0x441311,.49),a,dx=.95*amount,dy=1.65*amount)
    q.draw(c,col,a)
    c.save()
    c.clipPath(q.screenpath(),skia.ClipOp.kIntersect,True)
    p=q.moved(1.0,1.3).screenpath()
    c.clipPath(p,skia.ClipOp.kDifference,True)
    q.draw(c,WHITE,.55*a*amount)
    c.restore()


def press(c,q,col,level):
    if level>=.999:return q.draw(c,col)
    if level<=.001:return impression(c,q)
    l,t,r,b=q.box
    pad=(b-t)*.64
    x=mix(l-pad,r+pad,level)
    y=(b+t)*.5
    c.save()
    facet(c,x,4100,1,y)
    impression(c,q)
    c.restore()
    c.save()
    facet(c,-4100,x,1,y)
    q.draw(c,col)
    c.restore()
    c.save()
    facet(c,x-6,x+4,1,y)
    q.draw(c,RED)
    c.restore()


def reveal(c,q,t,a,b,col=WHITE,way=1,rise=1.24,heel=.25):
    """A rolling contact that settles on a common baseline, never a glyph scale."""
    p=release(t,a,b,3.55)
    if p<=0:return
    if p>=1:return q.draw(c,col)
    x,y,r,d=q.box
    dist=q.size*rise
    c.save()
    clip(c,x-q.h*.7,y-1,r+q.h*.7,d+1)
    q.draw(c,col,dy=way*dist*(1-p),dx=way*dist*heel*(1-p))
    c.restore()


def swing_in(c,q,t,a,b,col=WHITE,dy=16,slope=-1,from_scale=.97):
    p=release(t,a,b,3.45)
    if p<=0:return
    if p>=1:return q.draw(c,col)
    x,y,r,d=q.box
    pad=q.h*.8
    pos=mix(x-pad,r+pad,p)
    c.save()
    facet(c,-3800,pos,slope,q.center[1])
    q.draw(c,col,dy=dy*(1-p),sx=mix(from_scale,1,p))
    c.restore()


def front(c,q,t,a,b,col=WHITE,n=.4):
    p=spine(t,a,b,n)
    if p<=0:return
    if p>=1:return q.draw(c,col)
    x,y,r,d=q.box
    pos=mix(x-q.h,r+q.h,p)
    c.save()
    facet(c,-4000,pos,.83,q.center[1])
    q.draw(c,col)
    c.restore()
    c.save()
    facet(c,pos-12,pos+6,.83,q.center[1])
    q.draw(c,RED)
    c.restore()


def dotted_copy(c,q,target,u,k=0,from_col=INK,to_col=WHITE):
    """A mobile face. It peels only after a normal selection is on screen."""
    if u<=.001:return q.draw(c,from_col)
    if u>=.999:return target.draw(c,to_col)
    vz=math.sin(PI*u)
    cur=q.toward(target,u)
    cur=cur.moved(0,(-96 if k==0 else 90)*vz)
    start=(1 if k==0 else -1)*vz
    leaf(c,cur,color(from_col,to_col,u),depth=80*vz,yaw=(.11*start,-.33*start),
         twist=(-.34*start,.49*start),rise=.065*start,wave=.14*start,curl=.18*start,phase0=u-.4,
         shadow=.115*vz,edge=1.2*vz,rake=(u,.14*vz),shade=vz,face_size=180)
