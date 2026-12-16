"""Vector vocabulary for Rive. Logical 1920 × 1080. All positions are real frames."""
from desk import *
import re
from math import sin,cos,tau,pi,sqrt,exp,atan2
from functools import lru_cache as memo
from collections import OrderedDict,Counter
from contextlib import contextmanager
import numpy as np
import skia as sk
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path

W,H=1920,1080
CX,CY=W/2,H/2
PAPER='#F1F1F1'
WHITE='#FFFFFF'
INK='#050506'
DARK='#0B0B0C'
RED='#FF483C'
RUBY='#F30058'
HONEY='#FFA41C'
AZURE='#3084FF'
TURQ='#19F2FF'
UI='#191919'
COAL='#272727'
TEXT='#ECECEC'
LINE='#393939'
ACTIVE='#2675B1'
FOCUS='#32A4FF'
GRAY='#9F9F9F'
def sat(v):return 0. if v<0 else 1. if v>1 else float(v)
def unit(f,a,b):return sat((f-a)/(b-a)) if a!=b else float(f>=a)
def mix(a,b,u):return a+(b-a)*u
def soft(t):return t*t*(3-2*t)
def q(t):return t*t*t*(10+t*(-15+6*t))
def s(f,a,b):return soft(unit(f,a,b))
def smooth(f,a,b):return q(unit(f,a,b))
def rush(f,a,b,k=3):return unit(f,a,b)**k
def out(f,a,b,k=3):return 1-(1-unit(f,a,b))**k
def rushout(t):return 1-(1-t)**3
def bump(f,a,b):return sin(pi*unit(f,a,b))**2
def hold(f,a,b,c,d):return s(f,a,b)*(1-s(f,c,d))
def tri(f,a,b,c):return s(f,a,b)*(1-s(f,b,c))
def trail(f,a,b,frequency=1.17,damping=6.9):
    u=unit(f,a,b)
    if u<=0 or u>=1:return u
    w=frequency*tau
    return 1-exp(-damping*u)*(cos(w*u)+(damping/w)*sin(w*u))*(1-u*u)
def knots(f,*rows):
    """Piecewise monotone. An optional third entry is the arrival function."""
    (a,p)=rows[0][:2]
    if f<=a:return p
    for row in rows[1:]:
        b,end=row[:2]
        if f<=b:
            ease=row[2] if len(row)>2 else soft
            return mix(p,end,ease(unit(f,a,b)))
        a,p=b,end
    return p
def norm(f,a,b):
    v=unit(f,a,b)
    return 1-2**(-8*v)*(1-v)
def arc(p0,p1,p2,t):return tuple((1-t)**2*a+2*(1-t)*t*b+t*t*c for a,b,c in zip(p0,p1,p2))
def curve(x,y,w,h,b=0):return sk.Rect.MakeXYWH(x-b,y-b,w+2*b,h+2*b)
def rect(x,y,w,h,r=0):
    p=sk.Path()
    if r:p.addRoundRect(curve(x,y,w,h),r,r)
    else:p.addRect(curve(x,y,w,h))
    return p
def oval(x,y,w,h):
    p=sk.Path();p.addOval(curve(x,y,w,h));return p
def poly(points,closed=True):
    points=list(points)
    p=sk.Path()
    if len(points):
        p.moveTo(*points[0])
        for x,y in points[1:]:p.lineTo(x,y)
        if closed:p.close()
    return p
def mapxy(path,x=0,y=0,sx=1,sy=None,kx=0,ky=0):
    dest=sk.Path()
    m=sk.Matrix()
    m.setAll(sx,kx,x,ky,sx if sy is None else sy,y,0,0,1)
    path.transform(m,dest)
    return dest
def bounds(path):
    r=path.computeTightBounds()
    return (r.left(),r.top(),r.right(),r.bottom())
def middle(path):
    l,t,r,b=bounds(path)
    return (l+r)*.5,(t+b)*.5
def size(path):
    l,t,r,b=bounds(path)
    return r-l,b-t
def centered(path,x,y,factor=1):
    mx,my=middle(path)
    return mapxy(path,x-mx*factor,y-my*factor,factor)
def union(*paths):
    dest=sk.Path()
    for p in paths:dest.addPath(p)
    return dest
def diff(a,b):
    return sk.Op(a,b,sk.PathOp.kDifference_PathOp)
def intersect(a,b):
    return sk.Op(a,b,sk.PathOp.kIntersect_PathOp)
@memo(512)
def rgb(value):
    if isinstance(value,str):
        n=int(value[-6:],16)
        return (n>>16,(n>>8)&255,n&255)
    return value
def color(a,b,u):
    u=sat(u)
    return tuple(round(mix(x,y,u)) for x,y in zip(rgb(a),rgb(b)))
