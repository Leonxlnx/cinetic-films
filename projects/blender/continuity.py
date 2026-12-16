"""Profile the actual projected geometry in all wide and medium shots.

This is an authoring tool for this film. It reports coarse live margins
for review. A macro that deliberately enters an edge is not a wide shot.
No pixels from the user's desktop are read here.
"""
from pathlib import Path
import math,sys,os,json,argparse
from functools import lru_cache
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from render import entry
from scipy.spatial import ConvexHull
import numpy as np
from itertools import product
D.load()
from camera import camera,report,SLIDE_A,SLIDE_B
from modeling import RIB_TIMES,rib_count
from material import END_GRIP
from animation import angle_at,VIEW_RECT,scene_key

@lru_cache(maxsize=1)
def model():
    parts=camera()
    report(parts)
    return parts

def hull(data):
    p=np.asarray(data,dtype='f8')
    if len(p)<8:return p
    idx=ConvexHull(p,qhull_options='QJ').vertices
    return p[idx]

@lru_cache(maxsize=4)
def simple():
    out=[]
    for group in [0,2,3]:
        keep=[]
        for part in model():
            if (part.move if part.move in (2,3) else 0)!=group:continue
            if part.move>=20:continue
            keep.append(part.p)
        out.append(hull(np.concatenate(keep)))
    return out

@lru_cache(maxsize=3)
def housing(stage):
    return hull(np.concatenate([part.p for part in model() if part.phase<=stage]))

def corners(p):
    if p.stage<.1:
        return np.asarray(list(product((-1.,1.),repeat=3)))*np.asarray(p.size)
    if p.stage<4.:return housing(round(p.stage,2))
    parts=simple()
    return np.concatenate([parts[0],parts[1]-[0.,p.slide,0.],parts[2]-[0.,p.slide+p.cell,0.]])

def ring(radius,y,n=144):
    a=np.arange(n)*np.pi*2./n
    return np.stack((8.5+radius*np.cos(a),np.full(n,-y),-1.45+radius*np.sin(a)),axis=1)
def margins(p,rect,points=None):
    if points is None:points=corners(p)
    q=(points-np.asarray(p.aim))@np.asarray(p.axes).T
    z=p.dist-q[:,2]
    xy=np.asarray(p.dest)+p.focal*q[:,:2]*np.asarray([1.,-1.])/z[:,None]
    return np.asarray([*(np.min(xy,axis=0)-rect[:2]),*(np.asarray(rect[2:])-np.max(xy,axis=0))])

