"""A bounded raster stage. Calling this script produces one isolated still."""
from pathlib import Path
import sys
import argparse, time, os, json, hashlib, zlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import skia as sk
from shutter import FPS,LENGTH,STOP,exposure,summary
from signature import finish
from exposure import stage as active_stage
from studio import W,H

def script_receipt():
    # Fingerprint rendering inputs only. Changes to sound and editorial
    # receipts need not invalidate a previously approved camera negative.
    files={}
    for mod in tuple(sys.modules.values()):
        p=getattr(mod,'__file__',None)
        if p:
            p=Path(p).resolve()
            if p.parent==D and p.suffix=='.py':
                files[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    for family in ('plusjakartasans','hankengrotesk','lato'):
        for p in (D/'fonts'/family).rglob('*.ttf'):
            files[p.relative_to(D).as_posix()]=hashlib.sha256(p.read_bytes()).hexdigest()
    files['skia_version']=sk.__version__
    files['numpy_version']=np.__version__
    files['opencv_version']=cv2.__version__
    return files

def crc(frame):return format(zlib.crc32(memoryview(frame)),'08x')

class Stage:
    def __init__(self,width=1920,check=False):
        if width<=0 or width%32:raise ValueError('Width must be a positive multiple of 32')
        self.w=width
        self.h=width*9//16
        shape=(self.h,self.w,4)
        self.rgba=np.empty(shape,dtype=np.uint8)
        self.output=np.empty_like(self.rgba)
        self.work=np.empty(shape,dtype=np.float32)
        self.hold=None
        self.check=check
        # The raster memory is explicitly little-endian BGRA. There is no
        # window, display capture, implicit GPU conversion or GPU allocation.
        info=sk.ImageInfo.Make(self.w,self.h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.rgba,self.w*4)
        if self.surface is None:raise RuntimeError('No raster surface')
        self.pen=self.surface.getCanvas()
        self.pen.scale(self.w/W,self.h/H)
        self.count=0
    def draw(self,t):
        c=self.pen
        c.clear(sk.ColorTRANSPARENT)
        with active_stage(c,self.rgba):finish(c,float(t))
        if c.getSaveCount()!=1:
            raise RuntimeError(f'Unbalanced save stack at {t}')
        x=self.rgba
        if self.check:
            alpha=cv2.extractChannel(x,3)
            miss=cv2.countNonZero(cv2.compare(alpha,255,cv2.CMP_NE))
            if miss:
                raise RuntimeError(f'Unpainted background at {t}: {miss} samples, minimum {alpha.min()}')
        self.count+=1
        return x
    def frame(self,f):
        if not isinstance(f,int) or not 0<=f<LENGTH:raise ValueError(f)
        if self.hold is not None and f>=STOP:return self.hold
        samples=exposure(f)
        if len(samples)==1:
            y=self.draw(f)
            if f>=STOP:
                self.hold=y.copy()
                return self.hold
            return y
        total=0.
        for t,w in samples:
            x=self.draw(t)
            total+=w
            if total==w:np.copyto(self.work,x,casting='safe')
            else:cv2.accumulateWeighted(x,self.work,w/total)
        cv2.convertScaleAbs(self.work,dst=self.output)
        return self.output

def still(f,width,strict=True,prefix='isolated'):
    guard.budget(D,10)
    summary()
    start=time.perf_counter();cpu0=time.process_time()
    stage=Stage(width,strict)
    a=stage.frame(f)
    elapsed=time.perf_counter()-start;cpu=time.process_time()-cpu0
    token=crc(a)
    out=D/'cache'/f'{prefix}-{f}-{width}.png'
    ok=cv2.imwrite(str(out),a,[cv2.IMWRITE_PNG_COMPRESSION,2])
    if not ok:raise OSError(str(out))
    print(out.name,'samples',stage.count,'elapsed',round(elapsed,4),'CPU',round(cpu,4),token,
          'host memory MiB',round(guard.psutil.Process().memory_info().rss/(2**20)),flush=True)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('frame',type=int)
    p.add_argument('--width',type=int,default=1920)
    args=p.parse_args()
    still(args.frame,args.width)
