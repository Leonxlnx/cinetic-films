"""A/B native Skia raster layouts, verify the pixel deltas and isolate render costs."""
from common import *
import picture,swell
import cProfile,pstats,time,io
def bgra(a):
    return sk.Image.fromarray(cv.cvtColor(a,cv.COLOR_RGBA2BGRA),colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def run(frame,mode,profile=False):
    c,a=new_canvas(1920,1080,mode>0)
    t0=time.perf_counter();t1=time.process_time()
    if profile:pro=cProfile.Profile();pro.enable()
    picture.scene(c,frame)
    if profile:pro.disable()
    wall=time.perf_counter()-t0;cpu=time.process_time()-t1
    if profile:
        s=io.StringIO()
        pstats.Stats(pro,stream=s).strip_dirs().sort_stats('tottime').print_stats(30)
        (H/'review'/f'time-{frame}-{mode}.txt').write_text(s.getvalue())
    if mode>0:a=cv.cvtColor(a,cv.COLOR_BGRA2RGBA)
    return dict(frame=frame,mode=mode,cpu_ms=round(cpu*1000),wall_ms=round(wall*1000)),a
def main():
    guard.budget(H,11)
    tests=[422,789,933,1116,1320,1833,1918,2372,2592]
    base={}
    tr=[]
    print('loaded color',src('pool.png').colorType(),src('pool_wide.jpg').colorType(),getattr(sk.ColorType,'kN32_ColorType',None))
    for mode in [0,1,2]:
        if mode==2:swell.pm=bgra
        swell.vista.cache_clear()
        swell.wave_img.cache_clear()
        for f in tests:
            if mode==2 and f not in [422,1918,2372]:continue
            if f in (422,1918):run(f-1,mode)
            stats,a=run(f,mode,profile=(f in [422,789,933,1116,1833,1918,2372]))
            if not mode:base[f]=a
            else:
                d=cv.absdiff(a,base[f])
                stats.update(mean=round(float(d.mean()),4),max=int(d.max()),p10=int(np.sum(d>10)))
            tr.append(stats)
            print(stats,flush=True)
            if f in [422,933,1918,2372]:write(f'review/layout-{f}-{mode}.png',a)
    (H/'review/timings.json').write_text(json.dumps(tr,indent=2))
if __name__=='__main__':main()