def ink(v,a=1):return sk.ColorSetARGB(round(sat(a)*255),*rgb(v))
class Linear:
    """Unpremultiplied display colors with independent coverage."""
    __slots__=('a','b','palette','stops')
    def __init__(self,a,b,palette,stops):
        self.a=a;self.b=b
        self.palette=tuple(palette)
        self.stops=tuple(stops) if stops is not None else None
    def shader(self):
        return sk.GradientShader.MakeLinear([self.a,self.b],[ink(c) for c in self.palette],self.stops)
def linear(p1,p2,palette,stops=None):
    return Linear(p1,p2,palette,stops)
def radial(x,y,r,palette,stops=None):
    return sk.GradientShader.MakeRadial((x,y),r,[ink(c) for c in palette],stops)
def pigment(v,alpha=1,width=0,blur=0,cap=True):
    if isinstance(v,Linear):v=v.shader()
    if isinstance(v,sk.Shader):p=sk.Paint(AntiAlias=True,Shader=v);p.setAlphaf(sat(alpha))
    else:p=sk.Paint(AntiAlias=True,Color=ink(v,alpha))
    if width>0:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeJoin(sk.Paint.kRound_Join if cap else sk.Paint.kMiter_Join)
        if cap:p.setStrokeCap(sk.Paint.kRound_Cap)
    if blur>.01:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    return p
PAINTER=None
@memo(128)
def spectrum(palette,stops):
    """4096 entries keep the ramp quantization below one display code."""
    table=np.empty((1,4096,4),'u1')
    colors=np.asarray([rgb(c) for c in palette],'f')
    pos=np.array(stops) if stops else np.linspace(0,1,len(colors))
    for channel in range(3):
        table[0,:,channel]=np.round(np.interp(np.linspace(0,1,4096),pos,colors[:,channel]))
    table[0,:,3]=255
    return table
