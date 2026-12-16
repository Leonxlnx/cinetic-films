"""Area of each shaped layer inside its moving diagonal aperture.
A shear changes x into x-y (Jacobian 1). Integrate the visible area along
this axis once per contour, then test opening curves without drawing frames.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import itertools,json
import numpy as np
from joins import mark
from shorten import *


class Integral:
    def __init__(self,contour,dx=540,density=6):
        dst=skia.Path()
        k=density
        mat=skia.Matrix.MakeAll(k,-k,k*dx,0,k,0,0,0,1)
        contour.transform(mat,dst)
        l,t,r,d=bounds(dst)
        l=math.floor(l)-2
        t=math.floor(t)-2
        d=math.ceil(d)+2
        r=math.ceil(r)+2
        clip=skia.Region(skia.IRect.MakeLTRB(l,t,r,d))
        reg=skia.Region()
        reg.setPath(dst,clip)
        change=np.zeros(r-l+1,np.float64)
        for rect in reg:
            change[rect.left()-l]+=rect.height()
            change[rect.right()-l]-=rect.height()
        self.x=np.arange(l,r+2,dtype=np.float64)/k
        self.a=np.cumsum(np.cumsum(np.r_[0.,change]))/(k*k)
        self.total=self.a[-1]
        self.first=self.x[1]
        self.last=self.x[-3]

    def __call__(self,x):
        return np.interp(x,self.x,self.a)


def path_data(t):
    _,g=opener_layout()
    head,mark_width,tail,icon=category_layout()
    u=np.array([spine(x,137,153,.48,2.2,2.84) for x in t])
    gg=list(g.letters())
    first=gg[0].center[0]
    scale=1+(mark_width*150/578.89/g.h-1)*u
    gg1=first+(icon-first)*u
    fields=[]
    for i,b in enumerate(gg):
        center=gg1+(b.center[0]-first)*scale
        qy=g.center[1]+(540-g.center[1])*u
        origin=center+540-qy
        extent=(b.w+b.h)*.5*scale+2
        z=np.array([smooth(x,144-i*2.23,153-i*2.23) for x in t])
        fields.append((origin,extent,z))
    return scale,fields


def score(t,red,glyph,axes,matrix):
    meter,fields=axes
    target=np.array([148,149,150,151,152])
    i=np.searchsorted(t,target)
    lengths=np.array(matrix,np.float64)
    left,start,peak,first,last,slice_amount=lengths.T[:,:,None]
    p=np.clip((t-start)/(164-start),0,1)
    q=last*peak/(first*(1-peak)+last*peak)
    j=np.where(p<=peak,q*(p/peak)**first,1-(1-q)*((1-p)/(1-peak))**last)
    edge=left+(950-left)*j
    sr=red(edge)
    total=sr.copy()
    g0=None
    for at,(center,extent,z) in enumerate(fields):
        hi=extent*(1-2*z*(slice_amount if at==0 else 1))
        lo=edge+17.62-center
        old=np.maximum(0,(glyph(hi/meter)-glyph(lo/meter))*meter*meter)
        if at==0:g0=old/(glyph.total*meter*meter)
        total+=old
    reveal=sr[:,i]/red.total
    shadow=g0[:,i]
    trough=np.min(total,axis=1)
    stiffness=np.mean(np.abs(np.diff(total,n=2,axis=1)),axis=1)
    # First brand reading. The keyword exits while a connected portion
    # of the mark gains pressure. Keep the low point brief and away from zero.
    loss=np.sum(((reveal-np.array([.055,.231,.57,.84,.996]))*
                   np.array([4.3,1.66,1.66,2.24,2.88]))**2,axis=1)
    loss+=.15*((trough-5000)/1860)**2
    loss+=.08*(stiffness/47)**2
    loss+=.69*((shadow[:,1]-.183)/.32)**2
    loss+=.16*((shadow[:,0]-.395)/.335)**2
    loss+=.06*(np.maximum(0,edge[:,i[-1]]-480)/148)**2
    loss+=.70*(np.maximum(0,shadow[:,2]-.07)/.19)**2
    loss+=.14*(np.maximum(0,540-edge[:,np.searchsorted(t,154)])/100)**2
    loss+=1.3*(np.maximum(0,921-edge[:,np.searchsorted(t,160)])/110)**2
    win=np.argsort(loss)[:5]
    return [dict(parameters=list(matrix[j]),loss=round(float(loss[j]),5),
                 trough=round(float(trough[j]),1),red=np.round(reveal[j],3).tolist(),
                 old=np.round(shadow[j],3).tolist(),edge=np.round(edge[j,i],2).tolist(),
                 full=float(edge[j,np.searchsorted(t,160)])) for j in win]


def search():
    _,g=opener_layout()
    initial=list(g.letters())[0]
    red=Integral(mark())
    glyph=Integral(initial.screenpath(),initial.center[1]-initial.center[0])
    t=np.arange(145,161.01,.25)
    axes=path_data(t)
    best=[]
    for left in (100,round(red.first)-28,round(red.first)-7):
        guard.budget(ROOT,10)
        matrix=list(itertools.product([left],[144.5,145.,145.5,146,146.5,147.],
                    [.34,.38,.42,.46,.50],[1.68,1.94,2.2,2.5,2.83],[2.5,2.78,3.06,3.45],[.8,.9,1.]))
        best.extend(score(t,red,glyph,axes,matrix))
    best=sorted(best,key=lambda q:q["loss"])
    compare=score(t,red,glyph,axes,[(205,148,.35,2.2,2.72,.55),(205,148,.35,2.2,2.72,1.)])
    print("extrema",red.first,red.last,"area",red.total,flush=True)
    print("lead",best[0],"residual",compare[0],flush=True)
    (ROOT/"review"/"mass.json").write_text(json.dumps(dict(best=best,compare=compare),indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    search()
