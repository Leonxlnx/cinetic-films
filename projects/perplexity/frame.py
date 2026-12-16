"""A single, deterministic time sample. All world sizes are in native pixels."""
from machine import *
from paper import *
from studio import Stage,require_gate
from contextlib import contextmanager
from dataclasses import dataclass
from math import hypot,atan2,asin,acos,tan,floor,ceil
import time,os,json
import ui

FPS=60
LENGTH=2700
W,H=1920,1080
COAL='#080d0f'
INK=ui.INK
CYAN='#51c6cf'
@lru_cache(maxsize=256)
def _cubic_solve(y,px,qx):
    """Inverse x coordinate of a monotone unit cubic. Subsample determinism."""
    t=y
    for _ in range(7):
        a,b,c=1.-t,1.-2.*t,3.*t
        x=3.*px*t*a*a+3.*qx*t*t*a+t*t*t
        dx=3.*px*a*(a-2.*t)+c*qx*(2.-3.*t)+c*t
        if abs(dx)<1.e-7:break
        t=sat(t-(x-y)/dx)
    return t
def curve(f,start,end,handles=(.24,.0,.22,1.)):
    """Bezier time with explicit handles. Smooth exits and weighted contacts."""
    x=norm(f,start,end)
    if x==0 or x==1:return x
    a,b,c,d=handles
    return bez3(0,b,d,1,_cubic_solve(x,a,c))
def keys(f,points):
    """Monotone weighted stops. A third entry on a point is a time handle."""
    if f<=points[0][0]:return points[0][1]
    if f>=points[-1][0]:return points[-1][1]
    for p,q in zip(points,points[1:]):
        if f<=q[0]:
            return mix(p[1],q[1],curve(f,p[0],q[0],p[2]) if len(p)>2 else smooth(f,p[0],q[0]))
    raise AssertionError(f)
def sinc(f,a,b,c):return sin(pi*norm(f,a,b))**c
def watch(f,a,b,c,d):return smooth(f,a,b)*smooth(f,d,c)
def delta(f,fn):return fn(f+.5)-fn(f-.5)
def ellipse(p,o,q,t):
    return tuple(bez2(x,y,z,t) for x,y,z in zip(p,o,q))
def mix2(a,b,v):
    return tuple(mix(x,y,v) for x,y in zip(a,b))
def path_clip(c,path):
    c.clipPath(path,doAntiAlias=True)
@contextmanager
def stencil(c,path):
    c.save()
    path_clip(c,path)
    try:yield
    finally:c.restore()
def closed_spline(points):
    """Round a sampled contour with a quadratic B-spline."""
    p=sk.Path()
    last=points[-1]
    p.moveTo(*mix2(last,points[0],.5))
    for j in range(len(points)):
        p.quadTo(*points[j],*mix2(points[j],points[(j+1)%len(points)],.5))
    p.close()
    return p
def ink_bounds(text,size=16,wt=440,ls=0):
    p,w=run(text,wt,FONT,ls)
    b=p.computeTightBounds()
    return np.array([b.left(),b.top(),b.right(),b.bottom()])*size
def type_anchor(text,x,y,size,wt,ls):
    b=ink_bounds(text,size,wt,ls)
    return x-.5*(b[0]+b[2]),y-.5*(b[1]+b[3])-.342*size
def letter_x(text,token,size,wt,ls,start=0):
    n=text.index(token,start)
    return width(text[:n],size,wt,ls)+(ls*size if n>0 else 0.)
def rgb_clear(c,code):
    c.clear(color(code))
def stop_clear(c):
    c.clear(sk.ColorTRANSPARENT)
def blue_black(c):
    # Same physically flagged cyclorama as optics.glsl. Used only when
    # a graphic needs a matte under the rendered material.
    p=sk.Paint()
    p.setShader(sk.GradientShader.MakeRadial((982.,367.),1050.,[color('#080e12'),color('#060b0e'),color('#05090c')],[.0,.62,1.]))
    c.drawRect(xywh(0,0,W,H),p)

