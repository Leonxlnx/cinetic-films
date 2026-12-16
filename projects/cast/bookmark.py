"""Alternative transfer marks derived from the native document glyph.

The two selections become the two left edges. No marks survive registration.
All destination vertices come from the same measured document used by the app.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


from ink import *


PAPER_BODY="M -5.2 4.1 V -4.1 Q -5.2 -6.05 -3.2 -6.05 H .65 L 5.2 -1.6 V 4.1 Q 5.2 6.05 3.2 6.05 H -3.2 Q -5.2 6.05 -5.2 4.1"
PAPER_FOLD="M .6 -5.7 V -3.2 Q .6 -1.46 2.45 -1.46 H 4.9"


def portion(c,source,progress,col,weight,a):
    if progress>.9998:return c.drawPath(svg(source),ink(col,a,weight))
    if progress<.0002:return
    guide=skia.PathMeasure(svg(source),False,3.8)
    q=skia.Path()
    guide.getSegment(0,guide.getLength()*progress,q,True)
    c.drawPath(q,ink(col,a,weight))


def local(photo,level):
    if photo=="tray":return color(0xFFA099,WHITE,level)
    if photo in ("stem","edge","band"):return color(RED,WHITE,level)
    return WHITE


def site(source):
    return source.box[0]-29.5,source.center[1]


def bookmark(c,t,source,f1,mode):
    if t<f1 or mode=="off":return
    gap=.239*source.h
    x,y=site(source)
    z=spine(t,f1,f1+13,.452,1.67,2.4)
    if mode=="tray":
        # Leave a folded sliver where the selection had been.
        lower=source.baseline-.345*source.size
        m=source.size*.59
        lo=x+7.5
        a=mix(lo,x,z)
        top=mix(lower-m,y-gap,z)
        end=mix(lower+m,y+gap,z)
        line(c,a,top,a,end,local(mode,0),4.6,smooth(t,f1,f1+4))
    else:
        line(c,x,y-z*gap,x,y+z*gap,local(mode,0),6.7,smooth(t,f1,f1+2))


def edge(q,data):
    if data is None:return q.box[0],q.center[1],0.
    from leaf import center_ribbon,project
    grid,normal=center_ribbon(q.w,q.h,31,3,data["yaw"],data["twist"],data["rise"],
                               data["wave"],data["curl"],0,data["phase0"])
    xy=project(grid,*q.center,data["depth"])
    top=xy[0,0]
    base=xy[2,0]
    center=xy[1,0]
    middle=xy[1,2]
    dx,dy=middle-center
    tilt=math.atan2(dy,dx)
    ang=math.degrees(tilt)*.86
    return *map(float,center),clamp(ang,-15.5,15.5)


def position(source,target,p,via,goal,dir):
    from memory import location
    q,col,surface=location(source,target,p,via,dir,1 if dir>0 else .88)
    l,y,ang=edge(q,surface)
    x0,y0=site(source)
    cut=q.box[0]
    k=goal[2]
    stem=mix(.239*source.h/4.1,k,p)
    x=l-mix(source.box[0]-x0,target.box[0]-goal[0]+5.2*k,p)+5.2*stem
    x-=23*math.sin(PI*p)**2
    dy=goal[1]-target.center[1]
    y+=dy*p
    # The reflected edge of the page and the baseline turn as a unit.
    y-=math.sin(math.radians(ang))*(l-x)
    return x,y,stem,ang


@dataclass(frozen=True)
class Rim:
    l:float
    u:float
    r:float
    d:float
    angle:float
    center:tuple
    radius:float

    def extent(self):
        points=skia.Rect.MakeLTRB(self.l,self.u,self.r,self.d)
        m=skia.Matrix.RotateDeg(self.angle,skia.Point(*self.center))
        bounds=m.mapRect(points)
        return tuple(bounds)


def outline(source,target,p,via,goal,history):
    from memory import location
    import numpy as np
    from leaf import center_ribbon,project
    q,col,surface=location(source,target,p,via)
    _,_,angle=edge(q,surface)
    right=q.box[2]
    l=q.box[0]
    y=q.baseline-q.size*.345
    h=.59*q.size
    old=q.center[0]
    if surface:
        data=surface
        geom,_=center_ribbon(q.w,q.h,31,3,data["yaw"],data["twist"],data["rise"],
                                data["wave"],data["curl"],0,data["phase0"])
        xy=project(geom,*q.center,data["depth"])
        dx,dy=xy[1,-1]-xy[1,0]
        angle=math.degrees(math.atan2(dy,dx))
        sn=math.sin(math.radians(angle))
        cs=math.cos(math.radians(angle))
        vx,vy=(xy.reshape(-1,2)-np.array((old,y))).T
        xu=cs*vx+sn*vy
        yu=cs*vy-sn*vx
        l=old+float(xu.min())
        right=old+float(xu.max())
        h=max(h,float(np.abs(yu).max())+12*smooth(p,.03,.17))
    # Extra margin makes room for the original selection to gain an icon.
    # It then widens to the two exact end points of the selected app row.
    f=smooth(p,.02,.37)
    g=smooth(p,.64,.982)
    l=mix(l-8-111*f,history.point(8,107)[0],g)
    right=mix(right+10+21*f,history.point(277,107)[0],g)
    y=mix(y,goal[1],g)
    h=mix(h,19*history.k,g)
    radius=mix(4,9.7*history.k,smooth(p,.17,.93))
    return Rim(l,y-h,right,y+h,angle*(1-g),(old,y),radius)


def foundation(c,t,rim):
    # Both visible edges of the command come out of the selected state.
    # Initially the same piece of stock is involved. At rest the aperture is
    # completely outside the panel including the top-left shadow.
    if t>=953 or rim is None:return
    q=spine(t,913,946,.46,2.38,3.8)
    l,u,r,d=rim.extent()
    inset=11*(1-q)
    clip(c,mix(l+inset,0,q),mix(u+inset,148,q),
           mix(r-inset,2064,q),mix(d-inset,1224,q),mix(rim.radius,64,q))


def backing(c,source,target,position_t,via,goal,mode,dir,history,rim=None):
    if dir<0 or mode!="band":return
    p=position_t
    if rim is None:rim=outline(source,target,p,via,goal,history)
    # From a red selected field to the app's actual 9.5% white on glass.
    low=color(BLACK,0x96383C,.54)
    glass=smooth(p,.49,.87)
    a=mix(.65,.095,glass)
    tone=color(low,WHITE,glass)
    c.save()
    c.rotate(rim.angle,*rim.center)
    rect(c,rim.l,rim.u,rim.r,rim.d,ink(tone,a),rim.radius)
    c.restore()


def travel(c,t,source,target,position_t,via,goal,mode,dir=1):
    if mode=="off":return
    p=position_t
    x,y,k,ang=position(source,target,p,via,goal,dir)
    tone=local(mode,smooth(p,.19,.86))
    f=smooth(p,.27,.917)
    corner=smooth(p,.54,.91)
    body=skia.PathMeasure(svg(PAPER_BODY),False,3.8)
    pct=8.2/body.getLength()
    weight=mix((4.6 if mode=="tray" else 6.7)/k,1.53,p)
    at(c,x,y,k,ang)
    a=smooth(p,.56,.915)
    if a>.001:rect(c,-11,-11,11,11,ink(WHITE,.095*a),5.4)
    portion(c,PAPER_BODY,pct+f*(1-pct),tone,weight,1)
    portion(c,PAPER_FOLD,corner,tone,weight,1)
    c.restore()
