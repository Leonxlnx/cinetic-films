"""The Count-In. Display typography, local ink effects and CPU compositing.

Coordinates are always 1920 by 1080. An editorial word uses its measured,
fully shaped ink coordinates even as it is carved into a transfer mask.
"""
from common import *
import skia as sk
from math import sin,cos,pi,hypot,sqrt,tau,atan2,exp,floor,ceil
import lettering
from contextlib import contextmanager
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
W,H=1920,1080
CX,CY=960,540

# The site palette at research time. The editorial ink and focus are burgundy.
CANVAS=0xfffff7f2
CHALK=0xfffffafc
WHITE=0xffffffff
BLACK=0xff110a0d
INK=0xff27181e
PLUM=0xff390a1a
WINE=0xff651a39
ROSE=0xffffe5f7
PINK=0xfff4d7ea
MAUVE=0xffab5c86
CORAL=0xffff5340
TOMATO=0xffe62324
MELON=0xffffb297
CREAM=0xffffe8db
MINT=0xffbbe3be
GREEN=0xff185542
LILAC=0xffdcdcff
IRIS=0xffa3a3ee
BLUE=0xff3434ab
NIGHT=0xff0c0b5f
VIOLET=0xff681af2
LAVENDER=0xffead9ff
UI=0xff28272b
SMOKE=0xff77767d
BORDER=0xffdedde1
GHOST=0xfff7f6f7
PX=sk.ColorType.kBGRA_8888_ColorType
ALPHA=sk.AlphaType.kPremul_AlphaType
OPAQUE=sk.AlphaType.kOpaque_AlphaType
PLUS=sk.BlendMode.kPlus
OVER=sk.BlendMode.kSrcOver
MULT=sk.BlendMode.kMultiply
IN=sk.BlendMode.kDstIn
OUT=sk.BlendMode.kDstOut
SRC=sk.BlendMode.kSrc
AA=sk.SamplingOptions(sk.FilterMode.kLinear)
MIP=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
CRISP=sk.SamplingOptions(sk.CubicResampler.Mitchell())
SCREEN=sk.BlendMode.kScreen
DISPLAY=FONTS/'dmsans.ttf'
INTERFACE=FONTS/'instrumentsans.ttf'
FULLRECT=sk.Rect.MakeWH(W,H)

def rgb(c):return ((c>>16)&255,(c>>8)&255,c&255)
def color(r,g,b,a=255):return (int(a)<<24)|(int(r)<<16)|(int(g)<<8)|int(b)
def tint(c,a):return (c&0xffffff)|(round(((c>>24)&255)*bound(a))<<24)
def blend(c1,c2,a):
    a=bound(a)
    return sum(round(mix((c1>>i)&255,(c2>>i)&255,a))<<i for i in [24,16,8,0])
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def bounds(l,t,r,b):return sk.Rect.MakeLTRB(l,t,r,b)
def point(r,u=.5,v=.5):return r.left()+u*r.width(),r.top()+v*r.height()
def center(x,y,w,h):return rect(x-w*.5,y-h*.5,w,h)
def between(a,b,u):return sk.Rect.MakeLTRB(*(mix(x,y,u) for x,y in zip(tuple(a),tuple(b))))

def paint(c=WHITE,a=1,*,mode=OVER,soft=0,width=0,shader=None):
    p=sk.Paint(AntiAlias=True,Color=tint(c,a),BlendMode=mode)
    if shader is not None:p.setShader(shader)
    if soft>.12:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,soft,True))
    if width>0:
        p.setStrokeWidth(width)
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p

def linear(x0,y0,x1,y1,cols,pos=None):
    return sk.GradientShader.MakeLinear([(x0,y0),(x1,y1)],cols,pos,sk.TileMode.kClamp)
def radial(x,y,r,cols,pos=None):
    return sk.GradientShader.MakeRadial((x,y),r,cols,pos,sk.TileMode.kClamp)
def box(c,r,col,radius=0,a=1,**kw):
    if a<=.001 or r.width()<=0 or r.height()<=0:return
    p=col if isinstance(col,sk.Paint) else paint(col,a,**kw)
    if radius>0:c.drawRoundRect(r,radius,radius,p)
    else:c.drawRect(r,p)
def fill(c,col,a=1):
    if a>=1 and (col>>24)==255 and c.isClipRect() and not c.isClipEmpty():
        c.drawColor(col)
    elif a>0:c.drawColor(tint(col,a))
def seg(c,x,y,X,Y,col=INK,width=1,a=1,**kw):
    if a>0:c.drawLine(x,y,X,Y,paint(col,a,width=width,**kw))
def disk(c,x,y,r,col=INK,a=1,**kw):
    if a>0 and r>0:c.drawCircle(float(x),float(y),float(r),paint(col,a,**kw))
def poly(points,closed=True):
    p=sk.Path()
    p.moveTo(*points[0])
    for xy in points[1:]:p.lineTo(*xy)
    if closed:p.close()
    return p
def draw(c,p,col=INK,a=1,**kw):
    if a>0:c.drawPath(p,col if isinstance(col,sk.Paint) else paint(col,a,**kw))
