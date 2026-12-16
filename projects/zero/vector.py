"""Responsive vector interface art and measured Geist text."""
from pathlib import Path
import math,sys,contextlib,functools
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import skia as sk
import uharfbuzz as hb
import numpy as np
from botanical_icons import ICONS
cache=functools.lru_cache
WHITE=0xffffff
BLACK=0x171717
PAPER=0xfafafa
EDGE=0xe6e6e6
MUTED=0x666666
BLUE=0x0070f3
ROSE=0xfbcfe8
MIST=0xfbfbf2
BARK=0x13251b

def cap(a):return max(0.,min(1.,a))
def interp(a,b,t):return a+(b-a)*t
def between(a,b,t):return cap((t-a)/(b-a))
def smooth(a,b,t):
    v=between(a,b,t)
    return v*v*(3.-2.*v)
def sweep(a,b,t,p=2.35):
    q=between(a,b,t)
    return q**p/(q**p+(1-q)**p)
def land(a,b,t,n=3.8):
    v=between(a,b,t)
    return 1.-(1.-v)**n
def bell(a,width,t):return math.exp(-((t-a)/width)**2)
def rgb(n):return (n>>16&255,n>>8&255,n&255)
def color(n,alpha=1):return n | (round(255*cap(alpha))<<24)
def blend(a,b,t):
    parts=[round(interp(i,j,cap(t))) for i,j in zip(rgb(a),rgb(b))]
    return parts[0]<<16|parts[1]<<8|parts[2]

def pen(i=BLACK,alpha=1,weight=0,sigma=0,butt=False):
    p=sk.Paint(AntiAlias=True,Color=color(i,alpha))
    if weight:
        p.setStrokeWidth(weight);p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeCap(sk.Paint.kButt_Cap if butt else sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if sigma>0:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,sigma))
    return p

def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
@cache(14)
def soft_rectangle(w,h,i,r,a,sigma,scale):
    margin=math.ceil(3.83*sigma*scale)+3
    width=math.ceil(w*scale)+margin*2
    height=math.ceil(h*scale)+margin*2
    layer=sk.Surface(width,height)
    target=layer.getCanvas()
    target.clear(0)
    target.translate(margin,margin)
    target.scale(scale,scale)
    target.drawRoundRect(rect(0.,0.,w,h),r,r,pen(i,a,sigma=sigma))
    return layer.makeImageSnapshot(),margin/scale,width/scale,height/scale

def panel(c,x,y,w,h,i=WHITE,r=0,a=1,weight=0,sigma=0):
    if a<.002 or min(w,h)<=0:return
    q=rect(x,y,w,h)
    if sigma<=0 and weight<=0 and c.quickReject(q):return
    if sigma>0 and weight<=0 and w*h>4000.:
        scale=round(abs(c.getTotalMatrix().getScaleX()),5)
        image,pad,rw,rh=soft_rectangle(w,h,i,r,a,sigma,max(.5,scale))
        matrix=c.getTotalMatrix()
        px,py=matrix.mapXY(x-pad,y-pad)
        if abs(matrix.getSkewX())+abs(matrix.getSkewY())<.00001:
            c.save()
            c.resetMatrix()
            c.drawImage(image,round(px),round(py))
            c.restore()
        else:
            c.drawImageRect(image,rect(x-pad,y-pad,rw,rh),sk.SamplingOptions(sk.FilterMode.kLinear))
        return
    if r:c.drawRoundRect(q,r,r,pen(i,a,weight,sigma))
    else:c.drawRect(q,pen(i,a,weight,sigma))
def circle(c,x,y,r,i,a=1,stroke=0,sigma=0):
    if r>0 and a>=.002:c.drawCircle(x,y,r,pen(i,a,stroke,sigma))
def border(c,x,y,w,h,i=EDGE,r=0,weight=1,a=1):panel(c,x,y,w,h,i,r,a,weight)
def cut(c,x,y,w,h,r=0,minus=False):
    shape=rect(x,y,w,h)
    op=sk.ClipOp.kDifference if minus else sk.ClipOp.kIntersect
    if r==0:c.clipRect(shape,op,True)
    else:c.clipRRect(sk.RRect.MakeRectXY(shape,r,r),op,True)
def segment(c,x,y,u,v,i=BLACK,w=1.5,a=1,butt=False):
    if a>=.002:c.drawLine(x,y,u,v,pen(i,a,w,butt=butt))
