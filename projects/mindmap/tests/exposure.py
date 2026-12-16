"""Inspect high-speed moving contours at native size.

Use the same instantaneous exposure, dither seed and absolute frame. Replace
the accumulation buffer with RGBA32F for the reference. The reference samples
a progressive low-discrepancy sweep at 4–5 times the production time density.
The magnified difference guides inspection. It includes spatial resampling
and floating-point effects as well as insufficient temporal sampling.
"""
from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).parents[1]))
from camera import *
W,H=1920,1080
PICKS=(138,1179,728,461,947,567,1286,1407,1893,2013,2043,147,153,590,716,926,1177,1183,1186,1219,1275,1411,1664,1796,1881,1909,1989,2019,2115,2318,2397,2428,2491,2561)
SHORT=(138,1179,728,461,947,1407,1893,2013,2043,2397)
def reference_lattice(n):
    k=np.arange(n,dtype='f8')
    # One sample per time stratum. R2 spatial taps, re-centered on the pixel.
    u=(k+.5)/n-.5
    x=np.mod(.5+k*.7548776662,1.);x-=x.mean()
    y=np.mod(.5+k*.5698402910,1.);y-=y.mean()
    return tuple(zip(u,x,y))
def draw(stage,f,plan,width,buffer):
    stage.base,stage.play=buffer
    stage.begin()
    q=1./len(plan)
    for t,x,y in plan:stage.sample(beat(f+t*width),(float(x),float(y)),q)
    return np.frombuffer(stage.finish(f),'u1').reshape(H,W,3)[:,:,::-1].copy()
def stats(a,b):
    e=cv.absdiff(a,b)
    peak=e.max(axis=2)
    bins=np.bincount(peak.ravel(),minlength=256)
    high=int(np.searchsorted(bins.cumsum(),bins.sum()*.9995))
    sm=cv.resize(a,(384,216),interpolation=cv.INTER_AREA)
    cmp=cv.resize(b,(384,216),interpolation=cv.INTER_AREA)
    d=cv.absdiff(sm,cmp)
    return dict(mae=round(float(e.mean()),4),p9995=high,worst=int(peak.max()),
                over8=round(float(np.mean(peak>8)),6),phone_mae=round(float(d.mean()),4),
                phone_peak=int(d.max()))
def loupe(still,denser,reference):
    width=302;height=170
    diff=cv.absdiff(still,reference)
    heat=cv.boxFilter(cv.cvtColor(diff,cv.COLOR_BGR2GRAY),cv.CV_32F,(width,height))
    _,_,_,xy=cv.minMaxLoc(heat)
    x=max(0,min(W-width,xy[0]-width//2))
    y=max(0,min(H-height,xy[1]-height//2))
    def crop(im):return im[y:y+height,x:x+width]
    amplified=cv.convertScaleAbs(crop(diff),alpha=7.)
    return (x,y),np.hstack([crop(v) for v in (still,denser,reference)]+[amplified])
def test(folder,short=False,timeout=1000):
    start=time.monotonic()
    stage=Native(precision='f2')
    native=stage.base,stage.play
    reference=target(stage.ctx,W,H,'f4')
    report=[]
    for f in (SHORT if short else PICKS):
        if time.monotonic()-start>timeout:break
        guard.budget(folder,10)
        n,width=proof_exposure(f)
        k=exposure(f)[0]
        if k==n:k=min(23,n+(n+1)//2)
        ref=max(45,4*n,3*k)
        plan=native_lattice(n)
        dense=native_lattice(k)
        active=time.monotonic()
        still=draw(stage,f,plan,width,native)
        faster=draw(stage,f,dense,width,native)
        precise=draw(stage,f,plan,width,reference)
        crit=draw(stage,f,reference_lattice(ref),width,reference)
        elapsed=time.monotonic()-active
        sample=stats(still,crit);alternate=stats(faster,crit);precision=stats(still,precise)
        xy,detail=loupe(still,faster,crit)
        name='edge-'+str(f)+'.png'
        cv.imwrite(str(folder/name),detail,[cv.IMWRITE_PNG_COMPRESSION,1])
        entry=dict(frame=f,counts=[n,k,ref],seconds=round(elapsed,3),proof_density=sample,denser=alternate,
                   master_samples=exposure(f)[0],
                   floatingPoint=precision,crop=xy,path=name)
        report.append(entry)
        print('Profile',f,n,'to',k,'p99.95',sample['p9995'],'to',alternate['p9995'],
              'pixels >8',round(sample['over8']*100,3),round(alternate['over8']*100,3),
              'phone',sample['phone_mae'],alternate['phone_mae'],flush=True)
    (folder/'exposure.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    stage.base,stage.play=native
    reference[1].release()
    reference[0].release()
    print('Contour proof in',round(time.monotonic()-start,2),'seconds',flush=True)
if __name__=='__main__':
    out=C/'exposure';out.mkdir(exist_ok=True)
    test(out,'--short' in sys.argv)