def oval(c,x,y,w,h,col=WHITE,a=1,**kw):
    if a>0:c.drawOval(center(x,y,w,h),paint(col,a,**kw))
@contextmanager
def save(c):
    c.save()
    try:yield c
    finally:c.restore()
@contextmanager
def clipped(c,r,corner=0):
    c.save()
    try:
        if corner:c.clipRRect(sk.RRect.MakeRectXY(r,corner,corner),True)
        else:c.clipRect(r,True)
        yield c
    finally:c.restore()
@contextmanager
def posed(c,x=0,y=0,s=1,y_scale=None,rot=0,pivot=(0,0)):
    c.save()
    try:
        c.translate(x+pivot[0],y+pivot[1])
        if rot:c.rotate(rot)
        if s!=1 or y_scale is not None:c.scale(s,s if y_scale is None else y_scale)
        if pivot!=(0,0):c.translate(-pivot[0],-pivot[1])
        yield c
    finally:c.restore()
def dataimg(x,alpha=False):
    """The source is our own generated BGRA plate, already premultiplied."""
    return sk.Image.fromarray(np.ascontiguousarray(x,dtype='uint8'),colorType=PX,alphaType=ALPHA if alpha else OPAQUE,copy=True)
def image(c,x,r,a=1,mode=OVER,samp=AA):
    if a>0 and not r.isEmpty():c.drawImageRect(x,r,samp,paint(WHITE,a,mode=mode))
def exposure_sample(c,x,r,weight,samp=AA):
    """Linear temporal weighting in a premultiplied half-float surface.

    Unlike a display opacity this coefficient must survive two dozen
    divisions of one. In particular 1/22 quantized to 8 bits gains 3.5%.
    """
    if weight<=0 or r.isEmpty():return
    p=sk.Paint(AntiAlias=True,Color=WHITE,BlendMode=PLUS)
    p.setAlphaf(float(weight))
    c.drawImageRect(x,r,samp,p)
@contextmanager
def exposure_surface(c,bounds_):
    clip=c.getLocalClipBounds()
    l=max(bounds_.left(),clip.left())
    r=min(bounds_.right(),clip.right())
    t=max(bounds_.top(),clip.top())
    b=min(bounds_.bottom(),clip.bottom())
    if l>=r or t>=b:
        yield None
        return
    scale=max(.125,min(1.7,abs(c.getTotalMatrix().getScaleX())))
    l=floor(l*scale)/scale
    t=floor(t*scale)/scale
    w,h=ceil((r-l)*scale),ceil((b-t)*scale)
    info=sk.ImageInfo.Make(w,h,sk.ColorType.kRGBA_F16_ColorType,ALPHA)
    surface=sk.Surface.MakeRaster(info)
    d=surface.getCanvas()
    d.clear(0);d.scale(scale,scale);d.translate(-l,-t)
    yield d
    image(c,surface.makeImageSnapshot(),rect(l,t,w/scale,h/scale))
def sample_change(c,f,extent,draw_state,travel,shutter=.28,max_samples=18):
    """Expose a changing local silhouette without dragging the entire picture.

    `draw_state(target, sample_time)` is evaluated at the centers of equal
    divisions of one physical shutter. A known speed bound permits fewer
    samples as the movement settles.
    """
    scale=max(.125,min(1.7,abs(c.getTotalMatrix().getScaleX())))
    count=max(1,min(max_samples,ceil(travel*shutter*scale/.92)))
    if count==1:
        draw_state(c,f)
        return
    clip=c.getLocalClipBounds()
    l=floor(max(extent.left(),clip.left())*scale)/scale
    t=floor(max(extent.top(),clip.top())*scale)/scale
    w=ceil((min(extent.right(),clip.right())-l)*scale)
    h=ceil((min(extent.bottom(),clip.bottom())-t)*scale)
    if w<1 or h<1:return
    envelope=rect(l,t,w/scale,h/scale)
    ss,dd=layer(w,h)
    dd.scale(scale,scale);dd.translate(-l,-t)
    with exposure_surface(c,envelope) as d:
        if d is None:return
        for i in range(count):
            dd.clear(0)
            draw_state(dd,f+shutter*((i+.5)/count-.5))
            exposure_sample(d,ss.makeImageSnapshot(),envelope,1/count)
def layer(w=W,h=H,base=0):
    s=sk.Surface(int(w),int(h)); c=s.getCanvas();c.clear(base)
    return s,c
def pixels(x):
    return x.toarray(colorType=PX,alphaType=ALPHA)
def jpg(path,img,q=96):
    x=pixels(img) if isinstance(img,sk.Image) else img
    ok=cv2.imwrite(str(path),x[:,:,:3],[cv2.IMWRITE_JPEG_QUALITY,q])
    assert ok
@lru_cache(maxsize=384)
def face(text,size,weight=460,track=-.018,ui=False):
    if ui:
        axes={'wght':weight,'wdth':100}
        t=INTERFACE
    else:
        axes={'wght':weight,'opsz':max(10,min(40,size*.365))}
        t=DISPLAY
    return lettering.shape(t,text,tracking=track,axes=axes)

