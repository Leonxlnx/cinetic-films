"""Read the actual contours as clipped regions. An appearance that looks like
one glyph can conceal two contacting layers. Measure their connected area.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json
from shorten import *
from proofplates import compact


@lru_cache(None)
def mark():
    head,width,tail,icon=category_layout()
    red,white=original("raycast-wordmark-dark.svg")
    l,t,_,b=bounds(red)
    _,_,r,_=bounds(white)
    k=width/(r-l)
    result=skia.Path()
    red.transform(skia.Matrix.MakeAll(k,0,head-k*(r+l)*.5,0,k,540-k*(b+t)*.5,0,0,1),result)
    return result


def region(g,a,b,quality=3):
    dst=skia.Path()
    matrix=skia.Matrix.Scale(quality,quality)
    g.transform(matrix,dst)
    points=[(quality*(x+y-540),quality*y) for x,y in ((a,200),(b,200),(b,831),(a,831))]
    fence=path(points)
    box=skia.Region(skia.IRect.MakeLTRB(0,200*quality,1360*quality,831*quality))
    shaft=skia.Region()
    shaft.setPath(fence,box)
    shape=skia.Region()
    shape.setPath(dst,shaft)
    return shape


def area(reg):return round(sum(r.width()*r.height() for r in reg)/9,3)


def measure(t,route):
    cuts,divide=moving_letters(t,route)
    trailing=skia.Region()
    for q,l,r in cuts:
        shape=region(q.screenpath(),l,r)
        trailing.op(shape,skia.Region.kUnion_Op)
    leading=region(mark(),-336,divide) if t>=(144.5 if route=="crossover" else 148) else skia.Region()
    a,b=area(trailing),area(leading)
    trailing.op(leading,skia.Region.kIntersect_Op)
    both=area(trailing)
    return dict(pose=t,first=a,second=b,overlap=both,total=a+b-both)


def proof(c,t,route):brand_hand(c,t,RED,route)


def grade():
    routes=("stock","gap","bind","crossover")
    records={}
    for route in routes:
        guard.budget(ROOT,10)
        values=[measure(i/8,route) for i in range(146*8,155*8+1)]
        peak=max(values,key=lambda v:v["overlap"])
        low=min(values,key=lambda v:v["total"])
        records[route]=dict(peak=peak,low=low,values=values)
        print(route,peak["overlap"],"at",peak["pose"],"minimum",low["total"],"at",low["pose"],flush=True)
    (ROOT/"review"/"brand-spacing.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
    compact("join",routes,[147,148,149,150,151,152],proof,(129,404,584,678),252,focus=[150])


if __name__=="__main__":
    grade()
