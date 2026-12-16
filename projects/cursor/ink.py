"""Measured drawing. Shapes complete phrases in font units and animates the shaped paths."""
from common import *
from dataclasses import dataclass
from math import *
from functools import lru_cache as memo
from io import BytesIO
import re
import xml.etree.ElementTree as ET
import skia as sk
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path

W,H=1920,1080
X,Y=W/2,H/2
DARK=0x26251E
PAPER=0xF7F7F4
INK=0x171710
LITE=0xEDECEC
BLACK=0x141410
WHITE=0xFFFFFF
RED=0xF54E00
BLUE=0X415EBC
HIGHLIGHT=0xB9D2EA
STEEL=0x5E6066
HAIR=0xE0E2E6
WASH=0xF4F5F6
def sat(t):return min(1.,max(0.,t))
def progress(f,a,b):return sat((f-a)/(b-a))
def lerp(a,b,t):return a+(b-a)*t
def between(x,a,b):return a<=x<b
def step(x,a,b):return float(x>=b)
def smooth(f,a,b):
    t=progress(f,a,b)
    return t*t*(3-2*t)
def snap(f,a,b):
    t=progress(f,a,b)
    return 1.-(1.-t)**4
def quint(f,a,b):
    t=progress(f,a,b)
    return t*t*t*(10.+t*(-15.+6.*t))
def push(f,a,b):return progress(f,a,b)**3
def bez(t,ctrl=(.47,.02,.15,1)):
    """CSS cubic-bezier easing, with real x coordinate."""
    if t<=0.:return 0.
    if t>=1.:return 1.
    x1,y1,x2,y2=ctrl
    s=t
    for _ in range(7):
        a,b=1-3*x2+3*x1,3*x2-6*x1
        e=((a*s+b)*s+3*x1)*s-t
        if abs(e)<2.e-8:break
        d=(3*a*s+2*b)*s+3*x1
        s=sat(s-e/max(d,.0003))
    return (3*(1-s)*(1-s)*y1 +3*(1-s)*s*y2+s*s)*s
def ease(f,a,b,ctrl=(.47,.02,.15,1)):return bez(progress(f,a,b),ctrl)
def floatin(f,a,b):return ease(f,a,b,(.19,.74,.15,1.))
def fast(f,a,b):return ease(f,a,b,(.65,.015,.25,1.))
def spring(f,a,b,amount=1.65):
    t=progress(f,a,b)-1.
    return 1.+(1.+amount)*t**3+amount*t**2
def rgb(col):return ((col>>16)&255,(col>>8)&255,col&255)
def combine(a,b,p):
    p=sat(p)
    return sum(round(lerp((a>>k)&255,(b>>k)&255,p))<<k for k in (0,8,16))
def color(value,alpha=1):return (value&0xffffff)|(round(255*sat(alpha))<<24)
def pig(c=DARK,a=1):return sk.Paint(Color=color(c,a),AntiAlias=True)
def stroke(c,width,a=1,cap=True):
    return sk.Paint(Color=color(c,a),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=width,
                 StrokeJoin=sk.Paint.kRound_Join if cap else sk.Paint.kMiter_Join,
                 StrokeCap=sk.Paint.kRound_Cap if cap else sk.Paint.kButt_Cap)
def box(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rect(c,x,y,w,h,col,a=1,r=0,pen=None):
    if a<.002 or w<=0. or h<=0.:return
    s=pen or pig(col,a)
    if r:c.drawRoundRect(box(x,y,w,h),r,r,s)
    else:c.drawRect(box(x,y,w,h),s)
def clip(c,x,y,w,h,r=0):
    t=box(x,y,max(0.,w),max(0.,h))
    if r:c.clipRRect(sk.RRect.MakeRectXY(t,r,r),doAntiAlias=True)
    else:c.clipRect(t,doAntiAlias=False)
def line(c,x,y,u,v,col,width=1,alpha=1,round=True):
    if alpha>.001:c.drawLine(x,y,u,v,stroke(col,width,alpha,round))
def dot(c,x,y,r,col,a=1,pen=None):
    if r>0 and a>.001:c.drawCircle(x,y,r,pen or pig(col,a))
def polygon(points):
    v=sk.Path()
    v.moveTo(*points[0])
    for q in points[1:]:v.lineTo(*q)
    return v.close()
def paint(c,path,x=0,y=0,col=DARK,a=1,sy=1,sx=1,angle=0,brush=None):
    if a<.001 or abs(sx*sy)<1.e-6:return
    c.save()
    c.translate(x,y)
    if angle:c.rotate(angle)
    c.scale(sx,sy)
    c.drawPath(path,brush or pig(col,a))
    c.restore()
def local(c,x,y,scale=1,ang=0):
    c.save()
    c.translate(x,y)
    if ang:c.rotate(ang)
    c.scale(scale,scale)
def paste(c,img,x,y,w=None,h=None,alpha=1,blend=sk.BlendMode.kSrcOver):
    if alpha<.002:return
    pen=sk.Paint(Alphaf=sat(alpha),AntiAlias=True,BlendMode=blend)
    c.drawImageRect(img,box(x,y,w or img.width(),h or img.height()),sk.SamplingOptions(sk.FilterMode.kLinear),pen)
@memo(128)
def image(name):return sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(name)))
class Pen(BasePen):
    def __init__(self,map=None,flip=1.):
        super().__init__(map)
        self.path=sk.Path()
        self.flip=flip
    def _moveTo(self,a):self.path.moveTo(a[0],a[1]*self.flip)
    def _lineTo(self,a):self.path.lineTo(a[0],a[1]*self.flip)
    def _curveToOne(self,a,b,d):self.path.cubicTo(a[0],a[1]*self.flip,b[0],b[1]*self.flip,d[0],d[1]*self.flip)
    def _qCurveToOne(self,a,b):self.path.quadTo(a[0],a[1]*self.flip,b[0],b[1]*self.flip)
    def _closePath(self):self.path.close()
    def _endPath(self):pass
