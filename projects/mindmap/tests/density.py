"""Choose temporal spacing and spatial jitter from native moving details.

The 16-bit additive target can round off bright fields at high tap counts.
Compare it with full precision before changing any interpolation. The script
also varies the spatial footprint independently of shutter time, retaining
an identical exposure and dither seed for every trial. All references use
the same shader and an independent 32-bit, 4x or greater R2 sweep.
"""
from pathlib import Path
import math,time,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import exposure as tests
import master
from camera import *
import tracking

PICKS=(138,1179,728,153,1893,1989,2043,1219,1881,1664,590,947,1796,1286,2013,2115,2397,
       0,74,147,159,165,461,567,1183,1275,1407,1469,1909,1949,1975,1986,1992,2059,2223,2318,2428,2491,2561,2728)
RAISE=(
    (145,169,24),(1204,1237,20),(1644,1687,16),(1767,1816,17),
    (1871,1916,26),(1980,1996,24),(2027,2059,24),(2092,2124,16),
    (2210,2240,16),(2390,2411,22),
)
# Reproduce the first-pass comparison after locking the native camera.
# The separate aperture study changes exposure width across the dive.
INITIAL_DENSE=(
    (107, 117, 16),
    (117, 141, 32),
    (141, 145, 20),
    (421, 429, 16),
    (429, 445, 26),
    (445, 450, 16),
    (455, 477, 26),
    (477, 480, 16),
    (562, 592, 20),
    (615, 650, 16),
    (717, 722, 24),
    (722, 733, 48),
    (733, 747, 16),
    (760, 783, 20),
    (787, 798, 36),
    (798, 808, 24),
    (940, 954, 16),
    (965, 979, 16),
    (1006, 1024, 12),
    (1105, 1116, 12),
    (1167, 1174, 28),
    (1174, 1188, 48),
    (1282, 1289, 20),
    (1399, 1423, 20),
    (1887, 1903, 18),
    (1941, 1955, 14),
    (1992, 2004, 24),
    (2004, 2027, 28),
)
def initial(f):
    n,w=proof_exposure(f)
    for a,b,k in INITIAL_DENSE:
        if a<=f<b:n=max(n,k)
    return n,w
def projected(f):
    n,w=initial(f)
    for a,b,k in RAISE:
        if a<=f<b:n=max(n,k)
    return n,w
def small(plan,scale):
    return tuple((t,x*scale,y*scale) for t,x,y in plan)
def opposite(n):
    positions=[]
    for i in range(n//2):
        x=((i+.5)*.7548776662)%1.-.5
        y=((i+.5)*.5698402910)%1.-.5
        positions.extend([(x,y),(-x,-y)])
    if len(positions)<n:positions.insert(n//2,(0.,0.))
    return tuple(((i+.5)/n-.5,x,y) for i,(x,y) in enumerate(positions))

def loupe(images):
    a=images['old']
    b=images['reference']
    width=347;height=154
    diff=cv.absdiff(a,b)
    peak=cv.boxFilter(cv.cvtColor(diff,cv.COLOR_BGR2GRAY),cv.CV_32F,(width,height))
    _,_,_,xy=cv.minMaxLoc(peak)
    x=max(0,min(1920-width,xy[0]-width//2))
    y=max(0,min(1080-height,xy[1]-height//2))
    out=[v[y:y+height,x:x+width] for v in images.values()]
    while len(out)%3:out.append(out[0]*0)
    return (x,y),np.vstack([np.hstack(out[i:i+3]) for i in range(0,len(out),3)])
def report(file,records):master.write(file,dict(raises=RAISE,samples=records))
def study(folder,timeout=155.):
    folder.mkdir(exist_ok=True,parents=True)
    stats=[]
    start=time.monotonic()
    stage=Native(precision='f2')
    half=stage.base,stage.play
    full=target(stage.ctx,stage.w,stage.h,'f4')
    for f in PICKS:
        if time.monotonic()-start>timeout:break
        guard.budget(folder,10)
        before=time.monotonic()
        old,width=initial(f)
        k=projected(f)[0]
        ref=max(96,4*k)
        samples=native_lattice(k)
        profiles={'old':(native_lattice(old),half),
                  'full':(native_lattice(old),full),
                  'more':(samples,full),
                  'tight':(small(samples,.42),full),
                  'fixed':(small(samples,0.),full),
                  'pair':(opposite(k),full),
                  'quasi':(tests.reference_lattice(k),full),
                  'compact':(small(opposite(k),.625),full),
                  'reference':(tests.reference_lattice(ref),full)}
        shots={};timing={}
        for name,(plan,target_buffer) in profiles.items():
            t0=time.monotonic()
            shots[name]=tests.draw(stage,f,plan,width,target_buffer)
            timing[name]=round(time.monotonic()-t0,5)
        reference=shots['reference']
        metrics={name:tests.stats(pic,reference) for name,pic in shots.items() if name!='reference'}
        delta=tests.stats(shots['old'],shots['full'])
        xy,board=loupe(shots)
        out=folder/f'{f}.png'
        if not cv.imwrite(str(out),board,[cv.IMWRITE_PNG_COMPRESSION,1]):raise IOError(out)
        detail=dict(frame=f,original=old,proposed=k,reference=ref,order=list(shots),crop=xy,
                    timing=timing,metrics=metrics,precision=delta,seconds=round(time.monotonic()-before,3))
        stats.append(detail)
        print(f,old,k,'p99.95',[x['p9995'] for x in metrics.values()],'half error',delta['mae'],
              'seconds',detail['seconds'],flush=True)
        if len(stats)%8==0:report(folder/'plan.json',stats)
        del shots,reference,board
    report(folder/'plan.json',stats)
    stage.base,stage.play=half
    full[1].release()
    full[0].release()
    print('Compared',len(stats),'frames in',round(time.monotonic()-start,1),'seconds',flush=True)
if __name__=='__main__':
    started=time.monotonic()
    tracking.study(C/'read')
    import stems
    stems.study(C/'read')
    study(C/'density')
    remaining=202.-(time.monotonic()-started)
    if remaining>36.:
        import dive
        dive.run(C/'shutter',min(80.,remaining))
