"""A three-object raster specimen for the two legal Skia storage orders.

Exercises a high-speed local type overlay, an unchanged publish pane and
a short cursor exposure without drawing a scene or exporting animation.
"""
from pathlib import Path
import math,sys,contextlib,json,time,statistics
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from vector import *
from controls import deploy
from opening import line
from stage import Stage
from interface import header
from studio import PUBLISH_X,PUBLISH_Z
from motion import shutter

def call(st,mode):
    buf=st.buf
    name=mode.split('_')[0]
    native=name=='bgra'
    typ=sk.kBGRA_8888_ColorType if native else sk.kRGBA_8888_ColorType
    st.surface=sk.Surface.MakeRasterDirect(
        sk.ImageInfo.Make(1920,1080,typ,sk.AlphaType.kPremul_AlphaType),
        buf,1920*4)
    st.c=c=st.surface.getCanvas()
    c.clear(color(0xe4f0e2))
    bounds=rect(207.,424.,1506.,220.)
    samples=shutter(135,8,.323,[0])
    times={}
    @contextlib.contextmanager
    def test(name):
        start=time.perf_counter();cpu=time.process_time()
        yield
        times[name]=[round(1000.*(time.perf_counter()-start),1),round(1000.*(time.process_time()-cpu),1)]
    with test('eight isolated strokes'):
        for t in samples:line(c,t)
    c.clear(color(0xe4f0e2))
    with test('eight Plus layers'):
        st.average(bounds,samples,lambda t:line(c,t))
    ref=buf.copy()
    c.clear(color(0xe4f0e2))
    with test('eight pixel exposures'):
        c.save();c.clipRect(bounds,sk.ClipOp.kIntersect,False)
        b=c.getDeviceClipBounds()
        roi=buf[b.top():b.bottom(),b.left():b.right()]
        base=roi.copy()
        acc=np.zeros_like(base,dtype=np.uint16)
        for t in samples:
            np.copyto(roi,base)
            line(c,t)
            cv.add(roi,acc,dst=acc,dtype=cv.CV_16U)
        cv.convertScaleAbs(acc,dst=roi,alpha=1/len(samples))
        c.restore()
    err=cv.absdiff(ref,buf)
    times['difference']=[round(float(err.mean()),5),int(err.max())]
    with test('cursor'):
        st.frame=1657
        st.cursor_times=shutter(1657,11,.345,[0])
        st.cursor(lambda t:(1613.-2.1*(t-1657.),143.+18.*(t-1657.),1.8,"arrow",1.,.0))
    with move(c,PUBLISH_X,0.,PUBLISH_Z):
        with test('header'):
            header(c)
        with test('deploy'):
            deploy(c,1711,None)
        with test('deploy repeat'):
            deploy(c,1711,None)
    with test('faded group'):
        with move(c,0.,0.,1.,alpha=.85,bounds=bounds):
            line(c,134.)
    with test('flat matte'):
        raw=st.buf.copy()
        raw[:,:,3]=141
        im=sk.Image.fromarray(raw,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=False)
        c.drawImage(im,0.,0.)
    with test('flat matte cv'):
        mask=cv.bitwise_not(cv.extractChannel(raw,3))
        cv.multiply(buf,cv.merge([mask]*4),dst=buf,scale=1./255.)
        cv.add(buf,raw,dst=buf)
    print(mode,times,flush=True)
    return times

if __name__=="__main__":
    guard.budget(P,10)
    r=Stage()
    result={}
    for mode in ('rgba','bgra','rgba_2','bgra_2'):
        result[mode]=call(r,mode)
    (P/'review'/'layer-cost.json').write_text(json.dumps(result,indent=2))
    r.close()