@memo(180)
def pathdata(d):
    p=Pen()
    parse_path(d,p)
    return p.path
@memo(12)
def brand(name='LOCKUP_HORIZONTAL_2D_LIGHT'):
    root=ET.parse(f'assets/{name}.svg')
    p=sk.Path()
    for element in root.findall('.//{*}path'):
        assert 'transform' not in element.attrib
        p.addPath(pathdata(element.attrib['d']))
    return p,tuple(p.computeTightBounds())
def mark(c,x=X,y=Y,width=500,dark=False,cube=False,alpha=1):
    p,(x0,y0,x1,y1)=brand(('CUBE' if cube else 'LOCKUP_HORIZONTAL')+'_2D_'+('DARK' if dark else 'LIGHT'))
    k=width/(x1-x0)
    paint(c,p,x-(x0+x1)*k*.5,y-(y0+y1)*k*.5,LITE if dark else DARK,alpha,k,k)
class Face:
    def __init__(self,key,weight,opt):
        fontpath=f'assets/{key}.ttf'
        raw=Path(fontpath).read_bytes()
        tt=TTFont(BytesIO(raw))
        self.tt=tt
        self.names=tt.getGlyphOrder()
        self.hb=hb.Font(hb.Face(raw))
        self.units=tt['head'].unitsPerEm
        self.hb.scale=(self.units,self.units)
        hb.ot_font_set_funcs(self.hb)
        variations={}
        for axis in tt['fvar'].axes if 'fvar' in tt else []:
            target={'wght':weight,'opsz':opt}.get(axis.axisTag,axis.defaultValue)
            variations[axis.axisTag]=min(axis.maxValue,max(axis.minValue,target))
        if variations:self.hb.set_variations(variations)
        self.glyphs=tt.getGlyphSet(location=variations or None)
        self.cache={}
        self.cap=tt['OS/2'].sCapHeight/self.units
        self.ex=tt['OS/2'].sxHeight/self.units
    def get(self,gid):
        if gid in self.cache:return self.cache[gid]
        pen=Pen(self.glyphs,-1.)
        self.glyphs[self.names[gid]].draw(pen)
        self.cache[gid]=pen.path
        return pen.path
font=memo(40)(Face)
DISPLAY='onest'
MONO='ibm'
SMALL='inter'
TRACK=-.033
WEIGHT=460

@dataclass(frozen=True)
class Section:
    start:int
    end:int
    path:sk.Path
    x:float
    adv:float
    ink:tuple
    @property
    def cx(self):return (self.ink[0]+self.ink[2])*.5
    @property
    def cy(self):return (self.ink[1]+self.ink[3])*.5
    @property
    def w(self):return self.ink[2]-self.ink[0]
    @property
    def h(self):return self.ink[3]-self.ink[1]

