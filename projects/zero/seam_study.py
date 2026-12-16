"""Inspect the center of the aligned petal banks and the seam at the cut."""
from pathlib import Path
import math,sys,contextlib,json,time,statistics
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from motion import curve
from experience import collected_pose,closeup_pose
from vector import smooth
from garden import Garden

def prepare(frame,variant):
    if frame<2470:
        q=collected_pose(frame)
        a,b,c,d=q.exhibit
        c=(0.,-.033,-.074)[variant]*smooth(2418.,2470.,frame)
        q.exhibit=(a,b,c,d)
    else:
        q=closeup_pose(frame)
        a,b,c,d=q.exhibit
        q.matte=0.
        if variant==1:
            c=curve(frame,(2470.,-.576,.0052),(2504.,-.291),(2548.,.216),(2587.,.462))
        if variant==2:
            c=curve(frame,(2470.,-.352,.007),(2504.,-.031),(2548.,.314),(2587.,.671))
            q.sun=curve(frame,(2470.,-.53),(2522.,.112),(2574.,-.228))
            q.ivory=.079
        q.exhibit=(a,b,c,d)
    return q

def width(frame):
    h,w,_=frame.shape
    x=np.arange(-125.,126.,dtype=np.float32)*.70710678
    y=np.arange(-32.,33.,dtype=np.float32)[:,None]*.70710678
    xx=(x+y+1026.)*w/1920.
    yy=(x-y+540.)*w/1920.
    stripe=cv.remap(frame,xx,yy,cv.INTER_LINEAR)
    white=np.min(stripe,axis=2)>251
    width=np.median(np.sum(white,axis=1))
    mean=np.mean(stripe,axis=(0,1))
    return dict(width=round(float(width),1),color=[round(float(m),1) for m in mean[::-1]])

def take(tag):
    guard.budget(P,10)
    r=Garden(1440,810,3,cached=True)
    records={};rows=[]
    try:
        cases=[[(i,0) for i in [2387,2391,2394]]]
        cases.extend([[(f,v) for v in range(3)] for f in (2442,2469,2470,2511)])
        for cases_here in cases:
            row=[]
            for frame,v in cases_here:
                q=prepare(frame,v)
                out=r.render(q)
                case=f'{frame}-{v}'
                if frame>=2442:records[case]=width(out)
                path=P/'review'/f'{tag}-{case}.jpg'
                if not cv.imwrite(str(path),out,[cv.IMWRITE_JPEG_QUALITY,96]):raise OSError(path)
                if frame<2442:out=out[245:560,440:1000]
                out=cv.resize(out,(448,252),interpolation=cv.INTER_AREA)
                tile=cv.copyMakeBorder(out,2,21,2,2,cv.BORDER_CONSTANT,value=(36,36,36))
                cv.putText(tile,f'{frame} {v}',(7,269),cv.FONT_HERSHEY_SIMPLEX,.41,(244,244,244),1,cv.LINE_AA)
                row.append(tile)
            rows.append(np.hstack(row))
        path=P/'review'/f'{tag}-sheet.jpg'
        if not cv.imwrite(str(path),np.vstack(rows),[cv.IMWRITE_JPEG_QUALITY,96]):raise OSError(path)
        print(records,flush=True)
        (P/'review'/f'{tag}.json').write_text(json.dumps(records,indent=2))
    finally:r.close()

if __name__=='__main__':
    take(sys.argv[1])
    if len(sys.argv)>2:
        from profile_pass import probe
        probe(sys.argv[2],[126,135,220,678,1298,1676,1876,2078,2389])
