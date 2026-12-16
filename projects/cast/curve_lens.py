"""Optical coverage of the coloured stock on a rolling edge.
The face is freshly typeset at its original registration. Its small-print
depth and specular cut are in premultiplied colour before projection.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import cv2
cv2.setNumThreads(1)
import numpy as np
from sensors import magnification
from ink import *


def as_paint(bgra):
    image=skia.Image.fromarray(bgra,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType,copy=True)
    opt=skia.SamplingOptions(skia.FilterMode.kLinear)
    tile=skia.TileMode.kDecal
    return skia.Paint(Shader=image.makeShader(tile,tile,opt),AntiAlias=True)


@lru_cache(4)
def press_run(i,variant,extra=1):
    from plates import plate,pause_ink
    q=plate(i)
    l,u,r,d=q.box
    x,y=math.floor(l-7),math.floor(u-7)
    w=math.ceil(r+7)-x
    h=math.ceil(d+7)-y
    factor=1.64
    W0,H0=math.ceil(w*factor)*extra,math.ceil(h*factor)*extra
    field=np.zeros((H0,W0,4),np.uint8)
    panel=skia.Surface(field,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    target=panel.getCanvas()
    target.scale(factor*extra,factor*extra)
    target.translate(-x,-y)
    pause_ink(target,i,variant)
    return W0,H0,x,y,factor*extra,field


def gaussian(source,spread,angle,cosine):
    extra=max(0,(1./(cosine*cosine)-1.))
    x=math.sqrt(max(0,(1+extra*angle*angle)*spread*spread-.25))
    y=math.sqrt(max(0,(1+extra*(1-angle*angle))*spread*spread-.25))
    if max(x,y)<.125:return source
    def support(z):return 2*math.ceil(3.13*z)+1 if z>.125 else 1
    return cv2.GaussianBlur(source,(support(x),support(y)),x,sigmaY=y,borderType=cv2.BORDER_CONSTANT)


@lru_cache(6)
def fields(i,variant,pix,angle,intensity):
    w,h,x,y,k,source=press_run(i,variant)
    spread=k*intensity/pix
    prepared=tuple(gaussian(source,spread,angle,gain) for gain in (1.,.57,.235))
    return w,h,x,y,k,prepared,as_paint(prepared[0])


def focus(c,i,variant,base,normal,radius,method="normal",articulation="roll"):
    if method=="point":
        from plates import surface_skin
        return surface_skin(i,variant)
    if method=="reference":
        w,h,x,y,k,source=press_run(i,variant,3)
        return w,h,x,y,k,as_paint(source)
    scale=max(.16,round(magnification(c)*32)/32.)
    # Use a few rulings for the out-of-plane support. The exact normal drives
    # the interpolation continuously in space as the material turns.
    # The support of each run remains fixed as it reaches the rolling lip.
    # This avoids any discrete filter switch in the middle of a letter.
    angle=(.286,.359,.137)[i]
    intensity=.306 if method!="soft" else .344
    w,h,x,y,k,images,simple=fields(i,variant,scale,angle,intensity)
    if method=="flat":return w,h,x,y,k,simple
    u=(x-960+(np.arange(w,dtype=np.float32)+.5)/k)*normal[0]
    v=(y-base+(np.arange(h,dtype=np.float32)+.5)/k)*normal[1]+radius
    if u.min()+v.min()>1.62*radius or u.max()+v.max()<.16*radius:return w,h,x,y,k,simple
    # A subframe supplied by numpy can promote a complete field to double.
    shape=np.asarray((u[None,:]+v[:,None])/radius,dtype=np.float32)
    if articulation=="roll":
        d=np.cos(np.clip(shape,0,PI*.5))
    else:
        z=np.clip(shape,0,1)
        theta=z+(PI/2-1)*z*z
        d=np.cos(theta)*(1+2*(PI/2-1)*z)
        if articulation=="half":d=.42+.58*d
    if d.min()>.945:return w,h,x,y,k,simple
    t=np.clip((1-d)/.43,0,1)
    first=cv2.blendLinear(images[0],images[1],1-t,t)
    if d.min()<.57:
        s=np.clip((.57-d)/.335,0,1)
        first=cv2.blendLinear(first,images[2],1-s,s)
    return w,h,x,y,k,as_paint(first)
