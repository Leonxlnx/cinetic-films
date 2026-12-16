"""Shape editorial language and product copy into measured vector ink.

Coordinates are local to the type baseline. Layout uses ink rectangles for
optical centring, HarfBuzz advances for inline text and cluster ranges for
choreography inside phrases. The fonts stay unmodified on disk.
"""
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import uharfbuzz as hb
import skia as sk

FONTS=D/'fonts'
CHOICES=['onest','hankengrotesk','geist','plusjakartasans','dmsans','manrope','lato']
HOUSE='onest'
REAL='lato'

def source(family,weight):
    if family=='lato':
        face='Bold' if weight>=625 and weight<825 else 'Black' if weight>=825 else 'Regular'
        return FONTS/'lato'/f'Lato-{face}.ttf'
    return next((FONTS/family).glob('*.ttf'))

@lru_cache(maxsize=32)
def face(path):
    return hb.Face(path.read_bytes())

@lru_cache(maxsize=56)
def font(family,weight,optical):
    shape=face(source(family,weight))
    f=hb.Font(shape)
    f.scale=(shape.upem,shape.upem)
    options={'wght':weight,'opsz':optical}
    if shape.axis_infos:
        f.set_variations({info.tag:options[info.tag] for info in shape.axis_infos if info.tag in options})
    return f

class Pen:
    def __init__(self):self.p=sk.Path()
    def moveTo(self,a):self.p.moveTo(a[0],-a[1])
    def lineTo(self,a):self.p.lineTo(a[0],-a[1])
    def curveTo(self,a,b,c):self.p.cubicTo(a[0],-a[1],b[0],-b[1],c[0],-c[1])
    def qCurveTo(self,a,b):self.p.quadTo(a[0],-a[1],b[0],-b[1])
    def closePath(self):self.p.close()
    def endPath(self):pass

@lru_cache(maxsize=2500)
def glyph(family,weight,optical,code):
    pen=Pen()
    font(family,weight,optical).draw_glyph_with_pen(code,pen)
    return pen.p

def ma(sx=1,sy=None,x=0,y=0):
    return sk.Matrix.MakeAll(sx,0,x,0,sx if sy is None else sy,y,0,0,1)

def ink_bounds(p):
    r=p.computeTightBounds()
    return r.left(),r.top(),r.right(),r.bottom()

def color(hexcode,alpha=1.0):
    k=int(hexcode.lstrip('#'),16) if isinstance(hexcode,str) else hexcode
    return (round(min(1,max(0,alpha))*255)<<24)|(k&0xffffff)

def paint(c,a=1):
    return sk.Paint(AntiAlias=True,Color=color(c,a))

def block(cv,x,y,w,h,tint,rad=0):
    if w<=0 or h<=0:return
    box=sk.Rect.MakeXYWH(x,y,w,h)
    if rad:cv.drawRoundRect(box,rad,rad,paint(tint))
    else:cv.drawRect(box,paint(tint))

@dataclass(frozen=True)
class Mark:
    start:int
    end:int
    dx:float
    adv:float
    path:sk.Path

class Line:
    def __init__(self,caption,size,weight,family,tracks,ops,marks):
        self.text=caption; self.size=size; self.weight=weight; self.family=family; self.spacing=tracks; self.ops=ops
        self.marks=tuple(marks)
        self.path=sk.Path()
        for g in marks:self.path.addPath(g.path)
        self.l,self.t,self.r,self.b=ink_bounds(self.path)
        self.h=self.b-self.t; self.w=self.r-self.l; self.cx=(self.l+self.r)*.5;self.cy=(self.t+self.b)*.5
        self.width=marks[-1].dx+marks[-1].adv if marks else 0
    def span(self,start=0,end=None):
        tail=len(self.text) if end is None else end
        selected=[g for g in self.marks if g.start>=start and g.start<tail]
        if not selected or selected[0].start!=start or selected[-1].end!=tail:
            raise ValueError(f'Break inside cluster in {self.text!r}, {start}..{end}')
        return Line(self.text[start:tail],self.size,self.weight,self.family,self.spacing,self.ops,selected)
    def pick(self,word,n=0):
        i=-1
        for _ in range(n+1): i=self.text.index(word,i+1)
        return self.span(i,i+len(word))
    def parts(self,*phrases):
        out=[]; j=0
        for part in phrases:
            k=self.text.index(part,j)
            if self.text[j:k].strip():raise ValueError((self.text,j,part))
            out.append(self.span(k,k+len(part)));j=k+len(part)
        assert not self.text[j:].strip()
        return tuple(out)
    def offset(self,x,y,align='center',base='middle'):
        ox=self.cx if align=='center' else (self.l if align=='left' else self.r if align=='right' else 0.)
        oy=self.cy if base=='middle' else self.t if base=='top' else self.b if base=='bottom' else 0.
        return x-ox,y-oy
    def at(self,x=0,y=0,align='center',base='middle'):
        dx,dy=self.offset(x,y,align,base)
        p=sk.Path()
        self.path.transform(ma(x=dx,y=dy),p)
        return p
    def draw(self,cv,x,y,tint=0x211c23,align='center',base='middle',alpha=1.0):
        if not self.text or alpha<=0:return
        cv.save()
        cv.translate(*self.offset(x,y,align,base))
        cv.drawPath(self.path,tint if isinstance(tint,sk.Paint) else paint(tint,alpha))
        cv.restore()

