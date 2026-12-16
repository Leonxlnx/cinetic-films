"""Trace centers and counters through the same homotopy as each sheet cell.

The straight segments in a printed ring move affinely. Signed area over
the entire travel is a quadratic. Check its endpoints and its stationary
point, then inspect the combined filled rings for changing topology.
"""
from typecase import *
import json,reels
import threads as loom
import sheet as grid
import lettering
from timing import ARRIVAL

def cross(p,q):
    return float((p[:,0]*q[:,1]-p[:,1]*q[:,0]).sum())*.5
def ring_areas(p,v,ends):
    first=0;metric=[]
    for end in ends:
        x=p[first:end].astype('f8');d=v[first:end].astype('f8');first=end
        y=np.roll(x,-1,axis=0);u=np.roll(d,-1,axis=0)
        c=cross(x,y);b=cross(x,u)+cross(d,y);a=cross(d,u)
        places=[.0,1.]
        if abs(a)>1.e-13:
            t=-b/(2.*a)
            if 0.<t<1.:places.append(t)
        values=[(a*t+b)*t+c for t in places]
        metric.append(dict(minimum=min(map(abs,values)),fraction=min(map(abs,values))/max(map(abs,values)),
                       stable=min(values)*max(values)>.0))
    return metric

def drawing(p,ends,w,h):
    scale=np.array([max(round(w*1.17),85),max(round(h*1.17),96)])
    offset=(scale*.5+4.).astype('f4')
    xy=np.rint((scale*p+offset)*16.).astype('i4')
    img=np.zeros(tuple(scale[::-1]+9),'u1')
    paths=np.split(xy,ends[:-1])
    cv.fillPoly(img,paths,255,shift=4)
    outline,parents=cv.findContours(img,cv.RETR_TREE,cv.CHAIN_APPROX_SIMPLE)
    count=sum(1 for q in outline if abs(cv.contourArea(q))>=3.)
    return count

def sample(field):
    text,source,family,src,dst,slant,*_=field
    p,v,ends=lettering.match(text,source,family)
    areas=ring_areas(p,v,ends)
    least=min(q['minimum'] for q in areas)
    count=[]
    for t in np.linspace(.0,1.,15):
        count.append(drawing(p+v*t,ends,src[2],src[3]))
    cap=min(src[3],dst[3])
    area_factor=min(src[2],dst[2])*cap
    return dict(word=text,rings=len(areas),stable=all(q['stable'] for q in areas),
                minimum_area_px2=round(least*area_factor,3),cap=round(cap,3),
                fraction=round(min(q['fraction'] for q in areas),5),raster_checks=count)

def proof(only=None):
    records=[]
    view=grid.pose(ARRIVAL)
    for i in range(-1,3):
        for k in range(3):
            guard.budget(D)
            field=loom.field(i,k,*view)
            if only and only!=field[0]:continue
            rec=sample(field)
            print(rec['word'],rec['rings'],rec['stable'],rec['minimum_area_px2'],set(rec['raster_checks']),flush=True)
            records.append(rec)
    if not only:
        source=reels.stamps(['lineup.csv','lettering.py','counters.py','threads.py','typecase.py','sheet.py'])
        reels.dump(D/'cache'/'ring-areas.json',dict(records=records,inputs=source))
    return records
if __name__=='__main__':proof(sys.argv[1] if len(sys.argv)>1 else None)

