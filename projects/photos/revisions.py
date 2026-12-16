"""Internal 60 Hz check of second-cut choices and texture sampling."""
from optics import *
import optics,reel,film,time,mix,conform,sys
import subprocess as sp
from collections import Counter

def sampling():
    src=original(105)
    p=Camera(1920)
    srcRect=R(30,8,4577,2574.5625)
    fast=sk.Canvas.kFast_SrcRectConstraint
    strict=sk.Canvas.kStrict_SrcRectConstraint
    close=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kNearest)
    times=[]
    for name,q,constraint in [('strict',SMOOTH,strict),('bilinear',LINEAR,strict),('mm',SMOOTH,fast),('close',close,fast)]:
        for i,width in enumerate((430,1920)):
            p.clear()
            bbox=R(0,0,width,width*9/16)
            t=time.perf_counter()
            for _ in range(2):p.c.drawImageRect(src,srcRect,bbox,q,None,constraint)
            dt=round(500*(time.perf_counter()-t),2)
            print(name,width,dt,'ms',flush=True)
            times.append([name,width,dt])
            if not i:
                with p.scope(0,273,3.8):
                    p.c.drawImageRect(p.snap(),R(30,10,376,208),R(0,0,376,208),sk.SamplingOptions())
                p.save(ROOT/'proof'/f'sample-{name}.jpg')
    for f in (36,74,96,267,434,537,676,852,1002,1169,1325,1544,1614,1743,1970,2140,2369,2476):
        guard.budget(ROOT)
        t=time.perf_counter()
        film.scene(p,f)
        dt=round((time.perf_counter()-t)*1000,3)
        print(f,dt,'ms',flush=True)
        times.append([f,dt])
        if f in (36,96,434,852,1002,1169,1325,1544,2369,2476):
            p.save(ROOT/'proof'/f'pass2-{f:04}.jpg')
    conform.dump(ROOT/'proof'/'cost.json',times)

def listen():
    mix.compose()
    sound=mix.MIX
    out=sound.with_suffix('.m4a')
    sp.run(['ffmpeg','-v','error','-nostdin','-y','-threads','1','-i',str(sound),'-c:a','aac','-b:a','256k','-ac','2','-ar','48000',str(out)],check=True)
    stream=conform.aac(out)
    meter=conform.level(out,stream)
    matches=conform.match(stream)
    print(meter,flush=True)
    print(Counter(r['evidence'] for r in matches),flush=True)
    for row in matches:
        if row['evidence']!='match' or abs(row['delay_ms'])>9:print(row,flush=True)
    conform.dump(ROOT/'proof'/'mix-matches.json',matches)
    conform.dump(ROOT/'proof'/'mix-meter.json',meter)

def revisions():
    if '--resume' not in sys.argv:
        listen()
        reel.render(film,'second-middle',768,1054,1842,mix.MIX,16.75,'veryfast','motion')
        reel.render(film,'second-close',768,2220,2620,mix.MIX,16.75,'veryfast','motion')
    import compare
    compare.sequences()
    sampling()
    import geometry,catalog
    conform.dump(ROOT/'proof'/'geometry.json',geometry.check())
    catalog.record()

if __name__=='__main__':revisions()

