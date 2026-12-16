"""One source of truth for lineup, glyph outlines and the concert's registration."""
from pathlib import Path
import math,sys,functools,os,csv
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from PIL import Image
import skia as sk
import uharfbuzz as hb
from ink import xf,paint,rect,rr,box,disk,line,path,blit,W,K,mix,rgb,color,tint,layer
cache=functools.lru_cache(None)
PI=math.pi
TAU=math.tau
def a(x):return np.asarray(x,dtype='f4')
def v(*x):return a(x)
def sat(x):return min(1.,max(0.,x))
def sm(x):return x*x*(3.-2.*x)
def sm5(x):return x*x*x*(x*(x*6.-15.)+10.)
def step(s,e,x):return sm(sat((x-s)/(e-s)))
def ee(s,e,x):return sm5(sat((x-s)/(e-s)))
def cubic(s,e,x):return 1.-(1.-sat((x-s)/(e-s)))**3
def ringdown(t,rise=.08,frequency=4.,decay=6.4):
    return step(-rise,0.,t)*math.exp(-max(.0,t)*decay)*math.cos(TAU*max(.0,t)*frequency)
def mat3(angle=0.,scale=1.,cx=0.,cy=0.):
    q=np.deg2rad(angle);c=math.cos(q)*scale;s=math.sin(q)*scale
    return a([[c,-s,cx],[s,c,cy],[0.,0.,1.]])
def apply(m,p):return a(p)@m[:2,:2].T+m[:2,2]
with (D/'lineup.csv').open(encoding='utf8',newline='') as f:
    DATA=list(csv.reader(f))
FIELDS=DATA[0]
ROWS=DATA[1:]
ORDER=(2,0,1)
if len(ROWS)!=3 or any(len(row)!=3 for row in ROWS):raise ValueError('This film uses a 3 × 3 show chart.')
if ROWS!=sorted(ROWS):raise ValueError('Concert order must match the show times.')
CLOCK,ACT,STAGE=range(3)
ANTON='anton'
WIDE='archivo'
UI='googlesans'
CELL='roboto'
CLOCK_WEIGHT=841
CLOCK_TRACK=-.032
# Preserve a visible gap at rd, al and ft as the stage names flex.
ROOM_TRACKS=(-.021,-.027,-.005)
GREY=0xE3E3E3
@cache
def typeface(family,weight,width,grade):
    p=D/'type'/(family+'.ttf')
    tf=sk.Typeface.MakeFromFile(str(p))
    if not tf:raise ValueError(f'No typeface at {p}')
    face=hb.Font(hb.Face(p.read_bytes()))
    axes={UI:{'wght':weight,'opsz':18,'GRAD':grade},ANTON:{},
          WIDE:{'wght':weight,'wdth':width},CELL:{'wght':weight,'wdth':width}}[family]
    if axes:
        pos=sk.FontArguments.VariationPosition
        coords=pos.Coordinates([pos.Coordinate(int.from_bytes(key.encode('ascii'),'big'),value) for key,value in axes.items()])
        args=sk.FontArguments().setVariationDesignPosition(pos(coords))
        tf=tf.makeClone(args)
        face.set_variations(axes)
    em=tf.getUnitsPerEm()
    return face,sk.Font(tf,em),em
@functools.lru_cache(maxsize=2560)
def shape(text,family=UI,weight=500,tracking=-.014,width=100,grade=0):
    face,font,em=typeface(family,weight,width,grade)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    hb.shape(face,b,{'kern':True,'liga':True})
    ids=[g.codepoint for g in b.glyph_infos]
    if 0 in ids:raise ValueError('Missing glyph in '+family+' '+text)
    out=sk.Path();x=0.
    for p,q in zip(font.getPaths(ids),b.glyph_positions):
        if p is not None:out.addPath(p,x+q.x_offset,-q.y_offset)
        x+=q.x_advance+tracking*em
    return out,em,(x/em)-tracking
def measure(text,size,weight=500,tracking=-.014,family=UI,width=100,grade=0):
    return shape(text,family,weight,tracking,width,grade)[2]*size
def showtime(c,time,x,y,h,span,shade,align=.0):
    width=measure(time,h,CLOCK_WEIGHT,CLOCK_TRACK,CELL,100)
    label(c,time,x,y,h,CLOCK_WEIGHT,shade,track=CLOCK_TRACK,align=align,family=CELL,scale=span/width)
def label(c,text,x,y,size,weight=500,ink=K,track=-.014,align=0.,o=1.,grade=0,family=UI,width=100,
          baseline=False,slant=0.,scale=1.,stroke=0.):
    if o<.001 or not text:return
    q,em,advance=shape(text,family,weight,track,width,grade)
    bbox=q.computeTightBounds()
    c.save()
    c.translate(x,y)
    c.scale(size/em*scale,size/em)
    c.skew(slant,0.)
    c.translate(-advance*em*align,0. if baseline else -bbox.centerY())
    c.drawPath(q,paint(ink,o,stroke*em/size))
    c.restore()
def block(c,text,x,y,w,h,ink=W,weight=900,family=WIDE,width=100,track=-.055,
          o=1.,slant=0.,stroke=0.):
    if o<.001 or w<.001 or h<.001:return
    q,em,advance=shape(text,family,weight,track,width)
    b=q.computeTightBounds()
    sx=w/b.width();sy=h/b.height()
    c.save();c.translate(x,y);c.skew(slant,0.);c.scale(sx,sy)
    c.translate(-b.centerX(),-b.centerY())
    c.drawPath(q,paint(ink,o,stroke/math.sqrt(sx*sy)))
    c.restore()
def sheet(w=1920.,h=1080.,n=1.,bg=None):
    page=sk.Surface(round(w*n),round(h*n))
    c=page.getCanvas()
    c.clear(0 if bg is None else color(bg))
    c.scale(n,n)
    return page,c
def pixels(page):
    return page.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def alpha(page):
    return np.ascontiguousarray(pixels(page)[:,:,3:4])
def save(page,name):
    Image.fromarray(pixels(page)).save(D/'prev'/name)
@cache
def svg(name):
    file=D/'type/icons'/f'{name}.svg'
    src=file.read_text('utf8').replace('fill="none"','fill="none"')
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(src.encode('utf8')))
@cache
def emblem(name):
    if name=='sheets':
        # The source requests an alpha mask. Skia treats SVG masks as
        # luminance, so represent fully opaque pixels in the mask as white.
        # The visible paths keep the published brand colors.
        src=(D/'source/sheets.svg').read_text('utf8')
        src=src.replace('style="mask-type:alpha"><path fill="#0ebc5f"', 'style="mask-type:alpha"><path fill="#ffffff"')
        dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(src.encode('utf8')))
        page,c=sheet(192.,192.,3.)
        dom.render(c)
        return page.makeImageSnapshot()
    return sk.Image.open(str(D/'source'/f'{name}.png'))
@cache
def icon_image(name,ink):
    dom=svg(name)
    page,c=sheet(24.,24.,10.)
    dom.render(c)
    pt=paint(ink);pt.setBlendMode(sk.BlendMode.kSrcIn)
    c.drawPaint(pt)
    return page.makeImageSnapshot()
def icon(c,name,x,y,size,ink=W,o=1.):
    blit(c,icon_image(name,ink),x-size*.5,y-size*.5,size,o=o)

