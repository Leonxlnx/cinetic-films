"""Numerical collision assay for the relayed words. Does not rasterize a frame.

We use a no-draw Skia coordinate context. Type.draw is replaced by geometry
collection. Suppress offscreen textures, lens effects, shadows and accents. This
isolates the actual vector contours under editorial masks, not every rendered
pixel. A rotated leaf contributes its rest geometry, so inspect near calls on
the actual proof too.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import collections,itertools,json,math
from last import *
import ray


class Proof:
    def __init__(self):
        self.items=[]
        self.pairs={}
        self.last=Type.draw

    def add(self,q,c,col=WHITE,alpha=1,dx=0,dy=0,sx=1,sy=None,angle=0,origin=None,blur=0,paint=None):
        if alpha<.18 or q.w<.01 or sx<.003 or blur>.01:return
        if sy is None:sy=sx
        if sy<.003:return
        c.save()
        c.translate(dx,dy)
        if sx!=1 or sy!=1 or angle:
            ax,ay=q.center if origin is None else origin
            c.translate(ax,ay)
            if angle:c.rotate(angle)
            c.scale(sx,sy)
            c.translate(-ax,-ay)
        matrix=c.getTotalMatrix()
        bounds=c.getDeviceClipBounds()
        c.restore()
        clipbox=skia.Rect.Make(bounds)
        box=matrix.mapRect(skia.Rect.MakeLTRB(*q.box))
        if not box.intersect(clipbox):return
        if box.height()<3 or (box.width()<3 and box.height()<7):return
        self.items.append((q,box,clipbox,matrix,alpha,col))

    @staticmethod
    def collision(a,b):
        aa,bb=a[1],b[1]
        l,r=max(aa.left(),bb.left()),min(aa.right(),bb.right())
        t,d=max(aa.top(),bb.top()),min(aa.bottom(),bb.bottom())
        if r-l<1.6 or d-t<1.6:return
        if a[0].text==b[0].text:return
        def to_body(item):
            q,box,clipbox,matrix,alpha,col=item
            p=q.screenpath()
            p.transform(matrix)
            return p
        p=skia.Op(to_body(a),to_body(b),skia.PathOp.kIntersect_PathOp)
        box=p.computeTightBounds()
        if not box.intersect(skia.Rect.MakeLTRB(l,t,r,d)):return
        area=box.width()*box.height()
        if area<9 or box.width()<1.1 or box.height()<1.1:return
        return float(area),[round(v,1) for v in tuple(box)]

    def check(self,t):
        for a,b in itertools.combinations(self.items,2):
            overlap=self.collision(a,b)
            if overlap:
                key=a[0].text+" / "+b[0].text
                size,box=overlap
                if key not in self.pairs:
                    self.pairs[key]={"first":t,"area":0.0}
                case=self.pairs[key]
                if case["area"]<size:
                    case.update({"worst":t,"box":box,"area":round(size,1)})
                case["last"]=t

    def test(self,intervals):
        ctx=skia.Canvas(W,H)
        def suppress_type(q,*args,**kw):
            return self.add(q,*args,**kw)
        def rest(c,q,col=WHITE,*args,**kw):
            self.add(q,c,col,kw.get("a",1))
        saved={}
        Type.draw=suppress_type
        names=("opening","press","desk","memory","invite","again","shorten","commands","editor")
        for key in names:
            mod=sys.modules[key]
            if hasattr(mod,"leaf"):
                saved[(mod,"leaf")]=mod.leaf
                mod.leaf=rest
        saved[(ray,"glass")]=ray.glass
        ray.glass=lambda *args:skia.Surface(1,1).makeImageSnapshot()
        try:
            for a,b in intervals:
                for k in range(a*2,b*2):
                    t=k*.5
                    self.items=[]
                    ctx.save()
                    signature_film(ctx,t)
                    ctx.restore()
                    self.check(t)
                guard.budget(ROOT,10)
        finally:
            Type.draw=self.last
            for (mod,name),f in saved.items():setattr(mod,name,f)
        return self.pairs


if __name__=="__main__":
    intervals=[(303,357),(427,478),(592,685),(746,786),(868,970),(990,1020),
               (1142,1190),(1207,1265),(1357,1390),(1452,1478),(1834,1860),
               (2150,2185),(2236,2285),(2484,2511)]
    results=Proof().test(intervals)
    (ROOT/"review"/"boundaries.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),"utf8")
    print("ink conflicts",len(results),flush=True)
    for k,v in results.items():
        print(k,v["first"],v["worst"],v["last"],round(v["area"]),flush=True)
