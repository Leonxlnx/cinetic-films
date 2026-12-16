"""Check the real separation of the two ink runs throughout one 19-frame pass."""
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
from recent import skia,lead,rotate,contour


def run():
    guard.budget(ROOT,10)
    coverage=np.zeros((366,1152,4),np.uint8)
    base=skia.Surface(coverage,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=base.getCanvas()
    c.translate(-385,0)
    closest=(1e6,None)
    top=(1e6,None)
    meetings=[]
    for j in range(153):
        t=1653+j/8
        cx,cy,*_=contour(t)
        x=int(cx-385)
        h=slice(max(0,x-125),min(x+125,1152))
        c.clear(0)
        lead(c,t)
        passing=(coverage[:,h,3]>62)
        if not passing.any():raise RuntimeError("Missing fi at "+str(t))
        top=min(top,(int(passing.nonzero()[0].min()),t))
        c.clear(0)
        rotate(c,t)
        body=coverage[:,h,3]
        if (body>62).any():
            distance=cv2.distanceTransform((body<=62).astype(np.uint8),cv2.DIST_L2,5)
            near=float(np.min(distance[passing]))
            closest=min(closest,(round(near,3),t))
            if near<2.:meetings.append(t)
    record=dict(samples=153,minimum=closest,top=top,contacts=meetings)
    print("fi separation",record,flush=True)
    return record


if __name__=="__main__":
    run()
