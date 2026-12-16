"""Pure outline checks for the volatile exchanges. No picture or sequence output."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

import json
from counter import contact,when,path_at,spine,site
from last import *
import numpy as np
from scipy.spatial import cKDTree


def vertices(geom):
    pts=[]
    for typ,seq in geom:
        if int(typ)!=5:pts.append((seq[-1].x(),seq[-1].y()))
    return np.array(pts)


def transit(second):
    first=when(second)
    stop=first+(31 if second else 21)
    k=(stop-first)/21
    minimum=[(1e4,0),(1e4,0),(1e4,0)]
    crosses=[]
    speed=[]
    centers=[]
    for t in np.arange(first,stop+.1,.25):
        shapes=[]
        traces=[]
        mid=[]
        for i,(src,dst,left,right) in enumerate(contact(second)):
            p=spine((t-first)/k,(.00,1.04,1.7)[i],(14.1,14.8,15.2)[i],.52,2.1,2.81)
            face,offset,h=path_at(src,dst,i,p)
            shapes.append(face)
            traces.append(vertices(face))
            mid.append((offset+site(dst)).tolist())
        centers.append(mid)
        for j,(a,b) in enumerate(((0,1),(1,2),(0,2))):
            a0,a1=traces[a],traces[b]
            d0=np.maximum(0,np.maximum(a0.min(0)-a1.max(0),a1.min(0)-a0.max(0)))
            if np.linalg.norm(d0)>minimum[j][0]:continue
            val,ix=cKDTree(a0).query(a1,workers=1)
            dist=float(val.min())
            if dist<minimum[j][0]:minimum[j]=(round(dist,3),float(t))
            if dist<2.1:
                op=skia.Op(shapes[a],shapes[b],skia.PathOp.kIntersect_PathOp)
                if not op.isEmpty():crosses.append((float(t),a,b,list(bounds(op))))
    speed=np.linalg.norm(np.diff(np.array(centers),axis=0),axis=-1)*4
    return dict(first=first,last=stop,minimum=minimum,overlap=crosses,max_px_per_frame=np.round(speed.max(0),3).tolist())


def footprint():
    ans={}
    q0=key_run()
    ans["typed"]=q0.box
    for value in (False,True):
        a,b=out_text(value)
        label="second" if value else "first"
        ans[label]=dict(rows=[a.box,b.box],gap=b.box[1]-a.box[3],type=a.size)
    ans["cursor"]=rewind_x()-out_text(False)[0].box[2]
    red,white=original("raycast-wordmark-dark.svg")
    def mapped(rectangle):
        l,t,r,d=bounds(red)
        end=bounds(white)[2]
        k=FILM_WIDTH/(end-l)
        return [[round(960+k*(x-(l+end)/2),5),round(540+k*(y-(t+d)/2),5)] for x,y in rectangle]
    outer=[bounds(red)[:2],(bounds(white)[2],bounds(red)[3])]
    ans["signature"]=mapped(outer)
    return ans


def main():
    report={"travel":[]}
    for sec in (False,True):
        guard.budget(ROOT,10)
        out=transit(sec)
        print(out["minimum"],len(out["overlap"]),out["max_px_per_frame"],flush=True)
        report["travel"].append(out)
    report["art"]=footprint()
    print(report["art"],flush=True)
    (ROOT/"review"/"outline-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
