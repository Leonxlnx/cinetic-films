"""HarfBuzz measurement and the original live outline layer.

All display phrases retain physical glyph positions from shaping. The keys
use UTF-32 cluster positions, so syllables and colored ranges can be addressed
without re-spacing the enclosed run. Point coordinates are in native film px.
"""
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
import sys
import math
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import skia as sk
import uharfbuzz as hb

@lru_cache(maxsize=256)
def color(value):
    if isinstance(value,int): return value
    value=value.lstrip('#')
    return int(('ff' if len(value)==6 else '')+value,16)

def ink(col,a=1,**kw):
    p=sk.Paint(Color=color(col),AntiAlias=True,**kw)
    if a<1: p.setAlphaf(max(0,a))
    return p

def paint(c,path,col,a=1):
    if a>.0009 and not path.isEmpty(): c.drawPath(path,ink(col,a))

def tx(path,x=0,y=0,s=1,z=None):
    dst=sk.Path()
    path.transform(sk.Matrix.MakeAll(s,0,x,0,s if z is None else z,y,0,0,1),dst)
    return dst

def place(path,x=0,y=0):
    b=path.computeTightBounds()
    return tx(path,x-b.centerX(),y-b.centerY())

def box(path):
    b=path.computeTightBounds()
    return b.left(),b.top(),b.right(),b.bottom()

class Outline:
    def __init__(self):
        self.p=sk.Path()
    def moveTo(self,p):
        self.p.moveTo(p[0],-p[1])
    def lineTo(self,p):
        self.p.lineTo(p[0],-p[1])
    def qCurveTo(self,p,q):
        self.p.quadTo(p[0],-p[1],q[0],-q[1])
    def curveTo(self,p,q,r):
        self.p.cubicTo(p[0],-p[1],q[0],-q[1],r[0],-r[1])
    def closePath(self): self.p.close()

@lru_cache(maxsize=16)
def face(path): return hb.Face(Path(path).read_bytes())

@lru_cache(maxsize=54)
def font(path,weight,optical):
    f=hb.Font(face(path))
    f.scale=(f.face.upem*4,)*2
    f.set_variations(dict(wght=weight,opsz=optical))
    return f

@lru_cache(maxsize=2700)
def glyph(path,weight,optical,gid):
    o=Outline();font(path,weight,optical).draw_glyph_with_pen(gid,o)
    return o.p

def resolve(name=None):
    if not name: return str(P/'assets'/'Onest.ttf')
    return str(name)

@dataclass(frozen=True)
class Letter:
    at:int
    x:float
    adv:float
    path:sk.Path

class Line:
    """Accessory paths don't modify the shape of the parent line."""
    def __init__(self,text,size,weight,tracking,target,optical):
        f=font(target,weight,optical)
        b=hb.Buffer()
        b.add_codepoints([ord(ch) for ch in text]); b.guess_segment_properties()
        hb.shape(f,b,{'kern':True,'calt':True,'liga':True})
        ratio=size/f.scale[0]
        self.parts=[]
        self.full=sk.Path()
        self.text=text
        self.size=size
        x=0
        for g,pos in zip(b.glyph_infos,b.glyph_positions):
            assert g.codepoint != 0, "missing glyph in "+text
            adv=pos.x_advance*ratio
            p=tx(glyph(target,weight,optical,g.codepoint),
                 x+pos.x_offset*ratio,-pos.y_offset*ratio,ratio)
            if not p.isEmpty():self.full.addPath(p)
            self.parts.append(Letter(g.cluster,x,adv,p))
            x+=adv+tracking*size
        self.advance=x-tracking*size
        self.b=self.full.computeTightBounds()
        self.w,self.h=self.b.width(),self.b.height()
        self.cx,self.cy=self.b.centerX(),self.b.centerY()
    def slice(self,i,j=None):
        p=sk.Path()
        for letter in self.parts:
            if letter.at>=i and (j is None or letter.at<j):
                p.addPath(letter.path)
        return p
    def locate(self,needle):
        i=self.text.index(needle)
        return self.slice(i,i+len(needle))
    def centered(self,x=960,y=540):
        return tx(self.full,x-self.cx,y-self.cy)
    def baseline(self,x,y):
        return tx(self.full,x,y)
    def origin(self,x=960,y=540):
        return x-self.cx,y-self.cy
    def starts(self):
        return [v.at for v in self.parts]

@lru_cache(maxsize=750)
def shape(text,size=132,weight=485,tracking=-.032,name=None,optical=38):
    return Line(text,size,weight,tracking,resolve(name),optical)

def say(c,text,x,y,size,fill,weight=485,tracking=-.032,opacity=1,align='center',name=None):
    r=shape(text,size,weight,tracking,name)
    a={'center':r.cx,'left':r.b.left(),'right':r.b.right()}[align]
    c.save(); c.translate(x-a,y-r.cy);paint(c,r.full,fill,opacity);c.restore()
    return r