class Shape:
    """All sub-sections stay registered to one baseline origin. Align by ink."""
    def __init__(self,s,key,weight,track,opt):
        self.text=s
        self.face=face=font(key,weight,opt)
        b=hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(face.hb,b,{'kern':True,'liga':True,'clig':True,'calt':False})
        unit=1./face.units
        pen=0.
        self.glyph=[]
        self.h=face.cap
        self.ex=face.ex
        self.parts={}
        glyphs=b.glyph_infos
        for i,(q,r) in enumerate(zip(glyphs,b.glyph_positions)):
            if not q.codepoint:raise ValueError((s,key,q.cluster,'missing glyph'))
            path=sk.Path()
            path.addPath(face.get(q.codepoint),sk.Matrix.MakeAll(unit,0,pen+r.x_offset*unit,0,unit,-r.y_offset*unit,0,0,1))
            end=glyphs[i+1].cluster if i+1<len(glyphs) else len(s)
            advance=r.x_advance*unit
            self.glyph.append(Section(q.cluster,end,path,pen,advance,tuple(path.computeTightBounds())))
            pen+=advance+track
        self.advance=pen-track
        self.whole=self.part()
        self.ink=self.whole.ink
        self.width=self.whole.w
        self.cx=self.whole.cx
        self.cy=self.whole.cy
        self.words=tuple(self.part(m.start(),m.end()) for m in re.finditer(r'\S+',s))
    def part(self,start=0,end=None):
        end=len(self.text) if end is None else end
        key=(start,end)
        if key in self.parts:return self.parts[key]
        paths=sk.Path()
        group=[q for q in self.glyph if start<=q.start<end]
        if not group:raise ValueError((self.text,start,end))
        for q in group:paths.addPath(q.path)
        self.parts[key]=s=Section(start,end,paths,group[0].x,group[-1].x+group[-1].adv-group[0].x,tuple(paths.computeTightBounds()))
        return s
    def locate(self,size,x=X,y=Y,align='c',baseline=False):
        if align=='c':x-=self.cx*size
        elif align=='l':x-=self.ink[0]*size
        elif align=='r':x-=self.ink[2]*size
        elif align!='origin':raise ValueError(align)
        if not baseline:y-=self.cy*size
        return x,y
    def fit(self,size,limit):return min(size,limit/self.width)
    def stamp(self,c,origin,size,col=DARK,a=1,part=None,dx=0.,dy=0.,sx=1.,sy=1.,ang=0.,anchor=None,brush=None):
        if a<.002 or abs(sx*sy)<.00001:return
        p=part or self.whole
        x,y=origin
        x+=dx
        y+=dy
        if sx==sy==1 and not ang:
            paint(c,p.path,x,y,col,a,size,size,brush=brush)
            return
        ax,ay=anchor or (p.cx,p.cy)
        c.save()
        c.translate(x+ax*size,y+ay*size)
        if ang:c.rotate(ang)
        c.scale(sx*size,sy*size)
        c.translate(-ax,-ay)
        c.drawPath(p.path,brush or pig(col,a))
        c.restore()
@memo(1200)
def shape(s,key=DISPLAY,weight=WEIGHT,track=TRACK,opt=28.):
    return Shape(s,key,weight,track,opt)
def text(c,s,size,x=X,y=Y,col=DARK,a=1,align='c',base=False,key=DISPLAY,weight=WEIGHT,track=TRACK,opt=28.,limit=None):
    if a<.001:return
    t=shape(s,key,weight,track,opt)
    if limit:size=t.fit(size,limit)
    t.stamp(c,t.locate(size,x,y,align,base),size,col,a)
def label(c,s,size,x,y,col=DARK,a=1,align='l',base=False,weight=450,track=-.018):
    text(c,s,size,x,y,col,a,align,base,SMALL,weight,track,14.)
def mono(c,s,size,x,y,col=DARK,a=1,align='l',base=False):
    text(c,s,size,x,y,col,a,align,base,MONO,400,0,14.)
class Board:
    def __init__(self,w=1920,ratio=None,bg=PAPER):
        self.w=w
        self.h=round(w*(ratio or 9/16))
        self.surface=sk.Surface(self.w,self.h)
        self.c=self.surface.getCanvas()
        self.c.scale(w/W,w/W)
        self.c.clear(color(bg))
    def save(self,name,quality=96):
        ext=Path(name).suffix.lower()
        self.surface.makeImageSnapshot().save(str(name),sk.kPNG if ext=='.png' else sk.kJPEG,quality)
if __name__=="__main__":
    b=Board(1460,ratio=.8)
    c=b.c
    mark(c,960,78,338)
    for i,k in enumerate(['geist','onest','plus','inter','dmsans','sora','manrope','space']):
        y=221+i*148
        title=shape('In Cursor, the AI code editor,',k,463,-.042)
        label(c,k,28,66,y)
        title.stamp(c,title.locate(title.fit(104,1500),1080,y),title.fit(104,1500))
        print(k,round(title.width*104.,1),title.ink)
    mono(c,'await rise(word, 0, -88)',54,962,1439,RED,align='c')
    b.save('proofs/face.jpg')
    print(brand()[1])

