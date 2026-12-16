"""CPU vector stage with separately rendered linear-light specimen passes.

All authored coordinates use 1920 × 1080 reference pixels. A crop only
changes the specimen camera's viewport. Text retains its design size.
"""
from pathlib import Path
import math,sys,contextlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from vector import *
from garden import Garden,Pose
from water import dew

class Stage:
    def __init__(self,width=1920,quality=2,variant='A',cached=False):
        self.width=width
        self.height=round(width*9/16)
        self.ratio=width/1920.
        self.variant=variant
        self.cached=cached
        self.quality=quality
        self.buf=np.zeros((self.height,self.width,4),np.uint8)
        # BGRA is Skia's native Windows surface. Keep it through the
        # encoder boundary to avoid per-widget image conversions.
        info=sk.ImageInfo.Make(self.width,self.height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.buf,self.width*4)
        self.c=self.surface.getCanvas()
        self.c.scale(self.ratio,self.ratio)
        self.f=0.
        self.frame=0
        self.samples=1
        self.garden=None
        self.history={}
        self.freeze_specimen=False
        self.plate=0
        self.cursor_times=()
        self.surface_times=()
        self.foreground_times=()
        self.optical_samples=0
        self.vram_reads=0

    def close(self):
        if self.garden is not None:self.garden.close()
        self.garden=None
        self.history.clear()

    def begin(self,f,frame=None,samples=1):
        active=int(math.floor(f+.5)) if frame is None else frame
        if active!=self.frame:
            self.history.clear()
        self.f=f;self.frame=active;self.samples=samples;self.plate=0
        if self.c.getSaveCount()!=1:
            raise RuntimeError(f'{self.frame} leaked an unbalanced canvas state')
        self.c.clear(color(WHITE))
        return self.c

    def specimen(self,p,crop=None,alpha=1.,reuse=False,path=None):
        if self.garden is None:
            self.garden=Garden(self.width,self.height,self.quality,debug=True,cached=self.cached)
        if alpha<=.001:return
        if crop is None:crop=(0.,0.,1920.,1080.)
        x,y,w,h=crop
        if w<.02 or h<.02:return
        area=tuple(i*self.ratio for i in crop)
        self.plate+=1
        reuse=reuse or self.freeze_specimen
        key=(self.plate,tuple(crop)) if self.freeze_specimen else (tuple(vars(p).values()),tuple(crop))
        stored=self.history.get(key) if reuse else None
        if stored is None:
            left=max(0,math.floor(area[0]))
            right=min(self.width,math.ceil(area[0]+area[2]))
            bottom=max(0,math.floor(self.height-area[1]-area[3]))
            top=min(self.height,math.ceil(self.height-area[1]))
            if right<=left or top<=bottom:return
            if path and self.surface_times:
                series=[path(t) for t in self.surface_times]
                for sample in series:
                    sample.dusk=p.dusk
                    sample.matte=p.matte
                frame=self.garden.exposed(series,area)
                self.optical_samples+=len(series)
            else:
                frame=self.garden.show(p,area)
                self.optical_samples+=1
            blob=frame.read(viewport=(left,bottom,right-left,top-bottom),components=4,alignment=1)
            raw=np.frombuffer(blob,np.uint8).reshape((top-bottom,right-left,4))
            image=sk.Image.fromarray(raw,colorType=sk.ColorType.kRGBA_8888_ColorType,
                                       alphaType=sk.AlphaType.kPremul_AlphaType,copy=False)
            self.vram_reads+=1
            if reuse and len(self.history)<4:self.history[key]=(image,blob,left,bottom,raw)
        else:
            image,blob,left,bottom,raw=stored
        c=self.c
        if alpha>=.9999 and c.getSaveCount()==1:
            upper=self.height-bottom-raw.shape[0]
            target=self.buf[upper:upper+raw.shape[0],left:left+raw.shape[1]]
            if p.matte<.5:
                cv.cvtColor(raw[::-1],cv.COLOR_RGBA2BGRA,dst=target)
            else:
                front=cv.cvtColor(raw[::-1],cv.COLOR_RGBA2BGRA)
                inverse=cv.bitwise_not(cv.extractChannel(front,3))
                cv.multiply(target,cv.merge([inverse]*4),scale=1./255.,dst=target)
                cv.add(target,front,dst=target)
            return
        c.save()
        if crop!=(0.,0.,1920.,1080.):cut(c,x,y,w,h)
        c.resetMatrix()
        c.translate(0,self.height)
        c.scale(1,-1)
        if alpha>.998:c.drawImage(image,left,bottom)
        else:c.drawImage(image,left,bottom,sk.SamplingOptions(),pen(WHITE,alpha))
        c.restore()

    def density(self,times,steps,gate=1.):
        """Subdivide the same exposure for a much faster small object."""
        n=len(times)
        if n<2 or steps<=n:return times
        cap=13 if self.quality>2 else (10 if self.quality>1 else 6)
        steps=min(cap,max(n,int(math.ceil(steps))))
        if n>=steps:return times
        duration=(max(times)-min(times))*(n/(n-1))*gate
        return tuple(self.frame+((j+.5)/steps-.5)*duration for j in range(steps))

    def average(self,bounds,items,draw):
        """Integrate vector coverage with a local 16-bit pixel sum.

        Source-over is affine in the premultiplied color and coverage of
        a sample. Drawing each sample on the identical clean plate and
        averaging the results avoids an 8-bit additive rounding staircase.
        """
        c=self.c
        c.save()
        c.clipRect(bounds,sk.ClipOp.kIntersect,False)
        b=c.getDeviceClipBounds()
        if b.isEmpty():
            c.restore()
            return
        pixels=self.buf[b.top():b.bottom(),b.left():b.right()]
        clean=pixels.copy()
        acc=np.empty_like(clean,dtype=np.uint16)
        for i,item in enumerate(items):
            if i:np.copyto(pixels,clean)
            draw(item)
            if not i:np.copyto(acc,pixels)
            else:cv.add(pixels,acc,dst=acc,dtype=cv.CV_16U)
        cv.convertScaleAbs(acc,dst=pixels,alpha=1./len(items))
        c.restore()

    def layer(self,bounds,draw,steps=0,gate=1.):
        """Expose a small moving type or control group on its own layer."""
        times=self.density(self.foreground_times,steps,gate)
        if not times:
            draw(self.f)
            return
        self.average(bounds,times,draw)

    def cursor(self,path):
        # The foreground gesture can be exposed independently of an
        # moving print or application surface. Both keep native cadence.
        if not self.cursor_times:
            pos=path(self.f)
            if pos is not None:pointer(self.c,*pos)
            return
        positions=[path(t) for t in self.cursor_times]
        visible=[v for v in positions if v is not None]
        if not visible:return
        if len(visible)>1:
            scale=abs(self.c.getTotalMatrix().getScaleX())
            travel=scale*math.hypot(max(q[0] for q in visible)-min(q[0] for q in visible),
                                    max(q[1] for q in visible)-min(q[1] for q in visible))
            times=self.density(self.cursor_times,math.ceil(1.+travel*1.48),.966)
            if len(times)>len(positions):
                positions=[path(t) for t in times]
                visible=[v for v in positions if v is not None]
        x=min(v[0]-19.*v[2] for v in visible)
        y=min(v[1]-19.*v[2] for v in visible)
        width=max(v[0]+34.*v[2] for v in visible)-x
        height=max(v[1]+43.*v[2] for v in visible)-y
        def capture(pos):
            if pos is not None:pointer(self.c,*pos)
        self.average(rect(x,y,width,height),positions,capture)

    def drop(self,x,y,radius,**kwargs):
        s=self.ratio
        dew(self.buf,x*s,y*s,radius*s,**kwargs)

    def photograph(self):
        return cv.cvtColor(self.buf,cv.COLOR_BGRA2BGR)

    def save(self,name,quality=97):
        dst=P/'review'/name
        if not cv.imwrite(str(dst),self.photograph(),[cv.IMWRITE_JPEG_QUALITY,quality]):
            raise OSError(dst)

def mount(pair,angle,bend,gap,*,field=1.,time=0.,cx=.5,cy=.5,focal=.167,aperture=7.,matte=1.,ink=(0.,0.,0.,0.),sun=0.):
    return Pose(open=1.,yaw=0,elev=0,time=time,target=0.,field=field,cx=cx,cy=cy,focal=focal,aperture=aperture,sun=sun,
                exhibit=(2. if pair else 1.,gap,bend,angle),paper=1.,matte=matte,ink=ink)