class PaintContext:
    """Raster coverage in Skia. Sample large, axis-aligned ramps only once per pixel."""
    def __init__(self,canvas,pixels):
        self.canvas=canvas;self.pixels=pixels;self.cv=cv()
        self.h,self.w=pixels.shape[:2]
        self.bytes=np.zeros((self.h,self.w),'u1')
        info=sk.ImageInfo.Make(self.w,self.h,sk.ColorType.kAlpha_8_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.owner=sk.Surface.MakeRasterDirect(info,self.bytes,self.w)
        self.c=self.owner.getCanvas()
        self.white=sk.Paint(Color=sk.ColorWHITE,AntiAlias=True)
        self.ramps=OrderedDict()
        self.keys=Counter()
    def shade(self,ramp,u,v,origin,x0,y0,width,height):
        cv2=self.cv
        colors=spectrum(ramp.palette,ramp.stops)
        if abs(u)<1e-8:
            ids=np.rint(np.arange(height)*v+origin).astype('i4').clip(0,4095)
            return cv2.repeat(colors[0,ids,:].reshape(height,1,4),1,width)
        if abs(v)<1e-8:
            ids=np.rint(np.arange(width)*u+origin).astype('i4').clip(0,4095)
            return cv2.repeat(colors[0,ids,:].reshape(1,width,4),height,1)
        anchor=round(origin-x0*u-y0*v,7)
        key=(round(u,7),round(v,7),anchor,ramp.palette,ramp.stops)
        reusable=False
        if width*height>self.w*self.h*.17:
            if key in self.ramps:
                self.ramps.move_to_end(key)
                return self.ramps[key][y0:y0+height,x0:x0+width]
            self.keys[key]+=1
            reusable=self.keys[key]>=3
            if len(self.keys)>2048:self.keys.clear()
        uv=np.array([(u,v,anchor if reusable else origin),(0.,0.,0.)],'f8')
        size=(self.w,self.h) if reusable else (width,height)
        result=cv2.warpAffine(colors,uv,size,flags=cv2.INTER_NEAREST|cv2.WARP_INVERSE_MAP,
            borderMode=cv2.BORDER_REPLICATE)
        if reusable:
            self.ramps[key]=result
            while len(self.ramps)>7:self.ramps.popitem(last=False)
            return result[y0:y0+height,x0:x0+width]
        return result
    def draw(self,path,ramp,a):
        if not self.canvas.isClipRect():return False
        matrix=self.canvas.getTotalMatrix()
        sx,kx,tx,ky,sy,ty,*_=matrix.get9()
        if kx or ky or abs(sx)<.001 or abs(sy)<.001:return False
        dest=sk.Path()
        path.transform(matrix,dest)
        l,t,r,b=bounds(dest)
        ll,tt,rr,bb=self.canvas.getDeviceClipBounds()
        x0=max(ll,math.floor(l)-1);y0=max(tt,math.floor(t)-1)
        x1=min(rr,math.ceil(r)+1);y1=min(bb,math.ceil(b)+1)
        if x1<=x0 or y1<=y0:return True
        width=x1-x0;height=y1-y0
        if width*height<12000:return False
        coverage=self.bytes[y0:y1,x0:x1]
        coverage.fill(0)
        self.c.drawPath(dest,self.white)
        px,py=ramp.a
        dx=ramp.b[0]-px;dy=ramp.b[1]-py
        k=4095/max(dx*dx+dy*dy,.0001)
        u=dx*k/sx;v=dy*k/sy
        origin=(x0+.5-tx-sx*px)*u+(y0+.5-ty-sy*py)*v
        cv2=self.cv
        inked=self.shade(ramp,u,v,origin,x0,y0,width,height)
        wet=np.multiply(coverage,np.float32(sat(a)/255),dtype='f')
        img=self.pixels[y0:y1,x0:x1]
        cv2.blendLinear(inked,img,wet,1-wet,dst=img)
        return True
def fill(c,path,v,a=1,stroke=0,blur=0,cap=True):
    if a<=.001:return
    if isinstance(v,Linear) and not stroke and not blur and PAINTER is not None and PAINTER.canvas is c:
        if PAINTER.draw(path,v,a):return
    c.drawPath(path,pigment(v,a,stroke,blur,cap))
def box(c,x,y,w,h,v,a=1,r=0,stroke=0,blur=0):
    if a<.002 or w<=0 or h<=0:return
    p=pigment(v,a,stroke,blur)
    if r:c.drawRoundRect(curve(x,y,w,h),r,r,p)
    else:c.drawRect(curve(x,y,w,h),p)
def dot(c,x,y,r,v,a=1,stroke=0,blur=0):
    if a>=.002 and r>0:c.drawCircle(x,y,r,pigment(v,a,stroke,blur))
def line(c,x0,y0,x1,y1,v,width=2,a=1,cap=True):
    if a>=.002 and width>0:c.drawLine(x0,y0,x1,y1,pigment(v,a,width,0,cap))
def field(c,v,a=1):
    if a>=.002:c.drawPaint(pigment(v,a))
def wipe(c,path,v,a=1):
    fill(c,path,v,a)
@contextmanager
def tx(c,x=0,y=0,sc=1,sy=None,angle=0):
    c.save();c.translate(x,y)
    if angle:c.rotate(angle)
    c.scale(sc,sc if sy is None else sy)
    try:yield
    finally:c.restore()
@contextmanager
def masked(c,path,invert=False):
    c.save();c.clipPath(path,sk.ClipOp.kDifference if invert else sk.ClipOp.kIntersect,True)
    try:yield
    finally:c.restore()
@contextmanager
def win(c,x,y,w,h):
    c.save();c.clipRect(curve(x,y,w,h),True)
    try:yield
    finally:c.restore()
def sheet(height=1080):
    global PAINTER
    width=round(16*height/9)
    frame=np.empty((height,width,4),np.uint8)
    info=sk.ImageInfo.Make(width,height,sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,frame,frame.strides[0])
    c=surface.getCanvas();c.scale(width/W,height/H)
    PAINTER=PaintContext(c,frame)
    return surface,c,frame
def print_still(draw,name,height=720):
    from PIL import Image
    owner,c,array=sheet(height);draw(c)
    file=P/name
    Image.fromarray(array).convert('RGB').save(file,subsampling=0,quality=95,compress_level=2)
    print(file.name,array.shape)

class Pen(BasePen):
    def __init__(self,source=None):
        super().__init__(source)
        self.p=sk.Path()
    def _moveTo(self,pt):self.p.moveTo(*pt)
    def _lineTo(self,pt):self.p.lineTo(*pt)
    def _qCurveToOne(self,p1,p2):self.p.quadTo(*p1,*p2)
    def _curveToOne(self,p1,p2,p3):self.p.cubicTo(*p1,*p2,*p3)
    def _closePath(self):self.p.close()
@memo(64)
def svg(s):
    pen=Pen();parse_path(s,pen)
    return pen.p
def signature(c,w,x=CX,y=CY,a=1):
    """Editorial title only. Geometric center of the actual glyph outlines."""
    path=Type('Rive',172,weight=490,tracking=-.021).p
    fill(c,centered(path,x,y,w/size(path)[0]),WHITE,a)
@memo(1)
def font_source():return TTFont(A/'Inter.ttf'),hb.Face((A/'Inter.ttf').read_bytes())
@memo(24)
def face(weight,opsz):
    tt,hface=font_source()
    f=hb.Font(hface)
    loc={'wght':float(weight),'opsz':float(opsz)}
    f.set_variations(loc)
    f.scale=(hface.upem*32,hface.upem*32)
    return tt.getGlyphSet(location=loc),f,hface.upem
@memo(1024)
def glyph(gid,weight,opsz):
    glyphset,f,upem=face(weight,opsz)
    pen=Pen(glyphset)
    glyphset[font_source()[0].getGlyphName(gid)].draw(pen)
    return mapxy(pen.p,sx=1/upem,sy=-1/upem)
@memo(896)
def layout(word,weight=480,tracking=-.017,opsz=32):
    gs,font,upem=face(weight,opsz)
    buf=hb.Buffer();buf.add_str(word);buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True,'liga':True,'calt':True,'tnum':opsz<=18})
    scale=1/(32*upem)
    x=0.;result=[]
    path=sk.Path()
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        ch=glyph(info.codepoint,weight,opsz)
        px=x+scale*pos.x_offset
        py=-scale*pos.y_offset
        unitpath=mapxy(ch,px,py)
        path.addPath(unitpath)
        result.append((info.cluster,px,unitpath))
        x+=scale*pos.x_advance+tracking
    l,t,r,b=bounds(path)
    return path,tuple(result),(l,t,r,b)