def lineart(c,pts,i=BLACK,w=1.5,a=1,close=False):
    p=sk.Path().moveTo(*pts[0])
    for q in pts[1:]:
        if len(q)==2:p.lineTo(*q)
        elif len(q)==4:p.quadTo(*q)
        else:p.cubicTo(*q)
    if close:p.close()
    c.drawPath(p,pen(i,a,w))
    return p
def ramp(c,x,y,w,h,top,bottom,opacity0,opacity1):
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeLinear(((x,y),(x,y+h)),[color(top,opacity0),color(bottom,opacity1)]))
    c.drawRect(rect(x,y,w,h),p)
@contextlib.contextmanager
def move(c,x=0,y=0,z=1,theta=0,origin=(0,0),alpha=1,bounds=None):
    if alpha<.999:c.saveLayerAlpha(bounds,round(255*cap(alpha)))
    else:c.save()
    c.translate(x,y)
    if theta:c.rotate(theta)
    if z!=1:c.scale(z,z)
    if origin!=(0,0):c.translate(-origin[0],-origin[1])
    try:yield
    finally:c.restore()

@cache(8)
def fonts(weight):
    fn=Z/'assets'/f'g{weight}.ttf'
    data=fn.read_bytes()
    face=sk.Typeface.MakeFromData(sk.Data.MakeWithCopy(data))
    em=face.getUnitsPerEm()
    shaper=hb.Font(hb.Face(data))
    shaper.scale=em,em
    return shaper,sk.Font(face,em),em
@cache(1200)
def shaping(s,weight,tracking,tabular):
    shaper,f,em=fonts(weight)
    q=hb.Buffer()
    q.add_str(s);q.guess_segment_properties()
    hb.shape(shaper,q,{'kern':True,'liga':True,'tnum':bool(tabular)})
    ids=[v.codepoint for v in q.glyph_infos]
    if 0 in ids:raise ValueError((s,'has missing glyph'))
    glyphs=f.getPaths(ids)
    path=sk.Path()
    pos=0.
    for p,g in zip(q.glyph_positions,glyphs):
        if g is not None:path.addPath(g,pos+p.x_offset,-p.y_offset)
        pos+=p.x_advance+tracking*em
    return path, pos/em-tracking, em
def advance(s,z=14,b=400,k=-.012,tab=False):
    return shaping(s,b,k,tab)[1]*z if s else 0
def label(c,s,x,y,z=14,i=BLACK,b=400,k=-.012,align=.5,a=1,tab=False):
    if not s or a<.002:return
    path,w,em=shaping(s,b,k,tab)
    x-=w*z*align
    if c.quickReject(rect(x-z*.14,y-z*.73,w*z+z*.3,z*1.52)):return
    c.save()
    c.translate(x,y+.346*z)
    c.scale(z/em,z/em)
    c.drawPath(path,pen(i,a));c.restore()
def tag(c,s,x,y,**kwargs):return label(c,s,x,y,align=0,**kwargs)
def chevron(c,x,y,w=8,angle=0,i=MUTED,a=1,stroke=1.45):
    with move(c,x,y,1,angle):
        lineart(c,[(-w*.5,-w*.22),(0,w*.22),(w*.5,-w*.22)],i,stroke,a)
def plus(c,x,y,z=14,i=MUTED,a=1,stroke=1.45):
    segment(c,x-z/2,y,x+z/2,y,i,stroke,a);segment(c,x,y-z/2,x,y+z/2,i,stroke,a)
def ellipsis(c,x,y,i=MUTED,r=1.35):
    for d in (-4.65,0,4.65):circle(c,x+d,y,r,i)
def crosshair(c,x,y,r=8,a=1):
    for w,col in [(3.1,WHITE),(1.24,BLACK)]:
        plus(c,x,y,r*2,col,a,w)
def check(c,x,y,r=8,i=WHITE,a=1):
    lineart(c,[(x-r*.65,y-.06*r),(x-r*.16,y+.432*r),(x+.69*r,y-.5*r)],i,.166*r,a)
def spinner(c,x,y,r=6,t=0,i=MUTED):
    for j in range(10):
        theta=2*math.pi*(j/10.+t)
        dx,dy=math.sin(theta),-math.cos(theta)
        segment(c,x+dx*r*.65,y+dy*r*.65,x+dx*r,y+dy*r,i,.19*r,.17+.75*j/9)
def external(c,x,y,r=7,i=BLACK,a=1,weight=1.45):
    lineart(c,[(x-r*.54,y-r*.65),(x+r*.65,y-r*.65),(x+r*.65,y+r*.54)],i,weight,a)
    segment(c,x-r*.65,y+r*.65,x+r*.57,y-r*.57,i,weight,a)
