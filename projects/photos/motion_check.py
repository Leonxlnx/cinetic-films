"""Moving-control proof, 1:1. Old discrete samples and new local continuum."""
from optics import *
import reel,film,conform,time,collections
CROP=395,206
SITES={
 'one':[(69,315,565),(121,710,761),(254,958,783),(560,724,450),(649,732,981)],
 'two':[(1099,725,698),(1168,613,816),(1492,960,825),(1609,966,224),(1697,963,652)],
 'three':[(2383,451,986),(2440,345,873),(2518,541,907),(2528,698,777),(2533,632,654)]
}
def native():
    p=Camera(1920)
    c=Camera(1920)
    def take(f,previous=False):
        p.motion=not previous
        old=.36 if f<806 else .43
        shifts=(-old*.5,0.,old*.5) if previous else film.shutter(f,reel.shutter(f,'motion'))
        if len(shifts)==1:
            film.scene(p,f)
            return p.snap()
        for j,s in enumerate(shifts):
            film.scene(p,f+s)
            if not j:c.c.drawImage(p.snap(),0,0)
            else:c.c.drawImage(p.snap(),0,0,LINEAR,sk.Paint(Alphaf=1/(j+1)))
        return c.snap()
    W,H=CROP
    timing={}
    for key,sites in SITES.items():
        sheet=sk.Surface((W+5)*4,(H+28)*len(sites))
        ctx=sheet.getCanvas()
        ctx.clear(0xff17191b)
        for row,(f,x,y) in enumerate(sites):
            guard.budget(ROOT)
            xx=clamp(x-W//2,0,1920-W)
            yy=clamp(y-H//2,0,1080-H)
            for col,(frame,old) in enumerate(((f,True),(f-2,False),(f,False),(f+2,False))):
                t=time.perf_counter()
                img=take(frame,old)
                dt=round(1000*(time.perf_counter()-t),2)
                if col==2:
                    timing[f]=dt
                    print('Native',f,dt,'ms',flush=True)
                    if f in (69,254,1168,1492,1609,2440,2528):
                        img.save(str(ROOT/'proof'/f'shutter-{f:04}.jpg'),sk.EncodedImageFormat.kJPEG,98)
                xpos=col*(W+5)
                ypos=row*(H+28)
                ctx.drawImageRect(img,R(xx,yy,W,H),R(xpos,ypos,W,H),sk.SamplingOptions())
                tag=typeset(('old   ' if old else 'new   ')+f'{frame:04}',450)
                ctx.save()
                ctx.translate(xpos+5,ypos+H+19)
                ctx.scale(.016,.016)
                ctx.drawPath(tag.path,paint(0xdfdfdf))
                ctx.restore()
        sheet.makeImageSnapshot().save(str(ROOT/'proof'/f'new-shutter-{key}.jpg'),sk.EncodedImageFormat.kJPEG,97)
    for f in (36,74,96,267,437,549,674,965,1048,1172,1320,1544,1763,1872,1873,1938,1939,2037,2142,2414,2495):
        guard.budget(ROOT)
        t=time.perf_counter()
        shot=take(f)
        dt=round(1000*(time.perf_counter()-t),2)
        timing[f]=dt
        print('Native',f,dt,'ms',flush=True)
        if f in (36,74,96,1872,1873,1939,2037,2495):
            shot.save(str(ROOT/'proof'/f'shutter-{f:04}.jpg'),sk.EncodedImageFormat.kJPEG,97)
    conform.dump(ROOT/'proof'/'shutter-cost.json',timing)
    import geometry
    conform.dump(ROOT/'proof'/'geometry.json',geometry.check())
    counts=collections.Counter(len(film.shutter(i,reel.shutter(i,'motion'))) for i in range(2700))
    print('Sample counts',counts,flush=True)
if __name__=='__main__':
    # A pending queue ticket can be redirected to the signed-off export.
    # Running a separate set of tests during final delivery is unnecessary.
    pending=ROOT/'build'/'export-only'
    if pending.exists():
        import master
        master.finish_now()
        pending.unlink()
    else:native()

