"""A footprint in projected space for a rotating strip of ink.
This operates only on the newly typeset contour's alpha, before surface light.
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
from ink import *


def texture(a):
    alpha=np.ascontiguousarray(a,dtype=np.uint8)
    rgba=np.broadcast_to(alpha[:,:,None],(*alpha.shape,4)).copy()
    img=skia.Image.fromarray(rgba,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType,copy=True)
    opt=skia.SamplingOptions(skia.FilterMode.kLinear)
    decal=skia.TileMode.kDecal
    return skia.Paint(Shader=img.makeShader(decal,decal,opt),AntiAlias=True)


def mask(q,w,h,gain=1,x=0,y=0):
    field=np.zeros((h,w,4),np.uint8)
    s=skia.Surface(field,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=s.getCanvas()
    c.scale(gain,gain)
    c.translate(-x,-y)
    q.draw(c,WHITE)
    return field[:,:,3].copy()


def magnification(c):
    m=c.getTotalMatrix()
    return max(.06,math.hypot(m.getScaleX(),m.getSkewY()))


def sample(xy,u,v):
    """Point on the exact pair of triangles used by the rendered face."""
    rows,cols=xy.shape[:2]
    x=clamp(u)*(cols-1)
    y=clamp(v)*(rows-1)
    i,j=min(int(x),cols-2),min(int(y),rows-2)
    a=x-i
    b=y-j
    if a+b<=1:
        return (1-a-b)*xy[j,i]+a*xy[j,i+1]+b*xy[j+1,i]
    return (a+b-1)*xy[j+1,i+1]+(1-a)*xy[j+1,i]+(1-b)*xy[j,i+1]


@lru_cache(5)
def single(text,style,face_size):
    q=words(text,face_size,0,0,style)
    pad=round(face_size*.016)+3
    x=max(4,math.ceil(q.w)+pad*2)
    y=max(4,math.ceil(q.h)+pad*2)
    return x/q.w,y/q.h,x,y,mask(q,x,y,x=-x*.5,y=-y*.5)


@lru_cache(16)
def thin(text,style,face_size,extent):
    ax,ay,x,y,a=single(text,style,face_size)
    if extent<x:
        a=cv2.resize(a,(extent,y),interpolation=cv2.INTER_AREA)
    return texture(a)


def cross_section(c,q,source,angle):
    """Retain the full top and bottom contours. Integrate across the axis
    progressively hidden by the view, down to a single column if necessary.
    """
    ax,ay,x,y,_=single(q.text,q.run.style,source)
    ratio=source/q.size
    target=max(.001,math.cos(angle))*magnification(c)
    n=max(1,min(x,round(x*1.52*target/ratio)))
    return ax,ay,n,y,thin(q.text,q.run.style,source,n)


def footprint(xy,width,pix):
    # The extent of a column, measured along the direction perpendicular to
    # a ruling on the paper. A slanted line has a shorter visible width.
    mid=xy[len(xy)//2]
    tangent=np.gradient(mid,axis=0)
    v=xy[-1]-xy[0]
    inv=1/np.maximum(np.linalg.norm(v,axis=1),1.e-5)
    normal=(tangent[:,0]*v[:,1]-tangent[:,1]*v[:,0])*inv
    density=np.maximum(np.abs(normal),1.e-6)*(len(mid)-1)*pix/width
    col=np.arange(width,dtype=np.float32)+.5
    grid=np.linspace(0,width,len(mid),dtype=np.float32)
    return 1/np.interp(col,grid,density)


@lru_cache(28)
def row_sums(q,rows):
    """Integral along x. Store the axis with small strides so that each
    lookup reads one contiguous column, even for the radial portions."""
    from counter import sleeve
    w,h,x,y,k,_=sleeve(q)
    a=mask(q,w,h,k,x,y)
    if rows>.01:
        n=1+2*math.ceil(3*rows)
        a=cv2.GaussianBlur(a,(1,n),0,sigmaY=rows,borderType=cv2.BORDER_CONSTANT)
    field=np.empty((w+1,h),np.int32)
    field[0]=0
    np.cumsum(a.T,axis=0,dtype=np.int32,out=field[1:])
    return field


@lru_cache(12)
def immaculate(q):
    from counter import sleeve
    w,h,x,y,k,_=sleeve(q)
    a=mask(q,w*2,h*2,k*2,x,y)
    return texture(a),w*2,h*2


def local_texture(c,q,coords,target,kind="wide"):
    from counter import sleeve
    w,h,x,y,k,shader=sleeve(q)
    if target==-1:return immaculate(q)
    if target<=0:return shader,w,h
    pix=magnification(c)
    span=footprint(coords,w,pix)
    sigma=min(2.4,round(16*math.sqrt(max(0,(k*target/pix)**2-.25)))/16)
    if kind=="narrow":sigma=0.
    # A bilinear lookup and the rendered vector edge supply one half texel
    # in quadrature. Match any remaining variance with adjacent odd kernels.
    variance=np.clip((span*target)**2-.25,0,44)
    radius=np.floor((np.sqrt(1+12*variance)-1)*.5).astype(np.int32)
    part=(variance-radius*(radius+1)/3)*(1.5/(radius+1))
    C=row_sums(q,sigma)
    ix=np.arange(w,dtype=np.int32)
    def box(r,opacity):
        upper=np.minimum(w,ix+1+r)
        lower=np.maximum(0,ix-r)
        counts=(C[upper]-C[lower]).astype(np.float32)
        return counts*((opacity/(2*r+1)).astype(np.float32)[:,None])
    result=box(radius,1-part)
    result+=box(radius+1,part)
    output=np.clip(np.rint(result.T),0,255).astype(np.uint8)
    return texture(output),w,h
