"""A/B camera movement study. Left is the first camera. Right is the wider arc.
The lower projections are 2:1 macro views of the moving suspension from the same time."""
from optics import *
import dawn, cinema
from reel import board_frames, render

def scene(p,f):
    p.clear()
    im=original(105)
    for i,fn in enumerate((dawn.motion_base,dawn.motion_orbit)):
        if not i:
            t=linear(f,663,932)
            t=.52*smooth(t)+.48*linear(f,680,939)
        else:t=cinema.projection_clock(f)
        cam=fn(t)
        for j in (0,1):
            with p.scope(960*i,540*j,.50 if j==0 else .86):
                w=1920. if j==0 else 960/.86
                h=1080. if j==0 else 540/.86
                p.clip(0,0,w,h)
                if j:p.c.translate(w*.5-960,h-1079)
                dawn.mesh(p,dawn.horizon(),cam,im)
                dawn.mesh(p,dawn.canopy(),cam,im,False,True)
def timing():
    # Test CPU texture sampling with a true 1080 camera, not a rescaled preview.
    import time, cv2
    cv2.setNumThreads(1)
    src=R(30,8,4577,2574.5625)
    dst=R(0,0,1920,1080)
    im=original(105)
    a=im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    rows=[]
    for fmt in [sk.ColorType.kRGBA_8888_ColorType,sk.ColorType.kBGRA_8888_ColorType]:
        for color in (None,SRGB):
            surface=sk.Surface.MakeRaster(sk.ImageInfo.Make(1920,1080,fmt,sk.AlphaType.kPremul_AlphaType,color))
            c=surface.getCanvas()
            def bench(name,fn,n=2):
                t=time.perf_counter()
                for j in range(n):fn()
                row=[str(fmt)[11:15],bool(color),name,round((time.perf_counter()-t)*1000/n,1)]
                rows.append(row)
                print(row,flush=True)
            bench('solid',lambda:c.clear(rgba(INK)))
            bench('raw',lambda:c.drawImage(im,0,0))
            bench('strict',lambda:c.drawImageRect(im,src,dst,LINEAR))
            if color is None:
                unowned=sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,copy=False)
                bench('unmanaged',lambda:c.drawImageRect(unowned,src,dst,LINEAR))
                bench('nearest',lambda:c.drawImageRect(unowned,src,dst))
    tr=np.array([[4577/1920,0,30],[0,4577/1920,8]])
    bench('cv film',lambda:cv2.warpAffine(a,tr,(1920,1080),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_LINEAR))
    bench('cv view',lambda:cv2.resize(a,(1920,1080),interpolation=cv2.INTER_LINEAR))
if __name__=='__main__':
    assert dawn.validate()<.003
    timing()
    m=sys.modules[__name__]
    board_frames(m,[700,767,815,874],'orbit',512,2)
    render(m,'orbit',704,674,874,ROOT/'proof'/'score-first.wav',16.5,'veryfast','dry')

