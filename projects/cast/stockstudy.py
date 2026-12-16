"""Alias, density and contrast of the unfolding invitation.
Isolate a single printed range beside each moving counter. Compare with
a denser spatial integration of actual glyph edges on the same ruled surface.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,statistics,time
import cv2
cv2.setNumThreads(1)
import numpy as np
from PIL import Image,ImageDraw
from letterpress import movements,path_at,site
from spool import open_run
from ink import *


TESTS=[(1932.24,2,-1),(1934.65,1,1),(1936.15,0,1),(2374.43,2,1)]
FILTERS=[(0,"wide"),(.185,"wide"),(.23,"wide"),(.267,"wide"),(.306,"wide"),(.344,"wide"),(.28,"narrow")]


def parameters(f,idx,sign):
    second=f>2244
    slots=list(movements(f,second,"leaflet"))
    i,a,b,first,last,s,p,col,d,k=slots[idx]
    if s<=.001:off=site(a)-site(b)
    elif s>=.999:off=np.zeros(2,np.float32)
    else:_,off,_=path_at(a,b,i,s)
    return (first if sign<0 else last,b.center[0],off,sign,d,col,p)


def view(render,origin,scale,dim,method):
    x,y=origin
    w,h=dim
    buff=np.empty((h,w,4),np.uint8)
    s=skia.Surface(buff,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=s.getCanvas()
    c.clear(argb(SNOW))
    c.scale(scale,scale)
    c.translate(-x,-y)
    open_run(c,*render,aperture=method[0],kind=method[1])
    return buff[:,:,:3].copy()


def probe(item,magnification):
    render=parameters(*item)
    pos=view(render,(0,0),1,(1920,1080),(0,"wide"))
    yy,xx=np.where(np.min(pos,axis=-1)<248)
    if not xx.size:raise ValueError((item,render[-1]))
    a=.34 if item[2]<0 else .66
    w=260
    h=178
    pitch=(int(mix(int(xx.min()),int(xx.max()),a)-w/2/magnification),int((yy.min()+yy.max())*.5-h/2/magnification))
    truth=view(render,pitch,4*magnification,(4*w,4*h),(-1,"wide"))
    fine=cv2.resize(truth,(w,h),interpolation=cv2.INTER_AREA)
    images=[fine]
    measures=[]
    for method in FILTERS:
        start=time.perf_counter()
        sample=view(render,pitch,magnification,(w,h),method)
        ms=1000*(time.perf_counter()-start)
        images.append(sample)
        err=cv2.absdiff(sample,fine).max(axis=-1)
        support=np.min([sample.min(axis=-1),fine.min(axis=-1)],axis=0)<249
        edge=cv2.morphologyEx(fine.min(axis=-1),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>=9
        signature=float((250.-sample).sum()/(250.-fine).sum()-1)
        measures.append(dict(test=item,place=list(pitch),magnification=magnification,filter=method,
                             text=render[0].text,ms=round(ms,2),error=round(float(err[support].mean()),3),
                             edge=round(float(err[edge].mean()),3),peak=int(np.max(err)),
                             p95=float(np.percentile(err[edge],95)),weight=round(100*signature,4)))
    return images,measures


def review(key):
    guard.budget(ROOT,10)
    path=ROOT/"review"
    history=[]
    for scale in (1.,.5):
        cases=[]
        for item in TESTS:
            guard.budget(ROOT,10)
            images,metrics=probe(item,scale)
            cases.append(images)
            history.extend(metrics)
        def ave(v):return round(float(np.mean(v)),3)
        scores=[]
        for method in FILTERS:
            d=[e for e in history if e["filter"]==method and e["magnification"]==scale]
            scores.append((ave([e["edge"] for e in d]),ave([e["p95"] for e in d]),method,ave([abs(e["weight"]) for e in d])))
        print(scale,sorted(scores),flush=True)
        if scale!=1:continue
        show=[0,1]+[FILTERS.index(q[2])+1 for q in sorted(scores)[:2] if q[2][0]>0]
        board=Image.new("RGB",(4*267+7,len(show)*202+7),(46,46,46))
        labels=ImageDraw.Draw(board)
        for i,col in enumerate(cases):
            for j,z in enumerate(show):
                loc=(7+i*267,7+j*202)
                pic=col[z]
                label="4× reference" if z==0 else f"{FILTERS[z-1][0]}   {FILTERS[z-1][1]}"
                board.paste(Image.fromarray(pic[:,:,::-1]),loc)
                labels.text((loc[0]+2,loc[1]+180),f"{TESTS[i][0]}  ·  "+label,fill=(229,226,223))
        board.save(path/(key+".png"))
    (path/(key+".json")).write_text(json.dumps(history,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    if "with-join" in sys.argv:
        from joins import grade
        grade()
    review("stock")