def planet(c,x,y,r=7,i=BLACK,a=1):
    w=r*.17
    circle(c,x,y,r,i,a,w)
    segment(c,x-r,y,x+r,y,i,w,a)
    for d in (-1,1):
        lineart(c,[(x,y-r),(x+d*r*.575,y-r*.74,x+d*r*.575,y+r*.74,x,y+r)],i,w,a)
def caret(c,x,y,r=7,i=BLACK,a=1):
    lineart(c,[(x-r*.7,y-.18*r),(x,y-.88*r),(x+.7*r,y-.18*r)],i,.226*r,a)
    segment(c,x,y-.8*r,x,y+.82*r,i,.226*r,a)
def extract_svg(source,i):
    data=source.replace('currentColor',f'#{i:06x}').encode('utf-8')
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(data))
@cache(64)
def get_svg(key,i):
    source=(Z/'assets'/'v0.svg').read_text() if key=='v0' else ICONS[key]
    return extract_svg(source,i)
def stamp(c,key,x,y,w,i=BLACK,a=1):
    if a<.001 or w<=0:return
    pic=get_svg(key,i)
    ext=pic.containerSize()
    if ext.width()<=0:raise ValueError('Bad vector '+key)
    h=w*ext.height()/ext.width()
    if c.quickReject(rect(x-w/2,y-h/2,w,h)):return
    with move(c,x-w/2,y-h/2,w/ext.width(),alpha=a,bounds=rect(x-w*.55,y-h*.55,w*1.1,h*1.1)):
        pic.render(c)
def lens(c,x,y,r=5,i=MUTED):
    circle(c,x-r*.15,y-r*.15,r,i,1,1.3)
    segment(c,x+r*.55,y+r*.55,x+r*1.18,y+r*1.18,i,1.35)
def sight(c,x,y,r=6,i=MUTED):
    lineart(c,[(x-r,y),(x-r*.36,y-r*1.24,x+r*.37,y-r*1.24,x+r,y),(x+r*.37,y+r*1.24,x-r*.36,y+r*1.24,x-r,y)],i,1.4)
    circle(c,x,y,r*.375,i,1,1.22)
def play(c,x,y,r,i=BLACK,a=1):
    lineart(c,[(x-r*.52,y-r*.78),(x-r*.48,y-r*.99,x-r*.22,y-r*.824),(x+r*.86,y-r*.14),(x+r*1.01,y,x+r*.86,y+r*.14),(x-r*.22,y+r*.824),(x-r*.48,y+r*.99,x-r*.52,y+r*.78)],i,0,a,True)

@cache(4)
def arrow_shape(hand):
    p=sk.Path()
    if hand:
        p.moveTo(-2.2,12.1).lineTo(-2.2,2.4).cubicTo(-2.2,-.85,2.55,-.89,2.55,2.34)
        p.lineTo(2.55,7.17).cubicTo(3.55,5.61,6.81,5.67,6.93,8.36)
        p.cubicTo(8.13,6.98,10.96,7.38,11.02,9.78)
        p.cubicTo(12.58,8.46,15,9.26,15,11.69)
        p.lineTo(15,17.1).cubicTo(15,19.36,13.43,21.42,13.3,23.95)
        p.lineTo(-.12,23.95).cubicTo(-.85,21.71,-2.36,20.06,-3.69,18.42)
        p.lineTo(-8.67,12.11).cubicTo(-10.49,9.9,-7.95,7.6,-5.75,9.17)
        p.lineTo(-2.2,12.1).close()
    else:
        p.moveTo(0.,0.).lineTo(.3,21.63).lineTo(5.58,16.56)
        p.lineTo(9.03,24.).lineTo(13.13,22.07).lineTo(9.72,14.86)
        p.lineTo(17.06,14.76).close()
    return p
def pointer(c,x,y,z=1,mode='arrow',a=1,press=0):
    if a<.005 or z<=0:return
    s=z*(1.-.132*press)
    if mode=='select':return crosshair(c,x,y,s*7.83,a)
    hand=mode=='hand'
    q=arrow_shape(hand)
    fill,outline=(WHITE,0x101010) if hand else (0x111111,WHITE)
    with move(c,x,y,s):
        c.save();c.translate(.3,2.)
        c.drawPath(q,pen(0x020303,.38*a,1.7,1.65))
        c.restore()
        c.drawPath(q,pen(outline,a,2.94 if hand else 2.45))
        c.drawPath(q,pen(fill,a))
        if hand:
            for j in (2.55,6.91,11.05):
                h=7.+(j-2.55)*.34
                segment(c,j,h,j,h+3.74,outline,1.15,a)