class Frame:
    def __init__(self,lens,f):
        self.parent=lens
        self.w,self.h=lens.dim
        self.z=self.w/W
        self.f=float(f)
        self.stage=lens.stage
        self.assets=lens.assets
        self.quality=lens.quality
        self.rgba=None
        self.surface=None
        self.c=None
    def cfg(self,kw):
        return {'quality':self.quality,**kw}
    def start(self,fill=PAPER):
        if self.rgba is not None:raise AssertionError('Starting twice')
        self.rgba,self.surface,self.c=plate(self.w,self.h,fill)
        self.c.scale(self.z,self.z)
        return self.c
    def take(self,scene='orb',**kw):
        if self.rgba is not None:raise AssertionError('Starting twice')
        key=self.parent.locked
        if key is not None and key[0]==scene:
            # A separately exposed 3D insert. The front typography and
            # moving aperture receive their own, shorter sampled shutter.
            if self.parent.plate is None:
                self.parent.plate=self.stage.snap(scene,**self.cfg(key[1]))
            self.rgba=self.parent.plate.copy()
        else:
            self.rgba=self.stage.copy(scene,**self.cfg(kw))
        self.surface=sk.Surface(self.rgba,colorType=sk.ColorType.kRGBA_8888_ColorType)
        self.c=self.surface.getCanvas()
        self.c.scale(self.z,self.z)
        return self.c
    def optical(self,scene='orb',**kw):
        return image(self.stage.snap(scene,**self.cfg(kw)))
    def influence(self,scene,kw):
        """Conservative projected bounds. Keep original pixel coordinates."""
        r=kw['radius']
        x,y=kw['center']
        if scene=='orb':
            e=abs(kw.get('squeeze',0.))
            rx=r*(1.+e)+7.
            ry=r*(1.+1.8*e)+7.
        elif scene=='study' and kw.get('style')==3:
            roll=kw['squeeze']
            x-=r*cos(kw['pose'])*sin(roll)
            y+=r*cos(kw['pose'])*cos(roll)
            rx=ry=r*1.013+8.
        elif scene=='membrane':
            rx=r+6.
            ry=kw['control'][0]*(1.+1.4*kw['control'][1])+7.
        else:
            return (0,0,self.w,self.h)
        x0=max(0,floor((x-rx)*self.z)-3)
        y0=max(0,floor((y-ry)*self.z)-3)
        x1=min(self.w,ceil((x+rx)*self.z)+3)
        y1=min(self.h,ceil((y+ry)*self.z)+3)
        return x0,y0,max(0,x1-x0),max(0,y1-y0)
    def lay(self,scene='orb',**kw):
        """Composite a rendered layer, cropped to its physical influence."""
        cfg=self.cfg(kw)
        clear=cfg.get('backdrop',1.)<=0.
        region=self.influence(scene,cfg) if clear else (0,0,self.w,self.h)
        x,y,w,h=region
        if not (w and h):return
        if w<self.w or h<self.h:
            pixels=self.stage.partial(region,scene,**cfg)
        else:
            pixels=self.stage.snap(scene,**cfg)
        mode=sk.AlphaType.kUnpremul_AlphaType if clear else sk.AlphaType.kOpaque_AlphaType
        # Keep the contiguous array alive until the synchronous raster draw.
        bitmap=sk.Image.fromarray(pixels,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=mode,copy=False)
        self.c.save()
        self.c.resetMatrix()
        self.c.drawImage(bitmap,x,y)
        self.c.restore()
    def photo(self,identity,scene='orb',wh=(512,512),**kw):
        if identity not in self.assets:
            self.stage.resize(*wh)
            self.assets[identity]=image(self.stage.snap(scene,viewport=wh,quality=2,**kw))
            self.stage.resize(self.w,self.h)
        return self.assets[identity]
    def finish(self):
        if self.rgba is None:raise AssertionError('Unlit sample')
        return self.rgba

class Edit:
    def __init__(self,width=1920,quality=1):
        require_gate()
        w=int(width)
        assert w*9%16==0
        self.dim=w,(w*9)//16
        self.quality=quality
        self.stage=Stage(*self.dim)
        self.assets={}
        self.setup={}
        self.locked=None
        self.plate=None
    def sample(self,f,draw):
        s=Frame(self,f)
        draw(s)
        return s.finish()
    def close(self):
        for v in self.assets.values():
            if hasattr(v,'close'):v.close()
        self.stage.shutdown()
        self.assets.clear()
def proof(name,recipes,width=752,cols=2,render_width=1920,native=(),quality=2):
    """Different poses on a static design sheet. No sequential frame output."""
    require_gate()
    ed=Edit(render_width,quality)
    smallh=int(round(width*9/16))
    sheet=Image.new("RGB",(width*cols,smallh*ceil(len(recipes)/cols)),(31,35,34))
    for j,recipe in enumerate(recipes):
        f,draw=recipe
        t=time.monotonic()
        array=ed.sample(f,draw)
        im=Image.fromarray(array).convert("RGB")
        if j in native:
            im.save(P/'proofs'/f'{name}-{j}.png')
        v=im.resize((width,smallh),Image.Resampling.LANCZOS)
        sheet.paste(v,(j%cols*width,j//cols*smallh))
        print(name,j,'frame',f,draw.__name__,'ms',round(1000*(time.monotonic()-t)),flush=True)
    ed.close()
    sheet.save(P/'proofs'/f'{name}.jpg',quality=96,subsampling=0)
