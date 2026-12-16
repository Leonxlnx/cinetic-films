"""Optically aligned lettering and the original Kiprill wing mark.
All active text is measured from shaped upright Instrument Sans outlines.
"""
from shape import *
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen

COBALT='#193cdc';DEEP='#112369';EMBER='#ff641c';PALE='#f4f3eb';INK='#0c1121'
def rgba(hexcolor,alpha=1.):
    if isinstance(hexcolor,int):return hexcolor
    a=round(255*lim(alpha))
    return (a<<24)+int(hexcolor.strip('#'),16)
def fill(color,opacity=1.):
    return sk.Paint(Color=rgba(color,opacity),AntiAlias=True)
def stroke(color,weight=1.,opacity=1.):
    return sk.Paint(Color=rgba(color,opacity),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=weight,StrokeCap=sk.Paint.kRound_Cap,StrokeJoin=sk.Paint.kRound_Join)
def surface(w,h):
    return sk.Surface.MakeRaster(sk.ImageInfo.Make(int(w),int(h),sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType))
def pixels(sf):
    return np.asarray(sf.makeImageSnapshot())
def canvas_rect(x,y,w,h):
    return sk.Rect.MakeXYWH(x,y,w,h)
def rect(can,x,y,w,h,color,alpha=1.,radius=0):
    if radius:can.drawRoundRect(canvas_rect(x,y,w,h),radius,radius,fill(color,alpha))
    else: can.drawRect(canvas_rect(x,y,w,h),fill(color,alpha))
def circle(can,x,y,r,color,alpha=1.):
    can.drawCircle(x,y,r,fill(color,alpha))
def line(can,x,y,x1,y1,w,color,alpha=1.):
    can.drawLine(x,y,x1,y1,stroke(color,w,alpha))
class Pen(BasePen):
    def __init__(self,gs):
        super().__init__(gs);self.path=sk.Path()
    def _moveTo(self,a):self.path.moveTo(*a)
    def _lineTo(self,a):self.path.lineTo(*a)
    def _curveToOne(self,a,b,c):self.path.cubicTo(*a,*b,*c)
    def _qCurveToOne(self,a,b):self.path.quadTo(*a,*b)
    def _closePath(self):self.path.close()
@lru_cache(maxsize=12)
def setup(weight,family):
    path=A/(family+'.ttf')
    tt=TTFont(path)
    font=hb.Font(hb.Face(path.read_bytes()))
    location={'wght':weight,'wdth':100}
    font.set_variations(location)
    return tt,font,tt.getGlyphSet(location=location)
@lru_cache(maxsize=900)
def letter(gid,weight=470,family='InstrumentSans'):
    tt,_,gs=setup(weight,family)
    name=tt.getGlyphName(gid)
    pen=Pen(gs)
    gs[name].draw(pen)
    return pen.path
class Word:
    def __init__(self,word,weight=470,family='InstrumentSans',spacing=0.):
        self.text=word;self.weight=weight;self.family=family
        tt,font,gs=setup(weight,family)
        buf=hb.Buffer();buf.add_str(word);buf.guess_segment_properties()
        hb.shape(font,buf,{'kern':True,'liga':True})
        self.units=tt['head'].unitsPerEm
        pts=[];x=0.;self.chars=[]
        for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
            assert info.codepoint!=0,f'Missing glyph in {word}'
            gl=letter(info.codepoint,weight,family)
            gx=x+pos.x_offset;gy=pos.y_offset
            self.chars.append((gl,gx,gy,info.cluster,info.codepoint))
            if not gl.isEmpty():
                box=gl.computeTightBounds()
                pts.extend([(gx+box.left(),gy+box.top()),(gx+box.right(),gy+box.bottom())])
            x+=pos.x_advance+spacing*self.units
        pts=np.asarray(pts)
        self.lo=pts.min(axis=0);self.hi=pts.max(axis=0)
        self.mid=(self.lo+self.hi)*.5
        self.width=(self.hi[0]-self.lo[0])/self.units;self.height=(self.hi[1]-self.lo[1])/self.units
    def box(self,x,y,size,anchor=.5):
        w,h=self.width*size,self.height*size
        return x-anchor*w,y-h*.5,w,h
    def baseline(self,y,size):
        return y+self.mid[1]*size/self.units
    def draw(self,can,x,y,size,color=INK,opacity=1.,anchor=.5,baseline=False,perglyph=None):
        k=size/self.units
        left=x-(self.lo[0]+(self.hi[0]-self.lo[0])*anchor)*k
        base=y if baseline else self.baseline(y,size)
        paint=fill(color,opacity)
        can.save()
        can.translate(left,base)
        can.scale(k,-k)
        for i,(gl,gx,gy,cl,_) in enumerate(self.chars):
            if gl.isEmpty():continue
            if perglyph:
                dx,dy,rot,scale,alpha=perglyph(i,cl)
                if alpha<=0.:continue
            else:dx=dy=rot=0;scale=alpha=1.
            can.save()
            can.translate(gx+dx/k,gy-dy/k)
            if rot:can.rotate(-rot)
            if scale!=1.:can.scale(scale,scale)
            can.drawPath(gl,paint if alpha==1. else fill(color,opacity*alpha))
            can.restore()
        can.restore()
    def svg(self,x,y,size,c):
        k=size/self.units
        tt,_,gs=setup(self.weight,self.family)
        base=self.baseline(y,size)
        left=x-self.mid[0]*k
        paths=[f'<g fill="{c}" transform="translate({left:.4f} {base:.4f}) scale({k:.7f} {-k:.7f})">']
        for gl,gx,gy,_,gid in self.chars:
            pen=SVGPathPen(gs);gs[tt.getGlyphName(gid)].draw(pen)
            paths.append(f'<path transform="translate({gx:.3f} {gy:.3f})" d="{pen.getCommands()}"/>')
        paths.append('</g>')
        return '\n'.join(paths)
