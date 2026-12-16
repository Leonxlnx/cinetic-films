"""Inspect the nominated detail positions and report isolated pose costs."""
from story import *
from proofs import make_grid

def check(tag):
    chosen=[(76,853,523),*details()]
    guard.budget(ROOT,10)
    c=Canvas(W)
    a=Spectrum(c)
    crops=[]
    thumbs=[]
    times=[]
    for j,(f,cx,cy) in enumerate(chosen):
        if j%4==0:guard.budget(ROOT,10)
        before=time.perf_counter()
        c.start(f)
        show(c,a,f)
        frame_image=c.image()
        seconds=time.perf_counter()-before
        times.append(dict(frame=f,seconds=round(seconds,5)))
        w,h=414,232
        x=clamp(cx-w//2,0,W-w)
        y=clamp(cy-h//2,0,H-h)
        crops.append(frame_image.crop((x,y,x+w,y+h)))
        thumbs.append(frame_image.resize((414,232),Image.Resampling.LANCZOS))
        print(f'{f} {seconds*1000:.1f} ms  {c.atlas.stats()}',flush=True)
    make_grid(crops,4).save('proof/'+tag+'-native.png',compress_level=2)
    make_grid(thumbs,4).save('proof/'+tag+'-small.jpg',quality=96,subsampling=0)
    exportjson('test/'+tag+'.json',times)
    c.gpu()
    c.release()
    size()
if __name__=='__main__':check(*sys.argv[1:])