@lru_cache(maxsize=640)
def shape(text,size=124,weight=510,family=HOUSE,tracking=-.025,optical=36,word=0,features=()):
    f=font(family,weight,optical)
    b=hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    b.direction='ltr'; b.language='en'
    hb.shape(f,b,dict(features))
    rows=list(zip(b.glyph_infos,b.glyph_positions))
    m=size/f.face.upem
    x=0.;marks=[]
    for j,(g,pos) in enumerate(rows):
        if g.codepoint==0:raise ValueError(f'Unmapped glyph in {family} {text!r} at {g.cluster}')
        a=g.cluster;e=rows[j+1][0].cluster if j+1<len(rows) else len(text)
        if e==a:raise ValueError('unexpected multi-codepoint cluster',text)
        uv=glyph(family,weight,optical,g.codepoint)
        path=sk.Path()
        uv.transform(ma(m,x=x+m*pos.x_offset,y=-m*pos.y_offset),path)
        adv=pos.x_advance*m+(word*size if text[a:e]==' ' else 0)
        marks.append(Mark(a,e,x,adv,path))
        x+=adv+size*tracking
    return Line(text,size,weight,family,tracking,optical,marks)

@lru_cache(maxsize=42)
def optical_pairs(line,pairs):
    """Apply final pair spacing in em after shaping. Clusters stay intact."""
    distances=dict(pairs)
    dx=0.
    positioned=[]
    for g in line.marks:
        add=line.size*distances.get(line.text[g.end-1:g.end+1],0.)
        newpath=sk.Path()
        g.path.transform(ma(x=dx),newpath)
        positioned.append(Mark(g.start,g.end,g.dx+dx,g.adv+add,newpath))
        dx+=add
    return Line(line.text,line.size,line.weight,line.family,line.spacing,line.ops,positioned)

def interface(text,size=15,weight=400,tracking=.0):
    return shape(text,size,weight,REAL,tracking,14)

def sheet():
    scale=.85;w=1816;h=150
    s=sk.Surface(round(w*scale),round(h*len(CHOICES)*scale))
    c=s.getCanvas();c.scale(scale,scale);c.clear(color(0xfaf7ef))
    for j,f in enumerate(CHOICES):
        y=j*h
        block(c,0,y,w,1,0xcac1d1)
        interface(f,22).draw(c,25,y+27,0x793d69,'left')
        headline=shape('Talk where you type.',76,500,f,-.032)
        headline.draw(c,24,y+88,0x2d0b32,'left')
        shape('Slack huddles',69,560,f,-.033).draw(c,1088,y+59,0x2d0b32)
        shape('Which one? AI notes  1:15 PM   gQwP',32,450,f,-.017).draw(c,1088,y+115,0x43263d)
        sample=shape('decision',79,500,f,-.039)
        block(c,1402,y+14,389,120,0x321035,24)
        sample.draw(c,1597,y+74,0xfffcf4)
        print(f,round(headline.w,1),round(headline.h,1),round(sample.w,1))
    s.makeImageSnapshot().save(str(D/'cache'/'type-options.png'),sk.kPNG)

if __name__=='__main__':sheet()