@lru_cache(maxsize=384)
def run(text,size=124,weight=460,track=-.018,ui=False):
    return face(text,size,weight,track,ui).place(size,0,0,align=.5,center_ink=True)

def inkdim(ink):l,t,r,b=ink.ink;return r-l,b-t
def tw(text,size,weight=460,track=-.018,ui=False):
    return inkdim(run(text,size,weight,track,ui))[0]
def write(c,text,x,y,size=124,col=INK,weight=460,track=-.018,ui=False,a=1,align=.5,base=False,**kw):
    """Present centered visible ink, or align an actual baseline in the UI."""
    v=run(text,size,weight,track,ui)
    l,t,r,b=v.ink
    if a>.001:
        with posed(c,x-l-(r-l)*align,y-(v.baseline if base else 0)):
            draw(c,v.path,col,a,**kw)
    return v

def label(c,text,x,y,size,col=UI,weight=450,align=0,a=1,base=False,track=0,**kw):
    return write(c,text,x,y,size,col,weight,track,True,a,align=align,base=base,**kw)

@lru_cache(maxsize=480)
def section(ink,word,occ=0):
    return ink.select(word,occ)

def blur_line(c,x,y,text,size,weight=460,track=-.018,ui=False,col=INK,vx=0,vy=0,shutter=.32):
    v=run(text,size,weight,track,ui)
    move(c,v,x,y,col,vx=vx,vy=vy,shutter=shutter)
def expose(img,dx,dy):
    """Integrate a continuous straight track with subpixel edge weights.

    The convolution kernel is a line segment in output pixel coordinates.
    Keeping all channels premultiplied avoids halos around a traveling mask.
    """
    distance=hypot(dx,dy)
    if distance<1.12:return img
    n=max(12,ceil(distance*6))
    t=(np.arange(n,dtype='f')+.5)/n-.5
    rx=ceil(abs(dx)*.5)
    ry=ceil(abs(dy)*.5)
    x=t*dx+rx;y=t*dy+ry
    i,j=x.astype('i'),y.astype('i')
    ix,iy=np.minimum(rx*2,i+1),np.minimum(ry*2,j+1)
    ax=x-i;ay=y-j
    kernel=np.zeros((ry*2+1,rx*2+1),'f')
    for xx,wx in [(i,1-ax),(ix,ax)]:
        for yy,wy in [(j,1-ay),(iy,ay)]:
            np.add.at(kernel,(yy,xx),wx*wy)
    kernel/=kernel.sum()
    return cv2.filter2D(img,-1,kernel,borderType=cv2.BORDER_CONSTANT)

def move(c,ink,x,y,col=INK,*,vx=0,vy=0,a=1,shutter=.34,soft=0,mode=OVER):
    """Finite exposure of moving ink alone. Scale is constant during exposure."""
    if a<.004:return
    dx=vx*shutter;dy=vy*shutter
    scale=min(1.7,max(.25,abs(c.getTotalMatrix().getScaleX())))
    if hypot(dx,dy)*scale<1.12:
        with posed(c,x,y):draw(c,ink.path,col,a,mode=mode,soft=soft)
        return
    l,t,r,b=ink.ink
    margin=4+3.1*soft
    left=floor((x+l-abs(dx)/2-margin)*scale)/scale
    top=floor((y+t-abs(dy)/2-margin)*scale)/scale
    w=ceil((x+r-left+abs(dx)/2+margin)*scale)
    h=ceil((y+b-top+abs(dy)/2+margin)*scale)
    s,d=layer(w,h)
    d.scale(scale,scale)
    d.translate(x-left,y-top)
    draw(d,ink.path,col,soft=soft)
    img=pixels(s.makeImageSnapshot())
    image(c,dataimg(expose(img,dx*scale,dy*scale),True),rect(left,top,w/scale,h/scale),a,mode)
def velocity(fn,f):return fn(f+.5)-fn(f-.5)

def through(c,lo,hi,da,db,vertical=True):
    # A finite shutter on the masking boundary. The media behind it keeps
    # its own exposure. Both gradients are evaluated in real film units.
    if hi-lo<.08:
        c.drawColor(0,sk.BlendMode.kClear)
        return
    a=min(max(.33,abs(da)*.14),(hi-lo)*.31)
    b=min(max(.33,abs(db)*.14),(hi-lo)*.31)
    w=hi+b-lo+a
    coords=(0,lo-a,0,hi+b) if vertical else (lo-a,0,hi+b,0)
    sh=linear(*coords,[tint(WHITE,0),WHITE,WHITE,tint(WHITE,0)],[0,2*a/w,1-2*b/w,1])
    box(c,FULLRECT,WHITE,shader=sh,mode=IN)

if __name__=='__main__':
    s,c=layer(1280,720,CANVAS)
    for n,(w,t,ui) in enumerate([(430,-.018,False),(475,-.018,False),(445,-.022,True),(490,-.016,True)]):
        ink=write(c,'Descript edits your video',640,98+n*173,95,PLUM,w,t,ui)
        print(inkdim(ink))
    jpg(PROOF/'faces.jpg',s.makeImageSnapshot())
