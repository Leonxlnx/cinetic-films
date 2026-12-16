"""Diagnostics sampled from the 320-pixel-wide decoded inspection pass.

This lets the director compare quiet reads with the large physical changes.
A change counts when one of the recorded channels moved by at least 22
levels in a tenth of a second. Grouped motion metrics are descriptive only.
The color conversion and raster dimensions can differ from other studies.
"""
from machine import *
from media import jsonfile
import json
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import numpy as np
from statistics import median

def summary(rows):
    if not rows:return None
    n=len(rows)
    step=np.asarray([r[2] for r in rows])
    return dict(count=n,median_pct=round(float(np.median(step)),3),
        local_pct=round(100.*float(np.mean((step>=2.)&(step<30.))),2),
        broad_pct=round(100.*float(np.mean(step>50.)),2),
        largest_pct=round(float(step.max()),3),largest_at=rows[int(np.argmax(step))][1],
        luma_steps=sorted([(r[1],r[4]) for r in rows],key=lambda t:-abs(t[1]))[:2])

class Meter:
    def __init__(self,origin=0):
        self.origin=origin
        self.last=None
        self.rows=[]
        self.light=[]
    def add(self,i,picture):
        if (i-self.origin)%6:return
        m=cv2.mean(picture)
        yi=.2126*m[0]+.7152*m[1]+.0722*m[2]
        if self.last is not None:
            diff=cv2.absdiff(picture,self.last)
            cells=cv2.max(cv2.max(diff[:,:,0],diff[:,:,1]),diff[:,:,2])
            pct=100.*cv2.countNonZero(cv2.threshold(cells,21,255,cv2.THRESH_BINARY)[1])/cells.size
            self.rows.append([i-6,i,round(pct,6),round(yi,3),round(yi-self.light[-1],3)])
        self.last=picture
        self.light.append(yi)
    def finish(self,target,cuts):
        overall=summary(self.rows)
        groups=[]
        for i,beat in enumerate(cuts):
            f=beat['frame']
            end=cuts[i+1]['frame'] if i<len(cuts)-1 else 2700
            rows=[r for r in self.rows if f<=r[1]<end]
            if rows:
                groups.append(dict(frame=f,label=beat['label'],**summary(rows)))
        data=dict(overall=overall,beats=groups,
            legend=['start_frame','end_frame','changed_pct','mean_luma','delta_luma'],intervals=self.rows)
        jsonfile(target/'cadence.json',data)
        return overall
def show(name):
    path=P/'exports'/name/'review'
    report=json.loads((path/'cadence.json').read_text(encoding="utf-8-sig"))
    print(name,report['overall'])
    print('start  count   median%  local%   broad%   largest%    at  label')
    for s in report['beats']:
        print('%4d %5d %9.2f %7.2f %8.2f %10.2f %5d  %s'%
              tuple(s[k] for k in ('frame','count','median_pct','local_pct','broad_pct','largest_pct','largest_at','label')))
    rows=report['intervals']
    print('largest brightening or darkening',[(r[1],round(r[4],1)) for r in sorted(rows,key=lambda a:-abs(a[4]))[:7]])
    still=[]
    for r in rows:
        if r[2]<.1:
            if still and still[-1][-1]==r[0]:still[-1][-1]=r[1]
            else:still.append([r[0],r[1]])
    print('quiet sequences of at least 0.4 seconds',[(a,b) for a,b in still if b-a>=24])
if __name__=="__main__":
    for key in sys.argv[1:]:show(key)