@lru_cache(maxsize=640)
def word(text,weight=470,family='InstrumentSans',spacing=0.):return Word(text,weight,family,spacing)
def text(can,string,x,y,size,color=INK,weight=470,opacity=1.,anchor=.5,spacing=0.,baseline=False,perglyph=None):
    line=word(string,weight,'InstrumentSans',spacing)
    line.draw(can,x,y,size,color,opacity,anchor,baseline,perglyph)
    return line
def form(path):
    out=sk.Path()
    for op,*pts in path:
        {'M':out.moveTo,'L':out.lineTo,'Q':out.quadTo,'C':out.cubicTo,'Z':out.close}[op](*pts)
    return out
# Nominal emblem variants for the drawing desk.
THREE=[
    [('M',1,5),('Q',-2,0,4,0),('L',25,0),('Q',29,0,31,4),('L',56,47),('L',45,65),('Q',42,70,38,64),('Z',)],
    [('M',37,5),('Q',34,0,40,0),('L',56,0),('Q',61,0,63,4),('L',72,19),('L',60,40),('Z',)],
    [('M',70,5),('Q',67,0,73,0),('L',99,0),('Q',103,0,99,3),('L',76,15),('Z',)]
]
PRISM=[
    [('M',2,5),('Q',-2,0,4,0),('L',30,0),('Q',35,0,38,5),('L',57,31),('L',40,53),('Z',)],
    [('M',3,29),('Q',-1,24,5,24),('L',10,24),('L',35,56),('Q',40,63,33,64),('L',29,64),('Z',)],
    [('M',45,5),('Q',41,0,47,0),('L',96,0),('Q',101,0,97,3),('L',73,16),('L',49,49),('L',62,30),('Z',)]
]
FLIGHT=[
    [('M',.8,4.4),('Q',-1.6,0,4.2,0),('L',25,0),('Q',29,0,32,5),('L',55.5,43),('L',43,62),('Q',40,67,36,61),('Z',)],
    [('M',37.5,4.4),('Q',34.8,0,40.5,0),('L',61.2,0),('Q',65.5,0,68.5,4.7),('L',73,12),('L',59.5,36),('Z',)],
    [('M',68,35),('L',80,14),('Q',82,10,87,10),('L',105,10),('Q',109,10,105.5,12.7),('Z',)]
]
FIN=[
    [('M',1,3.8),('Q',-2,0,3.6,0),('L',25.25,0),('Q',30,0,33,4.7),('L',64,49),('L',54,63),('Q',50,68.8,46.2,63),('Z',)],
    [('M',40.2,3.8),('Q',37.5,0,43.2,0),('L',64,0),('Q',69,0,72,5),('L',83,20),('L',68.1,42.9),('Z',)],
    [('M',80.3,3.8),('Q',77.6,0,83.5,0),('L',111,0),('Q',115,0,111,3),('L',89,15.4),('Z',)]
]
WING=[
    [('M',2.2,3.9),('Q',-1.8,0,4.3,0),('L',29,0),('Q',34.2,0,38.1,3.8),('L',69.3,35),('L',54.9,49.5),('Q',51.3,53,47.5,49.4),('Z',)],
    [('M',47.2,3.9),('Q',43.2,0,49.3,0),('L',73.6,0),('Q',78.8,0,82.8,3.8),('L',91.7,12.7),('L',74.8,29.6),('Z',)],
    [('M',60.2,54.8),('L',91.7,23.2),('Q',95.5,19.5,100.3,19.5),('L',122,19.5),('Q',126.9,19.5,122,22.3),('L',77,49),('L',67.8,62.2),('Z',)]
]
VANE=[
    [('M',0,35),('Q',0,30,4.1,27.7),('L',36,9.3),('L',36,25),('Q',36,29,32.2,31.2),('L',0,49.8),('Z',)],
    [('M',10.7,52.4),('L',60.8,23.5),('L',60.8,39.4),('Q',60.8,43.5,57.1,45.7),('L',24.3,64.7),('Q',21.1,66.4,18.9,63.7),('Z',)],
    [('M',42,5.9),('L',48.1,2.4),('Q',52,-.1,56.9,0),('L',103,0),('Q',108,0,103.9,2.5),('L',42,38.2),('Z',)]
]
PLUME=[
    [('M',.95,3.53),('Q',-1.38,0,3.23,0),('L',20.5,0),('Q',25.7,0,28.7,4.5),('L',57.2,47.2),('L',46.8,62.75),('Q',43.4,67.63,39.99,62.75),('Z',)],
    [('M',34.7,3.53),('Q',32.33,0,36.98,0),('L',53,0),('Q',58.2,0,61.2,4.5),('L',73,22.2),('L',60.7,41.1),('Z',)],
    [('M',58.9,60.9),('L',84.27,22.4),('Q',87.5,17.6,92.89,17.6),('L',113.2,17.6),('Q',118.5,17.62,114.4,20.56),('L',58.14,64.7),('Q',55.4,66.1,58.9,60.9),('Z',)]
]
class Identity:
    def __init__(self,paths=THREE,name='Kiprill',weight=526,spacing=-.035):
        self.raw=paths; self.paths=[form(q) for q in paths]
        box=sk.Rect.MakeEmpty()
        for p in self.paths:box.join(p.computeTightBounds())
        self.iconbox=box
        self.wh=box.width()/box.height()
        self.name=word(name,weight,'InstrumentSans',spacing)
    def icon(self,can,x,y,h,c=COBALT,parts=None):
        can.save()
        can.translate(x,y)
        sc=h/self.iconbox.height();can.scale(sc,sc)
        can.translate(-self.iconbox.centerX(),-self.iconbox.centerY())
        for i,path in enumerate(self.paths):
            can.save()
            if parts:
                dx,dy,a,r=parts(i)
                can.translate(dx,dy);can.rotate(r,36.,19.)
            else:a=1.
            can.drawPath(path,fill(c,a))
            can.restore()
        can.restore()
    def layout(self,x=960,y=540,size=92,k=.721,gap=.265):
        iconw=size*k*self.wh
        namew=size*self.name.width
        total=iconw+gap*size+namew
        return x-(namew+size*gap)*.5, x+(iconw+size*gap)*.5, total, max(size*k,self.name.height*size)
    def draw(self,can,x=960.,y=540.,size=92.,c=COBALT,k=.721,gap=.265,parts=None,fn=None):
        ix,nx,w,h=self.layout(x,y,size,k,gap)
        self.icon(can,ix,y-.065*size,size*k,c,parts)
        self.name.draw(can,nx,y,size,c,perglyph=fn)
        return w,h
    def svg(self,path,x=960.,y=540.,size=92.,c=COBALT,k=.721,gap=.265):
        ix,nx,w,h=self.layout(x,y,size,k,gap)
        scale=size*k/self.iconbox.height()
        logo=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.4f}" height="{h:.4f}" viewBox="{x-w*.5:.4f} {y-h*.5:.4f} {w:.4f} {h:.4f}">',f'<g fill="{c}" transform="translate({ix:.4f} {y-.065*size:.4f}) scale({scale:.6f}) translate({-self.iconbox.centerX():.4f} {-self.iconbox.centerY():.4f})">']
        for item in self.raw:
            cmd=' '.join(' '.join(str(v) for v in node) for node in item)
            logo.append(f'<path d="{cmd}"/>')
        logo+=['</g>',self.name.svg(nx,y,size,c),'</svg>']
        path.write_text('\n'.join(logo))
identity=Identity(WING,weight=515,spacing=-.035)
def proof():
    sf=surface(1480,980); c=sf.getCanvas();c.clear(rgba(PALE))
    for j,item in enumerate([THREE,FIN,PLUME,FLIGHT,WING,VANE]):
        logo=Identity(item)
        row,col=divmod(j,2)
        if col==1:rect(c,col*740,row*235,740,235,COBALT)
        logo.draw(c,370+col*740,118+row*235,96,c=COBALT if col==0 else PALE)
    text(c,'One print. Twelve frames.',740,786,68,INK,470)
    text(c,'A photo you can play.',740,899,64,COBALT,495,spacing=-.024)
    write_jpg(pixels(sf),'typography.jpg')
if __name__=='__main__':proof()
