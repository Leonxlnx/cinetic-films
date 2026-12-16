"""Conservation of ink in an expanding word.

Sample the true glyph coverage with a low discrepancy sequence, then transport
the same measure into the two lines. A cohort remains spatially coherent all
the way across the figure. A point is only a quadrature sample, never a sprite.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from message import *
import numpy as np
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)


@lru_cache(maxsize=3)
def offsets(n):
    k=np.arange(n,dtype=np.float64)+.5
    # Irrational phase offsets keep even densely packed ink free of a raster pattern.
    return k,((k*.7548776662466927)%1-.5).astype("float32"),((k*.5698402909980532)%1-.5).astype("float32")


def quadrature(q,n,res=3):
    left,top,right,bottom=q.box
    w=math.ceil((right-left)*res)+6
    h=math.ceil((bottom-top)*res)+6
    x0=left-3/res
    y0=top-3/res
    arr=np.zeros((h,w,4),dtype=np.uint8)
    s=skia.Surface(arr,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=s.getCanvas()
    c.scale(res,res)
    c.translate(-x0,-y0)
    q.draw(c)
    alpha=arr[:,:,3].ravel()
    valid=np.flatnonzero(alpha)
    mass=np.cumsum(alpha[valid],dtype=np.float64)
    k,j1,j2=offsets(n)
    ix=valid[np.searchsorted(mass,k*(mass[-1]/n))]
    a=np.empty((n,2),dtype=np.float32)
    a[:,0]=x0+(ix%w+.5+j1*.93)/res
    a[:,1]=y0+(ix//w+.5+j2*.93)/res
    return a,float(mass[-1]/(255*res**2))


def bisect(x,y):
    # Minimize displacement locally: select the shared direction along which
    # both distributions have high variance, then pair their equal-mass halves.
    a,b=x.reshape(1,-1,2),y.reshape(1,-1,2)
    while a.shape[1]>2:
        mid=a.shape[1]//2
        a0=a-a.mean(axis=1,keepdims=True)
        b0=b-b.mean(axis=1,keepdims=True)
        def spread(z):
            s1,s2=z[:,:,0],z[:,:,1]
            return np.stack(((s1*s1).mean(1),(s2*s2).mean(1),
                             .5*((s1+s2)**2).mean(1),.5*((s1-s2)**2).mean(1)),axis=1)
        opt=np.argmax(spread(a0)*spread(b0),axis=1)
        dirs=np.array(((1,0),(0,1),(1,1),(1,-1)),dtype=np.float32)[opt]
        def split_pair(z):
            k=z[:,:,0]*dirs[:,0:1]+z[:,:,1]*dirs[:,1:2]
            order=np.argpartition(k,mid,axis=1)
            return np.take_along_axis(z,order[:,:,None],axis=1).reshape(-1,mid,2)
        a,b=split_pair(a),split_pair(b)
    arrow=((a[:,1]-a[:,0])*(b[:,1]-b[:,0])).sum(axis=1)<0
    b[arrow]=b[arrow,::-1]
    return a.reshape(-1,2),b.reshape(-1,2)


def columns(x,y,tilt=False):
    def sort(z):
        direction=z[:,0]+z[:,1]*(.205 if tilt else 0)
        q=z[np.argsort(direction)].reshape(256,-1,2)
        order=np.argsort(q[:,:,1],axis=1)
        return np.take_along_axis(q,order[:,:,None],axis=1).reshape(-1,2)
    return sort(x),sort(y)


@lru_cache(9)
def map_ink(src,dst,tech,n=131072):
    u,wa=quadrature(src,n)
    v,wb=quadrature(dst,n)
    if tech=="grid":u,v=bisect(u,v)
    elif tech=="column":u,v=columns(u,v)
    elif tech=="rake":u,v=columns(u,v,True)
    else:raise ValueError(tech)
    a=u[:,0].copy()
    b=u[:,1].copy()
    dx=(v[:,0]-a).copy()
    dy=(v[:,1]-b).copy()
    z=(v[:,0]-dst.center[0])/dst.w
    z0=(v[:,1]-dst.center[1])/dst.h
    return a,b,dx,dy,z,z0,wa,wb


def field(px,py,area,motion,tech,k=1.27):
    sigma=.7+(3.16 if tech=="grid" else 2.45)*motion
    pad=math.ceil(sigma*3.1)
    x0=math.floor(float(px.min()))-pad
    y0=math.floor(float(py.min()))-pad
    w=math.ceil((float(px.max())-x0+pad)*k)+2
    h=math.ceil((float(py.max())-y0+pad)*k)+2
    x=((px-x0)*k).astype(np.int32)
    y=((py-y0)*k).astype(np.int32)
    a=np.bincount(y*w+x,minlength=w*h).astype(np.float32).reshape(h,w)
    a=cv2.GaussianBlur(a,(0,0),sigma*k,borderType=cv2.BORDER_CONSTANT)
    a*=area*(k*k)/len(px)
    return a,x0,y0


def body_image(tone,mass,flight,tech):
    # Density is resolved into a cohesive, anti-aliased surface and a very short bevel.
    threshold=mix(.485,.225,flight)
    delta=mix(.373,.092,flight)
    alpha=np.clip((mass-(threshold-delta))*(.5/delta),0,1)
    alpha=alpha*alpha*(3-2*alpha)
    if flight>.008:
        shade=cv2.Sobel(mass,cv2.CV_32F,0,1,ksize=3,scale=.65)
        shade+=cv2.Sobel(mass,cv2.CV_32F,1,0,ksize=3,scale=.27)
        shade=np.clip(shade,-.4,1)*flight
        shade=shade*np.where(shade>0,47.,17.).astype("float32")
    else:shade=0
    out=np.empty((*mass.shape,4),np.uint8)
    out[:,:,3]=(alpha*255+.5).astype(np.uint8)
    for j,col in enumerate(split(tone)[::-1]):
        out[:,:,j]=(np.clip(col+shade,0,255)*alpha+.5).astype(np.uint8)
    return skia.Image.fromarray(out,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType,copy=True)


def liquid(c,src,dst,s,i,tech="grid",ink_scale=1.27):
    if s<.002:return src.draw(c,INK)
    if s>.998:return dst.draw(c,INK)
    x0,y0,dx,dy,u,v,area0,area1=map_ink(src,dst,tech)
    m=math.sin(PI*s)
    # Local rates depend on the destination letter's actual distance along the line.
    speed=(.153*u-.025*v)*m*(1 if i==0 else -1)
    local=s+speed
    bow=4*local*(1-local)
    mx=(-45,61,73)[i]
    my=(-37,-52,65)[i]
    px=x0+dx*local+bow*(mx+19*v)
    py=y0+dy*local+bow*(my+(-29,21,-24)[i]*u+23*u*u)
    tint=(.34,1.,.96)[i]*m**1.25
    tone=color(INK,REDINK,tint)
    area=(mix(math.sqrt(area0),math.sqrt(area1),s)**2)*(1+.31*m)
    mass,x,y=field(px,py,area,m,tech,ink_scale)
    plate=body_image(tone,mass,m,tech)
    c.save()
    c.translate(x,y)
    c.scale(1/ink_scale,1/ink_scale)
    c.drawImage(plate,0,0,skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()


def hydrodynamic(px,py,dx,dy,motion,area,s,method,k=1.1):
    """Finite thickness of moving ink. Two offset legs give the stream continuity.
    The second density scale suppresses artificial tears from separated quadrature bins.
    """
    tangent=motion**1.36
    reach=(.043 if method=="smear" else .019)*tangent
    tangent2=math.sqrt(max(0,motion))
    sigma=.68+(7.6 if method=="smear" else 10.3)*tangent2
    pad=math.ceil(sigma*3.1)
    extx=reach*float(np.max(np.abs(dx)))
    exty=reach*float(np.max(np.abs(dy)))
    x0=math.floor(float(px.min())-extx)-pad
    y0=math.floor(float(py.min())-exty)-pad
    w=math.ceil((float(px.max())-x0+extx+pad)*k)+2
    h=math.ceil((float(py.max())-y0+exty+pad)*k)+2
    def leg(z):
        x=((px-x0+dx*z)*k).astype(np.int32)
        y=((py-y0+dy*z)*k).astype(np.int32)
        return np.bincount(y*w+x,minlength=w*h).astype(np.float32).reshape(h,w)
    a=leg(0)
    if reach>.001:
        a=(a+leg(-reach)+leg(reach))*(1./3.)
    a*=area*(k*k)/len(px)
    u=cv2.GaussianBlur(a,(0,0),sigma*k,borderType=cv2.BORDER_CONSTANT)
    if tangent2>.34:
        b=cv2.GaussianBlur(a,(0,0),sigma*k*.54,borderType=cv2.BORDER_CONSTANT)
        u=u*.78+b*.22
    # The target stroke has a smaller width than the original g. Open the ink
    # only in flight, then gather it again as it meets the paper.
    threshold=mix(.492,.165,tangent2)*(1-.24*s*tangent2)
    delta=.38/(1+sigma*.81)
    alpha=np.clip((u-threshold+delta)*(.5/delta),0,1)
    alpha=alpha*alpha*(3-2*alpha)
    nx=cv2.Sobel(u,cv2.CV_32F,1,0,ksize=3,scale=sigma*.39)
    ny=cv2.Sobel(u,cv2.CV_32F,0,1,ksize=3,scale=sigma*.39)
    spec=np.clip((nx*.29+ny*.49+1)/np.sqrt(1+nx*nx+ny*ny),0,1.15)
    sheen=(np.maximum(0,(spec-.91)/.24)**3)*43*motion
    return alpha,sheen,x0,y0


def rubber(c,src,dst,s,i,method="smear"):
    if s<.002:return src.draw(c,INK)
    if s>.998:return dst.draw(c,INK)
    a,b,dx,dy,u,v,area0,area1=map_ink(src,dst,"grid")
    m=math.sin(PI*s)
    local=s+.095*u*m*(1 if i==0 else -1)
    z=4*local*(1-local)
    px=a+dx*local+z*((-33,61,72)[i]+9*v)
    py=b+dy*local+z*((-38,-65,74)[i]+(-18,20,-21)[i]*u+23*u*u)
    tone=color(INK,REDINK,m**1.6*(.45,1.,.98)[i])
    area=(mix(math.sqrt(area0),math.sqrt(area1),s)**2)*(1+.29*m)
    k=1.18
    alpha,shine,x,y=hydrodynamic(px,py,dx,dy,m,area,s,method,k)
    out=np.empty((*alpha.shape,4),np.uint8)
    out[:,:,3]=(alpha*255+.5).astype(np.uint8)
    for j,col in enumerate(split(tone)[::-1]):
        out[:,:,j]=(np.clip(col+shine,0,255)*alpha+.5).astype(np.uint8)
    image=skia.Image.fromarray(out,skia.kBGRA_8888_ColorType,skia.kPremul_AlphaType,copy=True)
    c.save()
    c.translate(x,y)
    c.scale(1/k,1/k)
    c.drawImage(image,0,0,skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()


def transport(c,t,second=False,tech="grid"):
    anchor=when(second)
    end=2388 if second else 1943
    if t<anchor+1:return arc_insert(c,t,second)
    if t>=end:return destination(c,t,second)
    a,b=out_text(second)
    prefix,value,*_=parts(second)
    gs=tuple(key_run().letters())
    paths=(prefix,value,b)
    for i in (0,1,2):
        start=anchor+(.1,1.,1.45)[i]
        finish=end+(-1.,-.6,0.)[i]
        s=spine(t,start,finish,.48,2.31,2.99)
        if tech in ("smear","pool"):rubber(c,gs[i],paths[i],s,i,tech)
        else:liquid(c,gs[i],paths[i],s,i,tech)
    marker(c,b,smooth(t,end-5,end))


def study(c,t,second=False,tech="grid"):
    c.clear(argb(SNOW))
    compose(c,0,0,W,H,0,1.30)
    transport(c,t,second,tech)
