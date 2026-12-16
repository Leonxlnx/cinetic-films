"""Numerical checks of the material coordinate map and type landing.
No picture is rendered. The imaged sheet exists only as a texture here.
"""
from keep import *
from wetland import uv_sheet,Pressure
from focus import around
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
UNIT,UV=uv_sheet(39,25)
UV=np.asarray(UV)
INDICES=np.asarray(triangles(39,25)).reshape(-1,3)
gauge=cv.imread('assets/wet-glaze.png',cv.IMREAD_UNCHANGED)[...,3]
def area(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def deformed(f):
    t=f-IMPACT
    pressure=Pressure(t)
    raw=[pressure(u,v) for u,v in UNIT]
    if f<2076.:return np.asarray(raw)
    ptr=pull_cursor(f)
    front=lerp(W+7.,ptr.x,ease(f,2103.5,2108.,(.35,.03,.24,1.)))
    fold=Fold(f,ptr,front,ROW)
    return np.asarray([fold(x,y,u,v) for (x,y),(u,v) in zip(raw,UNIT)])
def signed(xy):
    a,b,c=np.transpose(xy[INDICES],(1,0,2))
    return area(c-a,b-a)
def probe(f):
    geom=deformed(f)
    measure=signed(geom)
    return dict(frame=round(f,3),negative=int((measure<=0.).sum()),
           minimum=round(float(measure.min()),3),average=round(float(measure.mean()),3))
def lifted_ink(f):
    y,w,face=print_shrink(f)
    shape=exchange.outline(face)
    l,t,r,b=tuple(shape.computeTightBounds())
    scale=w/(r-l)
    path=around(shape,scale*1.5)
    pts=np.asarray([pt for loop in path for pt in loop])
    return (pts-((l+r)*.5,(t+b)*.5))*scale+(X,y)
def covered(f):
    xy=deformed(f)
    vertices=xy[INDICES]
    uv=UV[INDICES]
    pts=lifted_ink(f)
    if f>2113.:
        ptr=pull_cursor(f)
        pts=pts[pts[:,0]<=ptr.x-2.]
    if not len(pts):return {}
    lower=pts.min(axis=0)
    upper=pts.max(axis=0)
    eligible=((vertices.max(axis=1)>=lower)&(vertices.min(axis=1)<=upper)).all(axis=1)
    alpha=np.zeros(len(pts))
    for (a,b,c),(r,s,t) in zip(vertices[eligible],uv[eligible]):
        det=area(b-a,c-a)
        if abs(det)<.00001:continue
        u=area(pts-a,c-a)/det
        v=area(b-a,pts-a)/det
        sel=(u>=0.)&(v>=0.)&(u+v<=1.)
        st=r+(s-r)*u[sel,None]+(t-r)*v[sel,None]
        tex=np.clip(np.round(st-.5).astype('i4'),(0,0),(1919,1079))
        val=gauge[tex[:,1],tex[:,0]]
        alpha[sel]=np.maximum(alpha[sel],val)
    return dict(frame=f,minimum=round(float(np.min(alpha)),2),miss=int((alpha<150).sum()),
            count=len(pts),first=np.round(pts[alpha.argmin()],3).tolist())
def run():
    frames=(2034.18,2036,2039,2043,2048,2056,2067,2076,2078,2080,2083,2086,2089,2092,2094,2097,2100,2104,2108,2114,2118,2124)
    jac=[probe(f) for f in frames]
    print('Direction',[(q['frame'],q['minimum']) for q in jac if q['minimum']<=.0])
    reserve=[covered(f) for f in (2076,2085,2093,2097,2100,2102,2105,2108,2109,2111,2113,2114,2115,2116,2117)]
    print('Exposed edges',[(q['frame'],q['minimum'],q['miss'],q['first']) for q in reserve if q and q['minimum']<220.])
    save('proofs/margins.json',dict(orientation=jac,reserve=reserve))
if __name__=="__main__":run()
