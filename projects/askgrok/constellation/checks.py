"""Static verification. No movie, sequential contact sheets or raw frame files."""
from pathlib import Path
import sys, gc, hashlib
from time import perf_counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from constellation.depth import *
from constellation import render,draw_answer,draw_question,draw_reply
from constellation.reply import interface,text_position
from constellation.transfer import connector

def sample(f,scale=1.):
    pic=Page(rate=scale,back=0xDC007C)
    start=perf_counter()
    if callable(f):f(pic.canvas)
    else:render(pic.canvas,f)
    buf=pic.ready()
    elapsed=(perf_counter()-start)*1e3
    assert buf[:,:,3].min()==255
    return buf,elapsed

def speedcheck(profile=False):
    if profile:
        import cProfile,pstats
        pr=cProfile.Profile()
        pr.enable()
    points=(739.,764.5,840.,899.,939.,1009.,1039.,739.)
    memory=0.
    try:
        import psutil
        def working():return psutil.Process().memory_info().rss/(2.**20)
    except ImportError:
        def working():return float('nan')
    first=None
    for t in points:
        b,dt=sample(t)
        digest=hashlib.sha256(memoryview(b)).hexdigest()[:12]
        if t==points[0]:
            if first is None:first=digest
            assert digest==first,'Dependence on sample order'
        brightness=np.mean(b[::4,::4,:3],axis=2)
        print('%6.1f %7.1f ms %6.1f MiB %s mean %4.1f 255+ %6.3f%%'%(
            t,dt,working(),digest,brightness.mean(),100.*(brightness>254.5).mean()),flush=True)
        del b
    if profile:
        pr.disable()
        pstats.Stats(pr).sort_stats('tottime').print_stats(18)
    gc.collect()

def instrument():
    """Direct wall timers for the individual native passes."""
    from collections import defaultdict
    import importlib
    paths=('depth.background','depth.irradiate','depth.draw_rays','depth.atmosphere',
      'depth.shade','depth.raster','depth.selected','depth.slab','depth.collect','depth.flare',
      'projection.place','projection.raster','rays.lightmap','rays.render_strip',
      'transfer.flare','transfer.irradiate','transfer.draw_rays','transfer.raster','shot.paint')
    timings=defaultdict(float)
    restore=[]
    def wrap(fn,path):
        def inner(*args,**kwargs):
            start=perf_counter()
            value=fn(*args,**kwargs)
            timings[path]+=1000.*(perf_counter()-start)
            return value
        return inner
    for path in paths:
        module,name=path.split('.')
        mod=importlib.import_module('constellation.'+module)
        old=getattr(mod,name)
        restore.append((mod,name,old))
        setattr(mod,name,wrap(old,path))
    for t in (734.,899.,939.,1009.):
        timings.clear()
        _,dt=sample(t)
        print(int(t),'%6.1f ms'%dt,sorted(((k,round(v,1)) for k,v in timings.items() if v>1.),key=lambda item:-item[1]),flush=True)
    for mod,name,old in restore:setattr(mod,name,old)

def paths():
    """Audit the camera geometry only. Do not allocate any image surfaces here."""
    from constellation.transfer import REPLY_HIT, REPLY_DEPART
    from constellation.reply import REPLY_PLANE, REPLY_X, CARET_Y
    assert np.allclose(connector()[-1],REPLY_PLANE.world(REPLY_X,CARET_Y[0]))
    assert all(9==int(q.stamp[0]) for q in CHANNEL_ORDER)
    assert [q.name for q in CHANNEL_ORDER[:4]]==['Maya','Eli','Maya','Eli']
    assert sum(map(len,THREADS))==81 and len(THREADS)==30
    for group in THREADS:
        for reply in group:
            assert 0<=reply.user<16 and reply.name==PEOPLE[reply.user]
            assert '9:08 AM'<=reply.stamp<='9:13 AM'
    for t in np.arange(675.,1068.01,.5):
        cam=camera(t)
        assert np.allclose(cam.axes.T@cam.axes,np.eye(3))
        assert np.allclose(cam.pixels(cam.world(856.,443.,1715.)),[856.,443.,1715.])
    paths=[
      (682.,733.,lambda t:trunk()),
      (733.,765.,lambda t:incoming(t,DAY_PICK)),
      (733.,788.,lambda t:incoming(t,TIME_PICK)),
      (799.,893.,lambda t:final_link(t,DAY_PICK)[2]),
      (807.,900.,lambda t:final_link(t,TIME_PICK)[2]),
      (REPLY_DEPART,REPLY_HIT,lambda t:connector())]
    for a,b,gen in paths:
        points=[]
        for t in np.arange(a,b+.01,.5):
            arr=gen(t)
            q=np.array([(t-a)/(b-a)])
            spot=interpolate_path(arr,q)[0]
            p=camera(t).pixels(spot)
            points.append(p)
        coords=A(points)
        assert np.isfinite(coords).all() and coords[:,2].min()>NEAR
        x,y,r,d=bounds(coords)
        nearest=min(x,y,1920.-r,1080.-d)
        step=np.linalg.norm(np.diff(coords[:,:2],axis=0),axis=1).max()*2.
        print('%4d-%4d closest edge %.1f px, peak %.1f px per frame'%(a,b,nearest,step))
        assert nearest>=0. and step<110.
    for obj in PICKS:
        coords=[]
        l,y,w,d=obj.run.ink
        for t in np.arange(obj.mark-9.,obj.arrive+.01,.5):
            g=projected(camera(t).lens(obj.piece(t)),corners(w-l,d-y,l,y))
            coords.append(g)
            assert g[:,2].min()>NEAR and np.linalg.norm(g[0,:2]-g[3,:2])>30.
        x,y,r,d=bounds(np.vstack(coords))
        assert min(x,y,1920.-r,1080.-d)>90.
        print(obj.part,'safety to edge',round(min(x,y,1920.-r,1080.-d),1),'px')

def native():
    """Exercise the director's Surface layout, including fractional timestamps."""
    for w,h in ((640,360),(1280,720),(1920,1080)):
        for f in (733.3,885.875,1007.25,1039.625,1068.):
            sf=sk.Surface(w,h)
            c=sf.getCanvas()
            c.scale(w/1920.,h/1080.)
            old=c.getTotalMatrix().get9()
            render(c,f)
            assert np.array_equal(old,c.getTotalMatrix().get9())
            pixels=sf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,
                                              alphaType=sk.kPremul_AlphaType)
            assert pixels.shape==(h,w,4) and pixels[:,:,3].min()==255
            assert np.max(pixels[::2,::2,2])>=170
        print('Native',w,h,'all five poses opaque, caller transform unchanged')

def handoff():
    ink_alignment()
    assert abs(text_position('Invite the waitlist.')-848.135)<.01
    for scale in (.5,2./3.,1.):
        for t,target in ((675.,draw_question),(970.,draw_answer),(1068.,draw_reply)):
            a,_=sample(t,scale)
            b,_=sample(target,scale)
            err=cv2.absdiff(a,b)
            print(scale,int(t),'max',err.max(),'mean',round(float(err.mean()),5),'count',np.count_nonzero(err))
            assert np.array_equal(a,b)

if __name__=='__main__':
    guard.budget(HERE.parent,10)
    for check in sys.argv[1:]:
        if check=='speed':speedcheck(False)
        elif check=='wall':instrument()
        elif check=='profile':speedcheck(True)
        elif check=='geometry':handoff()
        elif check=='native':native()
        elif check=='paths':paths()
        else:raise ValueError(check)
