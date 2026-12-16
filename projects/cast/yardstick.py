"""Numerical timing and color verification. No movie or frame sequence."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import collections,json
from exposure import *


def calc():
    stats={}
    for scale,quality in ((.5,"preview"),(1.,"master"),(1.,"wide")):
        options=[plan(i,scale,quality) for i in range(2700)]
        total=sum(v.samples for v in options)
        accelerated=sum(1 for i in range(2700) if resting(i) is not None and resting(i)!=i)
        n=collections.Counter(o.samples for o in options)
        for q in n:
            if q>1:shutter(q)
        seen_total=0
        for item in options:
            if item.samples==1:continue
            taps=[p for p,lut in shutter(item.samples)]
            assert abs(sum(taps))<1e-10
            assert -1.<min(taps)<max(taps)<1.
            assert item.shutter<.5
            l,u,r,d=item.box
            assert l>=0 and u>=0 and r<=round(W*scale) and d<=round(H*scale)
            seen_total+=(r-l)*(d-u)*item.samples
        data={"sample_counts":dict(n),"evaluations":total,"static_saved":accelerated,
              "shutter_megapixels":round(seen_total/1e6,2),"distinct":total-accelerated}
        stats[quality]=data
        print(quality,data,flush=True)
    (ROOT/"review"/"exposure-budget.json").write_text(json.dumps(stats,indent=2),"utf8")


if __name__=="__main__":
    calc()