def width(word,em=1,weight=480,tracking=-.017,opsz=32):
    _,_,(l,t,r,b)=layout(word,weight,tracking,opsz)
    return (r-l)*em
class Type:
    """HarfBuzz-shaped line. Fragment draws share the original kerning and baselines."""
    def __init__(self,word,em=132,x=CX,y=CY,weight=480,tracking=-.017,opsz=32,align='c',baseline=None,maximum=None):
        path,self.glyphs,(l,t,r,b)=layout(word,weight,tracking,opsz)
        if maximum and (r-l)*em>maximum:em=maximum/(r-l)
        self.word=word
        self.em=em
        self.x0=x-em*({'l':l,'c':(l+r)/2,'r':r}[align])
        self.base=y-em*(t+b)/2 if baseline==None else baseline
        self.left=self.x0+l*em;self.right=self.x0+r*em
        self.top=self.base+t*em;self.bottom=self.base+b*em
        self.cx=(self.left+self.right)*.5;self.cy=(self.top+self.bottom)*.5
        self.w=self.right-self.left;self.h=self.bottom-self.top
        self.p=mapxy(path,self.x0,self.base,em)
    def pieces(self):
        for i,x,p in self.glyphs:
            if not p.isEmpty():yield i,mapxy(p,self.x0,self.base,self.em)
    def part(self,key):
        if isinstance(key,str):
            first=self.word.index(key);end=first+len(key)
        else:first,end=key
        p=sk.Path()
        for i,x,ch in self.glyphs:
            if first<=i<end:p.addPath(ch)
        return mapxy(p,self.x0,self.base,self.em)
    def draw(self,c,v,a=1,dx=0,dy=0,part=None,stroke=0,blur=0):
        p=self.p if part is None else self.part(part)
        if dx or dy:p=mapxy(p,dx,dy)
        fill(c,p,v,a,stroke,blur)
        return p
def label(c,word,em,x,y,v=TEXT,align='c',a=1,wt=500,tracking=-.01):
    if a<.002:return
    run=Type(word,em,x,y,wt,tracking,14,align)
    return run.draw(c,v,a)
def cut(c,path,f,a,b,v,alpha=1,reverse=False):
    """Roll a local curved mask across one word independent of the camera."""
    t=s(f,a,b)
    if t<.001:return
    if t>.998:fill(c,path,v,alpha);return
    l,top,r,bottom=bounds(path);h=bottom-top
    d=1 if not reverse else -1
    x=mix(l-h*.42,r+h*.42,t) if not reverse else mix(r+h*.42,l-h*.42,t)
    edge=sk.Path()
    edge.moveTo(x-d*h*.32,top-4)
    edge.cubicTo(x+d*h*.38,top+h*.2,x+d*h*.11,bottom-h*.36,x-d*h*.21,bottom+4)
    edge.lineTo(x-d*(r-l+h*2),bottom+4);edge.lineTo(x-d*(r-l+h*2),top-4);edge.close()
    with masked(c,edge):fill(c,path,v,alpha)
if __name__=='__main__':
    def proof(c):
        field(c,INK)
        signature(c,138,CX,260)
        t=Type('What if play listened back?',140,maximum=1600)
        t.draw(c,PAPER)
        t.draw(c,linear((t.cx-300,510),(t.cx-185,570),[HONEY,RED,RUBY]),part='play')
        label(c,'State Machine 1',42,CX,780)
        print(bounds(t.p),t.em)
    print_still(proof,'letters.png',480)