def review(name):
    guard.budget(P,10)
    path=P/'proofs'/entry(name)
    path.mkdir(exist_ok=True,parents=True)
    l,t,w=VIEW_RECT
    scenes=[
        (0,49,(0.,0.,1920.,1080.)),
        (49,92,(0.,49.,1920.,1080.)),
        (92,125,(0.,0.,1093.,1080.)),
        (166,187,(0.,47.,1920.,1080.)),
        (350,371,(0.,50.,1920.,1080.)),
        (575,698,(0.,45.,1920.,1080.)),
        (1148,1189,(0.,48.,1920.,1080.)),
        (1189,1230,(0.,56.,1920.,1080.)),
        (1230,1312,(0.,0.,1109.,1080.)),
        (1393,1455,(0.,0.,1920.,769.)),
        (1721,1885,(l,t,l+w,t+w*.5625)),
        (1885,1966,(0.,134.,1920.,1080.)),
        (1966,2048,(0.,0.,1920.,1080.)),
        (2293,2457,(0.,0.,1920.,1080.)),
        (2457,2539,(0.,0.,1920.,1080.))]
    results={}
    for a,b,rect in scenes:
        mm=[]
        for f in range(a,b):
            p=D.find(f).fn(f,float(f)).p
            glyphs=ring(21.64,29.3) if 1885<=a<2048 else None
            mm.append(margins(p,rect,glyphs))
        mm=np.round(np.array(mm),2)
        minimum=np.min(mm,axis=0)
        argmin=np.argmin(mm,axis=0)+a
        print(f'{a:4d} .. {b-1:4d}  minimum LTRB',minimum,'frames',argmin,flush=True)
        results[a]=dict(end=b,rect=rect,minimum=minimum.tolist(),argmin=argmin.tolist(),margins=mm.tolist(),
                        feature='engraved ring' if 1885<=a<2048 else 'housing envelope')
        if min(minimum)<12.:raise ValueError(('Review margins',a,minimum))
    (path/'limits.json').write_text(json.dumps(results))
    for f in range(2700):
        plan=D.find(f).fn(f,float(f));p=plan.p
        if p:
            state=np.array([p.az,p.el,p.roll,*p.aim,*p.dest,p.span,p.dist,p.stage,p.shade,*p.size,
                            p.slide,p.cell,p.iris,p.focus,p.press,p.dial,p.grain,p.glow,p.ridge,p.cavity])
            if not np.all(np.isfinite(state)) or p.span<1.:raise ValueError((f,state))
            if not -.002<=p.slide<=SLIDE_A+.002:raise ValueError((f,p.slide))
            if not -.002<=p.cell<=SLIDE_B+.002:raise ValueError((f,p.cell))
            if not -.002<=p.iris<31.502:raise ValueError((f,p.iris))
            if not -.002<=p.press<1.035:raise ValueError((f,p.press))
            if not -.002<=p.dial<=45.002:raise ValueError((f,p.dial))
            if 207<=f<268 and p.array!=rib_count(f):raise ValueError(('Count',f,p.array))
            if 1496<=f<=1617 and abs(p.iris-angle_at(f))>.0005:raise ValueError(('Key',f,p.iris))
            if 1762<=f<1858 and abs(p.iris-D.native('iris',f-1761))>.0005:raise ValueError(('Play',f,p.iris))
            if f>=882 and p.shade>.5 and np.linalg.norm(np.asarray(p.grip)-D.ORANGE)>.002:
                raise ValueError(('Grip',f,p.grip))
    print('All transforms valid at all film frames')
    # Registration is measured in scene space, before shutter integration.
    a=D.find(1965).fn(1965,1965.).p
    b=D.find(1966).fn(1966,1966.).p
    def error(p,q,pt):return np.linalg.norm(p.project(pt)-q.project(pt))
    checks=np.concatenate([ring(21.64,29.3),ring(12.35,20.05),corners(a)])
    worst=max(error(a,b,v) for v in checks)
    if worst>.0001:raise ValueError(('Matched lens',worst))
    print('Matched lens',len(checks),'landmarks. Largest error in pixels',round(worst,8))
    # Confirm that every subsample shares the focus plane of its physical
    # taking camera at the highest aperture settings used in the master.
    import thin_lens
    max_focus=0.
    for f in (1966,1981,2048,2068,2080,2094,2129,2155,2170,2203,2227,2295,2577):
        cue=D.find(f).fn(f,float(f))
        p=cue.p
        point=np.asarray(p.aim)-p.focusOff*p.axes[2]
        for j in range(cue.n):
            side=thin_lens.shift(p,j,cue.n)
            max_focus=max(max_focus,error(p,side,point))
    if max_focus>.0001:raise ValueError(('Computed blur at focus',max_focus))
    print('Largest in-focus reprojection error in pixels',round(max_focus,8))
    # Test the original leaf profile directly at the closure stop. A single
    # sector must cover every point of the 12.35 mm baffle to the next leaf.
    leaf=next(x for x in model() if x.name=='Iris • leaf 01')
    pivot=np.array([8.5+14.75,-1.45])
    profile=leaf.p[:19,:][:,[0,2]]-pivot
    phi=np.radians(31.5)
    closed=profile@np.array([[np.cos(phi),np.sin(phi)],[-np.sin(phi),np.cos(phi)]])
    heel=closed[:,0]+14.75;span=closed[:,1]
    if min(np.diff(heel[::-1]))<=0:raise ValueError('Blade samples must follow the leading edge')
    angle=np.linspace(0,np.radians(40.),361)
    clearance=[]
    for r in (12.35,12.70,12.80):
        qx=r*np.cos(angle);qy=r*np.sin(angle)
        cover=np.interp(qx,heel[::-1],span[::-1])-qy
        clearance.append(dict(radius=r,minimum=float(cover.min())))
    print('Closed leaf coverage in mm',clearance)
    if min(d['minimum'] for d in clearance)<.2:raise ValueError('Insufficient closure')
    (path/'optical-checks.json').write_text(json.dumps(dict(
        match_points=len(checks),match_error_pixels=float(worst),focus_error_pixels=float(max_focus),
        aperture_overlap_mm=clearance),indent=2))

if __name__=='__main__':review(sys.argv[1])
