"""Vector lettering and drawing primitives. The original OpenType outlines do all
the work, from a 12 pt label to an extreme closeup of a single counter."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from dataclasses import dataclass
from functools import lru_cache
import math
import xml.etree.ElementTree as ET
import skia
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path

W,H = 1920,1080
ASSETS = ROOT/"assets"

BLACK=0x151515
CARBON=0x101011
MUTED=0x787777
WHITE=0xFFFFFF
PAPER=0xF5F4F1
SNOW=0xFAFAFA
RED=0xFF6363
# The greeting has the same ink as the opening question, printed on light paper.
LETTER_RED=0xDC3F42
RUST=0xBD3635
BLUE=0x47A3FF
INK=0x1C1B1A
UI_BG=0x212123
PI=math.pi


def clamp(a,lo=0.,hi=1.):
    return min(hi,max(lo,a))


def mix(a,b,t):
    return a+(b-a)*t


def phase(t,a,b):
    if b<=a: raise ValueError((a,b))
    return clamp((t-a)/(b-a))


def smooth(t,a,b):
    p=phase(t,a,b)
    return p*p*(3-2*p)


def arc(t,a,b):
    p=phase(t,a,b)
    return p**3*(10+p*(6*p-15))


def release(t,a,b,p=3.0):
    return 1-(1-phase(t,a,b))**p


def push(t,a,b,p=3.0):
    return phase(t,a,b)**p


def spine(t,a,b,apex=.40,a1=2.8,b1=3.5):
    """Asymmetric power join with matched incoming and outgoing velocity."""
    p=phase(t,a,b)
    split=b1*apex/(a1*(1-apex)+b1*apex)
    return split*(p/apex)**a1 if p<apex else 1-(1-split)*((1-p)/(1-apex))**b1


def catch(t,a,b,amount=.13):
    p=phase(t,a,b)
    return release(p,0,1,3.8) + amount*math.sin(PI*p)**3


def rgb(r,g,b):
    return (round(clamp(r,0,255))<<16)|(round(clamp(g,0,255))<<8)|round(clamp(b,0,255))


def split(c):
    return (c>>16)&255,(c>>8)&255,c&255


def color(c,d,t):
    p=clamp(t)
    return rgb(*(mix(x,y,p) for x,y in zip(split(c),split(d))))


def argb(c,a=1.):
    return (round(clamp(a)*255)<<24)|(c&0xffffff)


@lru_cache(1024)
def _paint(c,width,b,flat):
    p=skia.Paint(Color=c,AntiAlias=True)
    if width:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(skia.Paint.kButt_Cap if flat else skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if b:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.BlurStyle.kNormal_BlurStyle,b,True))
    return p


def ink(c,a=1.,width=0.,blur=0.,flat=False):
    return _paint(argb(c,a),width,blur,flat)


def linear(p,q,stops,width=0.):
    """Each stop has offset, color and optional alpha."""
    cols=[argb(*s[1:]) for s in stops]
    values=[s[0] for s in stops]
    sh=skia.GradientShader.MakeLinear([p,q],cols,values)
    a=skia.Paint(AntiAlias=True)
    a.setShader(sh)
    if width:
        a.setStyle(skia.Paint.kStroke_Style)
        a.setStrokeWidth(width)
        a.setStrokeCap(skia.Paint.kRound_Cap)
    return a


def radial(p,r,stops):
    sh=skia.GradientShader.MakeRadial(p,r,[argb(*s[1:]) for s in stops],[s[0] for s in stops])
    return skia.Paint(Shader=sh,AntiAlias=True)


def rect(c,x0,y0,x1,y1,paint,r=0):
    if x1<=x0 or y1<=y0: return
    q=skia.Rect.MakeLTRB(x0,y0,x1,y1)
    if r:
        c.drawRoundRect(q,r,r,paint)
    else:c.drawRect(q,paint)


def clip(c,x0,y0,x1,y1,r=0):
    q=skia.Rect.MakeLTRB(x0,y0,x1,y1)
    if r:c.clipRRect(skia.RRect.MakeRectXY(q,r,r),skia.ClipOp.kIntersect,True)
    else:c.clipRect(q,skia.ClipOp.kIntersect,True)


def path(points,closed=True):
    p=skia.Path()
    p.moveTo(*points[0])
    for q in points[1:]: p.lineTo(*q)
    if closed:p.close()
    return p


def stroke(c,points,col,sw=1,a=1,flat=False):
    c.drawPath(path(points,False),ink(col,a,sw,0,flat))


def line(c,x0,y0,x1,y1,col,sw=1,a=1,flat=False):
    c.drawLine(x0,y0,x1,y1,ink(col,a,sw,0,flat))


def at(c,x,y,scale=1,rotation=0):
    c.save()
    c.translate(x,y)
    if rotation:c.rotate(rotation)
    if scale!=1:c.scale(scale,scale)


def bounds(p):
    r=p.computeTightBounds()
    return (r.left(),r.top(),r.right(),r.bottom())


class Pen(BasePen):
    def __init__(self,flip=True):
        super().__init__(None)
        self.p=skia.Path()
        self.sy=-1 if flip else 1

    def _xy(self,q):
        return q[0],self.sy*q[1]

    def _moveTo(self,q):
        self.p.moveTo(*self._xy(q))

    def _lineTo(self,q):
        self.p.lineTo(*self._xy(q))

    def _qCurveToOne(self,a,b):
        self.p.quadTo(*self._xy(a),*self._xy(b))

    def _curveToOne(self,a,b,d):
        self.p.cubicTo(*self._xy(a),*self._xy(b),*self._xy(d))

    def _closePath(self):
        self.p.close()


@lru_cache(350)
def svg(d):
    p=Pen(False)
    parse_path(d,p)
    return p.p


@lru_cache(None)
def original(name):
    """Parse the original paths without a polygon resample or font substitution."""
    root=ET.parse(ASSETS/name).getroot()
    red,white=skia.Path(),skia.Path()
    red.setFillType(skia.PathFillType.kEvenOdd)
    for e in root.iter():
        kind=e.tag.rsplit("}",1)[-1]
        if kind=="polygon":
            seq=list(map(float,e.get("points").replace(","," ").split()))
            pts=list(zip(seq[::2],seq[1::2]))
            geom=path(pts)
        elif kind=="path":
            geom=svg(e.get("d"))
        else:continue
        dst=white if e.get("class")=="cls-2" else red
        dst.addPath(geom)
    return red,white


def signature(c,cx=960,cy=540,width=568,opacity=1):
    if opacity<=0:return
    red,white=original("raycast-wordmark-dark.svg")
    l,t,_,b=bounds(red)
    _,_,r,_=bounds(white)
    at(c,cx,cy,width/(r-l))
    c.translate(-(r+l)*.5,-(b+t)*.5)
    c.drawPath(red,ink(RED,opacity))
    c.drawPath(white,ink(WHITE,opacity))
    c.restore()


def symbol(c,x,y,size,opacity=1,header=False):
    if opacity<=0:return
    a,_=original("raycast-logo-dark.svg")
    at(c,x-size*.5,y-size*.5,size/228)
    clip(c,0,0,228,228)
    # The search control uses the gray, lower-contrast native glyph from the press UI.
    c.drawPath(a,ink(WHITE if header else RED,opacity))
    c.restore()


FACE=hb.Face((ASSETS/"Inter.ttf").read_bytes())
U=FACE.upem


@dataclass(frozen=True)
class Style:
    weight:float
    optical:float
    track:float

    def toward(self,destination,t):
        """Interpolate the real axes and letterspace on the way to UI size.

        Eight positions could add more than nine pixels to the words in one
        step. A 256th of this join keeps even the longest change subpixel.
        HarfBuzz re-runs kerning and shaping at each setting.
        """
        p=round(float(clamp(t))*256)/256
        if p<=0:return self
        if p>=1:return destination
        return Style(mix(self.weight,destination.weight,p),
                     mix(self.optical,destination.optical,p),
                     mix(self.track,destination.track,p))


TITLE=Style(460,32,-.019)
REGULAR=Style(435,32,-.018)
FIRM=Style(525,32,-.021)
DETAIL=Style(465,18,-.011)
UI=Style(476,14,-.013)
UI_TEXT=Style(433,14,-.009)
UI_CAPTION=Style(515,14,-.013)
UI_MEDIUM=Style(548,14,-.015)
QUERY=Style(444,19,-.009)


@lru_cache(48)
def font(weight,optical):
    f=hb.Font(FACE)
    f.scale=(U,U)
    f.set_variations({"wght":weight,"opsz":optical})
    return f


@lru_cache(4096)
def outline(weight,optical,code):
    pen=Pen()
    font(weight,optical).draw_glyph_with_pen(code,pen)
    return pen.p


@dataclass(frozen=True)
class Shape:
    text:str
    style:Style
    entries:tuple
    advance:float

    @lru_cache(4096)
    def group(self,lo,hi):
        p=skia.Path()
        for cluster,gid,x,y,_ in self.entries:
            if lo<=cluster<hi:
                p.addPath(outline(self.style.weight,self.style.optical,gid),x,y)
        return p,bounds(p)

    def edge(self,k):
        for cluster,_,x,_,_ in self.entries:
            if cluster>=k:return x
        return self.advance


@lru_cache(1152)
def shape(text,style=TITLE):
    if not text:return Shape(text,style,(),0.)
    f=font(style.weight,style.optical)
    b=hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(f,b,{"kern":True,"liga":True,"calt":True})
    x=0
    data=[]
    for info,p in zip(b.glyph_infos,b.glyph_positions):
        if not info.codepoint: raise ValueError("Missing glyph in "+text)
        data.append((info.cluster,info.codepoint,x+p.x_offset,-p.y_offset,p.x_advance))
        x+=p.x_advance+style.track*U
    return Shape(text,style,tuple(data),max(0.,x-style.track*U))


def width(s,sz,style=TITLE):
    return shape(s,style).advance/U*sz


@dataclass(frozen=True)
class Type:
    run:Shape
    x:float
    baseline:float
    size:float
    start:int
    stop:int

    @property
    def text(self):
        return self.run.text[self.start:self.stop]

    @property
    def geom(self):
        return self.run.group(self.start,self.stop)[0]

    @property
    def box(self):
        l,t,r,b=self.run.group(self.start,self.stop)[1]
        k=self.size/U
        return self.x+l*k,self.baseline+t*k,self.x+r*k,self.baseline+b*k

    @property
    def center(self):
        l,t,r,b=self.box
        return (l+r)*.5,(t+b)*.5

    @property
    def w(self):
        l,t,r,b=self.box
        return r-l

    @property
    def h(self):
        l,t,r,b=self.box
        return b-t

    @property
    def end(self):
        return self.x+self.run.edge(self.stop)*self.size/U

    def edge(self,k):
        return self.x+self.run.edge(self.start+k)*self.size/U

    def span(self,i=0,j=None):
        low=self.start+i
        high=self.start+j if j is not None else self.stop
        return Type(self.run,self.x,self.baseline,self.size,low,high)

    def part(self,s,n=0):
        k=-1
        for _ in range(n+1):k=self.text.index(s,k+1)
        return self.span(k,k+len(s))

    def letters(self):
        keys=[q[0] for q in self.run.entries if self.start<=q[0]<self.stop]+[self.stop]
        for k,j in zip(keys,keys[1:]):
            if self.run.text[k:j].strip():
                yield Type(self.run,self.x,self.baseline,self.size,k,j)

    def moved(self,x=0,y=0):
        return Type(self.run,self.x+x,self.baseline+y,self.size,self.start,self.stop)

    def posed(self,cx=None,cy=None,scale=1):
        a,b=self.center
        if cx is None:cx=a
        if cy is None:cy=b
        return Type(self.run,cx+(self.x-a)*scale,cy+(self.baseline-b)*scale,self.size*scale,self.start,self.stop)

    def toward(self,other,t):
        """Interpolate scale and baseline from one occurrence of the same words."""
        ax=self.edge(0)
        x=mix(ax,other.edge(0),t)
        k=mix(self.size,other.size,t)
        return Type(self.run,x-k*self.run.edge(self.start)/U,mix(self.baseline,other.baseline,t),k,self.start,self.stop)

    def draw(self,c,col=WHITE,alpha=1,dx=0,dy=0,sx=1,sy=None,angle=0,origin=None,blur=0,paint=None):
        if alpha<=.001 or self.start>=self.stop or sx<=.0001:return
        if sy is None:sy=sx
        if sy<=.0001:return
        c.save()
        c.translate(dx,dy)
        if sx!=1 or sy!=1 or angle:
            ax,ay=self.center if origin is None else origin
            c.translate(ax,ay)
            if angle:c.rotate(angle)
            c.scale(sx,sy)
            c.translate(-ax,-ay)
        if paint is not None:
            # Shader coordinates are optical positions in the current layout.
            # Moving to the glyph's font units here would change the lighting.
            c.drawPath(self.screenpath(),paint)
        else:
            c.translate(self.x,self.baseline)
            k=self.size/U
            c.scale(k,k)
            c.drawPath(self.geom,ink(col,alpha,0,blur/k if blur else 0))
        c.restore()

    def screenpath(self):
        out=skia.Path()
        k=self.size/U
        self.geom.transform(skia.Matrix.MakeAll(k,0,self.x,0,k,self.baseline,0,0,1),out)
        return out


def words(s,size,x=960,y=540,style=TITLE,maxw=None,align=.5,base=False):
    sh=shape(s,style)
    l,t,r,b=sh.group(0,len(s))[1]
    if maxw and r>l:size=min(size,maxw*U/(r-l))
    k=size/U
    return Type(sh,x-k*mix(l,r,align),y if base else y-k*(t+b)*.5,size,0,len(s))


def origin(s,size,x,baseline,style=TITLE):
    return Type(shape(s,style),x,baseline,size,0,len(s))


def label(c,s,size,x,y,col=WHITE,style=UI,a=1,align=0,maxw=None,base=False):
    q=words(s,size,x,y,style,maxw,align,base)
    q.draw(c,col,a)
    return q
