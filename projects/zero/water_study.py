"""Optical material tests, scored by silhouette and position in the frame."""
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
from exposure import Camera
from stage import Stage
from opening import first,droplet
from still_review import take

def costs():
    records={}
    for k in (126,135,220,678,1298,1676,1876,2078,2389):
        old,new=(cv.imread(str(P/'review'/f'clock{j}-{k}.jpg')) for j in (1,2))
        d=cv.absdiff(old,new)
        m=np.max(d,axis=2)
        records[k]=dict(mean=round(cv.mean(m)[0],5),different=round(np.count_nonzero(m>14)/m.size,7),
                        peak=int(m.max()))
    (P/'review'/'raster-compare.json').write_text(json.dumps(records,indent=2))
    print(records,flush=True)

def study(tag):
    guard.budget(P,10)
    r=Stage(1920,3,cached=True)
    actual=r.drop
    rows=[]
    try:
        for tick,x,y in [(0,1166,289),(11,1191,312),(26,1228,365),(47,1272,459)]:
            r.begin(tick)
            r.drop=lambda *a,**q:None
            first(r)
            photo=r.buf.copy()
            row=[]
            for strength in (0.,.71,1.42):
                np.copyto(r.buf,photo)
                r.drop=lambda *a,**kw:actual(*a,reflection=strength,**kw)
                droplet(r,tick)
                source=r.buf[y-105:y+105,x-144:x+144,:3]
                proof=cv.resize(source,(431,314),interpolation=cv.INTER_CUBIC)
                tile=cv.copyMakeBorder(proof,3,23,3,3,cv.BORDER_CONSTANT,value=(32,32,32))
                cv.putText(tile,f'{tick}   {strength:.2f}',(9,len(tile)-7),cv.FONT_HERSHEY_SIMPLEX,.45,(244,244,244),1,cv.LINE_AA)
                row.append(tile)
            rows.append(np.hstack(row))
    finally:r.close()
    target=P/'review'/f'{tag}-sheet.png'
    if not cv.imwrite(str(target),np.vstack(rows)):raise OSError(target)
    print(target.name,flush=True)
if __name__=='__main__':
    study(sys.argv[1])
    if len(sys.argv)>2:
        costs()
        take(sys.argv[2],[406,425,431,475,1865,1872,1883,2037,2047,2391,2469,2470],1920,3,'native')
