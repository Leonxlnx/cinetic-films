"""Shared drawing tools. Units are local CSS px unless otherwise specified."""
from pathlib import Path
import math,sys,os,re
from functools import lru_cache,cache
from contextlib import contextmanager
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import skia as sk
import uharfbuzz as hb
import numpy as np
from math import cos,sin,pi,exp,sqrt,radians
R=sk.Rect.MakeXYWH
WHITE='F7F8F8'
INK='E7E8EC'
GREY='9C9FA8'
SUB='81848E'
BG='101012'
BORDER='2B2C32'
VIOLET='6978E7'
GOLD='F3BF27'
CORAL='FF6246'
@cache
def rgb(color):
    if isinstance(color,int): return color
    return int(color,16)
def sat(x):return min(1,max(0,x))
def col(value,opacity=1):return (rgb(value)&0xffffff)|(round(255*sat(opacity))<<24)
def lerp(a,b,p):return a+(b-a)*p
def inter(a,b,p):
    return tuple(lerp(x,y,p) for x,y in zip(a,b))
def blend(a,b,p):
    a=rgb(a);b=rgb(b);p=sat(p)
    return sum(round(lerp((a>>i)&255,(b>>i)&255,p))<<i for i in [16,8,0])
def p0(t,a,b):return sat((t-a)/(b-a))
def sm(t,a=0,b=1):
    p=p0(t,a,b);return p*p*(3-2*p)
def smooth(t,a,b,k=2.3):
    p=p0(t,a,b);q=p**k
    return q/(q+(1-p)**k)
def out(t,a,b,k=3):
    return 1-(1-p0(t,a,b))**k
def expo(a,b,p):return a*(b/a)**p
def pulse(t,a,attack,decay):
    return out(t,a,a+attack,2)*(1-sm(t,a+attack,a+attack+decay))
def arc(p,a,b,h):
    return lerp(a[0],b[0],p)+4*p*(1-p)*h[0],lerp(a[1],b[1],p)+4*p*(1-p)*h[1]
def grad(x,y,u,v,colors,pos=None):
    return sk.GradientShader.MakeLinear([(x,y),(u,v)],[col(*q) if type(q)==tuple else col(q) for q in colors],pos)
def radial(x,y,r,colors,pos=None):
    return sk.GradientShader.MakeRadial((x,y),r,[col(*q) if type(q)==tuple else col(q) for q in colors],pos)
def paint(value,opacity=1,width=0,blur=0,dash=None):
    p=sk.Paint(AntiAlias=True)
    if isinstance(value,sk.Shader): p.setShader(value);p.setAlphaf(sat(opacity))
    else:p.setColor(col(value,opacity))
    if width:
        p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(width);p.setStrokeJoin(sk.Paint.kRound_Join)
        if not dash:p.setStrokeCap(sk.Paint.kRound_Cap)
    if blur>0:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
    if dash:p.setPathEffect(sk.DashPathEffect.Make(dash[:2],dash[2] if len(dash)>2 else 0))
    return p
def box(c,x,y,w,h,fill,r=0,a=1,s=0,b=0,d=None):
    if a<=0 or h<=0 or w<=0:return
    q=paint(fill,a,s,b,d)
    if r:c.drawRoundRect(R(x,y,w,h),r,r,q)
    else:c.drawRect(R(x,y,w,h),q)
def clip(c,x,y,w,h,r=0):
    if r:c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),r,r),True)
    else:c.clipRect(R(x,y,w,h),True)
def circ(c,x,y,r,fill,a=1,s=0,b=0,d=None):
    if r>0 and a>0:c.drawCircle(x,y,r,paint(fill,a,s,b,d))
def line(c,x,y,u,v,color=GREY,s=1,a=1,b=0,d=None):
    if a>0:c.drawLine(x,y,u,v,paint(color,a,s,b,d))
def poly(points,closed=False):
    p=sk.Path()
    for i,pt in enumerate(points):
        if len(pt)==6:p.cubicTo(*pt)
        elif len(pt)==4:p.quadTo(*pt)
        elif i:p.lineTo(*pt)
        else:p.moveTo(*pt)
    if closed:p.close()
    return p
def path(c,pts,color,s=0,a=1,b=0,d=None):
    if a<=0:return
    q=pts if isinstance(pts,sk.Path) else poly(pts,s==0)
    c.drawPath(q,paint(color,a,s,b,d))
def ring(c,x,y,r,start,span,color,s=1,a=1):
    if a>0 and span>0:c.drawArc(R(x-r,y-r,2*r,2*r),start,span,False,paint(color,a,s))
def glow(c,x,y,r,color,a=1):
    if a>0:c.drawCircle(x,y,r,paint(radial(x,y,r,[color,(color,.48),(color,0)],[0,.4,1]),a))
@contextmanager
def save(c,x=0,y=0,z=1,angle=0):
    c.save()
    if x or y:c.translate(x,y)
    if angle:c.rotate(angle)
    if z!=1:c.scale(z,z)
    try:yield
    finally:c.restore()
