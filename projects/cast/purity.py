"""Sparse optical diagnostics and a numerical pass over the exposure recipe.
No frame sequences. Only the measurements and the private poster studies persist.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import collections,json,math,time
import cv2
cv2.setNumThreads(1)
import numpy as np
from PIL import Image,ImageDraw
from exposure import Camera,plan,resting,REST,STEPS
from last import signature_film
from ink import W,H
from pressure import geometry


def table(mode):
    scale=.5 if mode=="preview" else 1.
    histogram=collections.Counter()
    count=0
    area=0
    total=0
    for f in range(2700):
        record=plan(f,scale,mode)
        if resting(f) is not None and resting(f)!=f:
            histogram[0]+=1
            continue
        if record.samples!=1:
            l,u,r,d=record.box
            assert 0<=l<r<=W*scale and 0<=u<d<=H*scale,(f,record)
            area+=(record.samples-1)*(r-l)*(d-u)
            total+=(record.samples-1)*W*H*scale*scale
            assert 0<record.shutter<.5,(f,record)
        histogram[record.samples]+=1
        count+=record.samples
    assert sum(histogram.values())==2700
    info=dict(mode=mode,hist=dict(histogram),draws=count,integrated=round(area/total,3))
    print(info,flush=True)
    return info


def draw(c,t):
    signature_film(c,t,mode="leaflet")


def seam(cam,f):
    aperture=plan(f)
    if aperture.samples==1:
        return dict(f=f,clear=True)
    x,y,r,d=aperture.box
    delta=.5*aperture.shutter
    a=cam.expose(f-delta).copy()
    b=cam.expose(f+delta)
    residual=cv2.absdiff(a,b).max(axis=-1)
    total=int(np.count_nonzero(residual))
    inside=residual[y:d,x:r]
    edges={"top":inside[:2] if y>0 else None,"bottom":inside[-2:] if d<H else None,
           "left":inside[:,:2] if x>0 else None,"right":inside[:,-2:] if r<W else None}
    border={k:dict(peak=int(v.max()),visible=int((v>6).sum())) for k,v in edges.items() if v is not None}
    residual[y:d,x:r]=0
    outside=int(np.count_nonzero(residual))
    return dict(f=f,shutter=round(aperture.shutter,4),rect=aperture.box,changed=total,
                border=border,outside=outside,visible=int((residual>6).sum()),peak=int(residual.max()))


def checks():
    poses=(146,658,712,814,999,1162,1459,1590,1636,1879,1934,2054,2203,2374,2581)
    records={"mode":[table(mode) for mode in ("preview","master")]}
    cam=Camera(draw=draw)
    boundary=[]
    for f in poses:
        guard.budget(ROOT,10)
        result=seam(cam,f)
        boundary.append(result)
        if "border" in result and any(v["visible"] for v in result["border"].values()):print("crosses border",result)
    records["support"]=boundary
    static=[]
    for x,y in ((164,237),(541,579),(1394,1412),(1477,1486),(1537,1571),(2441,2483)):
        guard.budget(ROOT,10)
        a=cam.expose(x).copy()
        b=cam.expose(y)
        delta=cv2.absdiff(a,b)
        stat=dict(first=x,last=y,changed=int(np.count_nonzero(delta)),max=int(delta.max()))
        static.append(stat)
        if stat["changed"]:print("moved",stat,flush=True)
    records["rest"]=static
    (ROOT/"review"/"exposure-footprints.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    print("checked",len(boundary),"bounds and",len(static),"still poses",flush=True)


def candidates():
    poses=(191,562,646,723,948,976,1160,1331,1636,1879,1934,2449)
    cam=Camera(480,270,"preview",draw)
    out=Image.new("RGB",(3*488+8,4*291+8),(53,53,54))
    labels=ImageDraw.Draw(out)
    for i,f in enumerate(poses):
        guard.budget(ROOT,10)
        cam.frame(f)
        where=(8+i%3*488,8+i//3*291)
        out.paste(cam.sheet.image(),where)
        labels.text((where[0]+1,where[1]+272),f"{f}   {f/60:.2f}",fill=(225,223,221))
    out.save(ROOT/"review"/"candidates.jpg",quality=95,subsampling=0)
    print("poster studies",len(poses),flush=True)


if __name__=="__main__":
    geometry()
    checks()
    candidates()
