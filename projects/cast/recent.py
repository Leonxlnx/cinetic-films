"""The first two letters of the old line supply the start of the final word.
The two faces of a turning row have different text, the same material contact
and a small paper edge. All coordinates are native optical positions.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from plates import plate,REG,title_fill
from ink import *
from leaf import draw_grid
from curve_lens import as_paint
import numpy as np
import cv2
cv2.setNumThreads(1)

BEND=255.
LEFT=427.
TOP=188.
RIGHT=1493.
BOTTOM=322.

@lru_cache(1)
def passage():
    source=plate(2)
    target=words("Most recent first.",149,960,BEND,TITLE,1515)
    return source,target,source.part("fi"),target.part("fi")


def curve(t,nodes):
    if t<=nodes[0][0]:return nodes[0][1]
    if t>=nodes[-1][0]:return nodes[-1][1]
    for (a,y,p),(b,z,q) in zip(nodes,nodes[1:]):
        if t>b:continue
        d=b-a
        u=(t-a)/d
        return mix(y,z,u*u*(3-2*u))+d*u*(1-u)*((1-u)*p-u*q)


def contour(t):
    old,new,f,g=passage()
    a,b=f.center
    x,y=g.center
    # Clear both the ll on departure and the t of recent on the approach.
    # Peak horizontal speed is on the horizontal segment. The strong beat
    # at 1669.6 gets a short compression of the face at its new baseline.
    u=t-1653
    x1=curve(u,((0,a,0),(3,a-19,0),(6,580,67),(10,1008,117),
                (12,1191,62),(14,1251,4.2),(16,x,0)))
    y1=curve(u,((0,b,0),(1.6,b-18,-31),(3.8,135,-43),(5.7,104,0),
                (9,108,0),(11.3,106,0),(13,109,9),(15,182,68),
                (16.6,y+4.0,0),(18.7,y,0)))
    tilt=curve(u,((0,0,0),(3.0,-11,0),(6.1,-3,3),(10,3.8,1),
                  (13,8,0),(16.4,0,0)))
    swell=curve(u,((0,0,0),(4.5,.87,.168),(7.7,1.,0),(13,.54,-.15),(15.9,0,0)))
    press=math.sin(PI*phase(u,15.2,18.55))**2
    return x1,y1,tilt,1+.145*swell+.027*press,1+.081*swell-.079*press


def lead(c,t):
    _,_,q,r=passage()
    cx,cy,angle,k,h=contour(t)
    v=q.posed(cx,cy)
    p=smooth(t,1656,1666.35)
    col=color(INK,REG,p)
    v.draw(c,col,angle=angle,sx=k,sy=h)


def matte(c,side):
    old,new,_,_=passage()
    if not side:
        old.span(2,old.text.index("blanks")).draw(c,INK)
        old.part("blanks.").draw(c,REG)
    else:
        new.part("Most recent").draw(c,INK)
        new.part("rst.").draw(c,REG)


@lru_cache(12)
def films(side,scale):
    # Rasterize the exact contours including variable-font kerning. The stock
    # is transparent between glyphs, so this is strictly an ink operation.
    gain=max(1.,math.ceil((1.83*scale)*8.)/8.)
    w,h=round((RIGHT-LEFT)*gain),round((BOTTOM-TOP)*gain)
    bgra=np.zeros((h,w,4),np.uint8)
    panel=skia.Surface(bgra,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=panel.getCanvas()
    c.scale(w/(RIGHT-LEFT),h/(BOTTOM-TOP))
    c.translate(-LEFT,-TOP)
    matte(c,side)
    size=1./max(scale,.35)
    px=math.sqrt(max(0,(size*gain*.318)**2-.25))
    if px>.12:bgra=cv2.GaussianBlur(bgra,(0,0),px,sigmaY=px,borderType=cv2.BORDER_CONSTANT)
    return w,h,as_paint(bgra)


def turn_params(x):
    u=np.clip((x-LEFT)/(RIGHT-LEFT),0.,1.)
    # Catch both extremities together. The central twist tracks the airborne fi.
    z=u+.079*np.maximum(0,1-u/.17)**2-.089*np.maximum(0,(u-.82)/.18)**2
    return 1655.4+z*8.15,6.66,1.


def rotate(c,t):
    if t<1654:return matte(c,0)
    if t>1671:return matte(c,1)
    # Share a continuous axis with the previous line in both printed states.
    # The narrow face is a physical turn, with no alpha transition between texts.
    nx,ny=201,9
    x=np.linspace(LEFT,RIGHT,nx,dtype=np.float32)[None,:]
    d=(np.linspace(TOP,BOTTOM,ny,dtype=np.float32)-BEND)[:,None]
    shifts,length,way=turn_params(x)
    u=np.clip((t-shifts)/length,0,1)
    if u.max()<=0:return matte(c,0)
    if u.min()>=1:return matte(c,1)
    theta=PI*u*u*(3.-2.*u)
    k=np.cos(theta)
    z=np.sin(theta)
    light=np.clip(1.-.31*z**2+.075*z,0,1)
    a=round(c.getTotalMatrix().getScaleX()*32)/32
    for side in (0,1):
        cs=k*(-1 if side else 1)
        if cs.max()<.0001:continue
        samp=films(side,a)
        w,h,shader=samp
        f=1 if side==0 else -1
        # Both faces narrow to the same horizontal edge. No back-to-front raster.
        lam=np.maximum(cs,0.)
        local=f*d*z
        depth=1.+local/1660
        xy=np.empty((ny,nx,2),np.float32)
        xy[:,:,0]=x+way*(14.+.073*local)*z*z
        xy[:,:,1]=BEND+d*lam*depth-23*z*z
        opacity=np.clip((cs-.002)*18,0,1)
        m=np.rint(light*255).astype(np.uint32)
        paint=(np.rint(opacity*255).astype(np.uint32)<<24)|(m<<16)|(m<<8)|m
        draw_grid(c,xy,shader,np.broadcast_to(paint,(ny,nx)).ravel().tolist(),w,h)


def title(c,t):
    if t<=1653:return title_fill(c,t,False)
    if t>=1672:
        _,target,_,_=passage()
        target.part("Most recent").draw(c,INK)
        target.part("first.").draw(c,REG)
        return
    rotate(c,t)
    lead(c,t)


def overprint(lens,picture,f):
    """Use a shorter shutter on the fast title without shortening the one on the paper.
    The gap above the values is fixed stock in this interval. Both renders use
    the same 60 Hz time. Only the title region is exposed here a second time.
    """
    from exposure import plan,shutter,TO_CODE
    if not 1653<=f<=1672 or lens.quality=="point":return picture
    a,b=contour(f-.5),contour(f+.5)
    scale=lens.scale
    base=plan(f,scale,lens.quality)
    speed=max(40.,math.hypot(a[0]-b[0],a[1]-b[1]))*scale
    dt=min(.235,8.35/speed,base.shutter or .235)
    count=max(9 if speed>52 else 7,base.samples)
    l,r,d=round(345*scale),round(1575*scale),round(366*scale)
    region=picture[0:d,l:r]
    sums=lens.accum[0:d,l:r]
    work=lens.work[0:d,l:r]
    exposed=np.empty((d,r-l,4),np.uint8)
    stock=skia.Surface(exposed,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=stock.getCanvas()
    c.translate(-l,0)
    c.scale(scale,scale)
    for k,(offset,lut) in enumerate(shutter(count)):
        c.clear(argb(PAPER))
        title(c,f+offset*dt)
        lens.draws+=1
        if k==0:cv2.LUT(exposed,lut,dst=sums)
        else:
            cv2.LUT(exposed,lut,dst=work)
            cv2.add(sums,work,dst=sums)
    cv2.LUT(sums,TO_CODE,dst=region)
    return picture