@contextmanager
def layer(c,a=1,bounds=None,blur=0):
    if a>=.9999 and blur<=0:c.save()
    else:
        p=sk.Paint(Alphaf=sat(a))
        if blur>0:p.setImageFilter(sk.ImageFilters.Blur(blur,blur))
        c.saveLayer(bounds,p)
    try:yield
    finally:c.restore()
def lens(c,x,y,z,tx=960,ty=540,yaw=0,pitch=0,roll=0,zplane=0,perspective=3150):
    """Tilt a world plane about a tracked point. Depth and translation share a vanishing point."""
    u,v,w=map(radians,(yaw,pitch,roll))
    A=cos(w)*cos(u);B=cos(w)*sin(u)*sin(v)-sin(w)*cos(v)
    D=sin(w)*cos(u);E=sin(w)*sin(u)*sin(v)+cos(w)*cos(v)
    C=cos(w)*sin(u)*cos(v)+sin(w)*sin(v);F=sin(w)*sin(u)*cos(v)-cos(w)*sin(v)
    c.translate(tx,ty)
    c.concat(sk.Matrix.MakeAll(z*A,z*B,z*C*zplane,z*D,z*E,z*F*zplane,z*sin(u)/perspective,-z*cos(u)*sin(v)/perspective,1-z*cos(u)*cos(v)*zplane/perspective))
    c.translate(-x,-y)
def screen(c,x,y):
    p=c.getTotalMatrix().mapXY(x,y);return p.x(),p.y()

class Pen:
    def __init__(self):self.p=sk.Path()
    def moveTo(self,q):self.p.moveTo(*q)
    def lineTo(self,q):self.p.lineTo(*q)
    def qCurveTo(self,q,r):self.p.quadTo(*q,*r)
    def curveTo(self,q,r,s):self.p.cubicTo(*q,*r,*s)
    def closePath(self):self.p.close()
@cache
def face(mono):
    return hb.Face((P/'private'/('mono.ttf' if mono else 'inter.ttf')).read_bytes())
@cache
def font(weight,mono=False):
    f=hb.Font(face(mono))
    f.set_variations(dict(wght=float(weight)) if mono else dict(wght=float(weight),opsz=14.))
    return f
@cache
def glyph(weight,mono,gid):
    pen=Pen();font(weight,mono).draw_glyph_with_pen(gid,pen)
    return pen.p
@lru_cache(maxsize=1536)
def shape(text,weight=460,mono=False,tracking=0):
    if not text:return sk.Path(),0.
    f=font(weight,mono);u=face(mono).upem
    buf=hb.Buffer();buf.add_str(text);buf.guess_segment_properties()
    hb.shape(f,buf,{'kern':True,'calt':True,'liga':True,'tnum':False})
    p=sk.Path();x=0
    for i,pos in zip(buf.glyph_infos,buf.glyph_positions):
        if i.codepoint==0:raise ValueError(f'Unsupported glyph in {text!r}')
        p.addPath(glyph(weight,mono,i.codepoint),x+pos.x_offset,pos.y_offset)
        x+=pos.x_advance+(tracking*u if i!=buf.glyph_infos[-1] else 0)
    p.transform(sk.Matrix.Scale(1/u,-1/u))
    return p,x/u
def tw(text,size,weight=460,m=False,k=0):return shape(text,weight,m,k)[1]*size
def txt(c,text,x,y,size,fill=INK,w=460,a=1,align=0,k=0,m=False,outline=0):
    if not text or a<=0:return 0
    p,adv=shape(text,w,m,k)
    with save(c,x-adv*size*align,y+size*.355,size):
        c.drawPath(p,paint(fill,a,outline/size))
    return adv*size
@cache
def svg(name):
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream((P/'private'/name).read_bytes()))
    return dom
def brand(c,x,y,width=352):
    with save(c,x-width*.5,y-width*.125,width/400):
        svg('wordmark-light.svg').render(c)
def cursor(c,x,y,size=23,press=0,angle=0,a=1):
    with save(c,x,y,size/23*(1-.12*press),angle):
        arrow=poly([(0,0),(.03,17.4),(4.5,13.3),(8.05,21.03),(11.9,19.22),(8.4,11.8),(14.6,11.75)],True)
        with save(c,.25,1.3):path(c,arrow,'000000',2,a*.8,1.2)
        path(c,arrow,'101015',2.45,a);path(c,arrow,'FAFAFE',0,a)
def finish(c,border=.22,highlight=.035):
    box(c,0,0,1920,1080,radial(954,470,1190,[('06060B',0),('06060B',.17),('030308',1)],[0,.62,1]),a=border)
    if highlight:box(c,0,0,1920,1080,radial(560,-210,1500,[('CCD5FF',1),('CCD5FF',0)]),a=highlight)
def still(fn,name,width=1920):
    h=width*9//16;s=sk.Surface(width,h)
    c=s.getCanvas();c.scale(width/1920,width/1920);c.clear(col(BG));fn(c)
    s.makeImageSnapshot().save(str(P/'proof'/(name+'.png')),sk.kPNG)

