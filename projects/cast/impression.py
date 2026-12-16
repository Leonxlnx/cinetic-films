"""The active crease under an independent spatial reference. Only isolated
crops and numerical fit diagnostics. The production renderer never calls this.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,time
import numpy as np
import cv2
cv2.setNumThreads(1)
from PIL import Image,ImageDraw
from plates import *
from atlas import Sheet


CASES=((1621,2,1126,237),(1633,0,1084,581),(1643,1,807,767),(1648,1,714,765))
METHODS=("reference","point","flat","normal","soft")


def one(sample,method,scale):
    t,idx,cx,cy=sample
    p=phase(t,1601,1668)
    u=math.sin(PI*p)
    lean=.213+.077*u-.182*math.sin(PI*p*2.08)
    norm=math.hypot(lean,1)
    n=(-lean/norm,1/norm)
    y=mix(-305,1431,p)+48*u*u
    radius=63+112*u
    lhs=y-966*lean
    rhs=y+966*lean
    zoom=4 if method=="reference" else 1
    w,h=268,158
    sheet=Sheet(w*zoom,h*zoom)
    c=sheet.start(PAPER)
    c.save()
    c.resetMatrix()
    c.translate(w*zoom*.5,h*zoom*.5)
    c.scale(scale*zoom,scale*zoom)
    c.translate(-cx,-cy)
    outline=path([(-6,-8),(1926,-8),(1926,rhs),(-6,lhs)])
    c.clipPath(outline,skia.ClipOp.kIntersect,True)
    stamp=time.perf_counter()
    if idx==2:pressed_title(c,t,"A",y,n,radius,"bind",method)
    else:around(c,t,idx,"A",y,n,radius,method)
    c.restore()
    elapsed=(time.perf_counter()-stamp)*1000
    img=sheet.finish()[:,:,:3]
    if zoom>1:img=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
    return img,round(elapsed,2)


def main():
    renders=[]
    reports=[]
    for scale in (1.,.5):
        for j,sample in enumerate(CASES):
            guard.budget(ROOT,10)
            variants=[]
            for i,method in enumerate(METHODS):
                pic,duration=one(sample,method,scale)
                variants.append(pic)
                if i==0:continue
                reference=variants[0]
                mask=reference[:,:,1]
                band=cv2.morphologyEx(mask,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>=9
                error=cv2.absdiff(pic,reference).max(axis=-1)
                score=dict(scale=scale,t=sample[0],method=method,edge=round(float(error[band].mean()),2),
                           p95=round(float(np.percentile(error[band],95)),2),ms=duration)
                reports.append(score)
            if scale==1:renders.append(variants)
        print(scale,[(m,round(float(np.mean([s["edge"] for s in reports if s["scale"]==scale and s["method"]==m])),2))
                     for m in METHODS[1:]],flush=True)
    out=Image.new("RGB",(4*274+6,5*179+6),(52,52,53))
    labels=ImageDraw.Draw(out)
    for i,variants in enumerate(renders):
        for j,pic in enumerate(variants):
            loc=6+i*274,6+j*179
            out.paste(Image.fromarray(pic[:,:,::-1]),loc)
            labels.text((loc[0]+1,loc[1]+160),f"{CASES[i][0]}   {METHODS[j]}",fill=(225,223,221))
    folder=ROOT/"review"
    out.save(folder/"impression.png")
    (folder/"impression.json").write_text(json.dumps(reports,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
    from purity import Camera,seam,draw
    cam=Camera(draw=draw)
    for f in (948,966,1590,2581):
        print("seam",seam(cam,f),flush=True)
