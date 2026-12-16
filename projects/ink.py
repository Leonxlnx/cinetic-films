"""Shape type and draw controlled layers in a 1920 × 1080 gate."""
from pathlib import Path
from math import *
from functools import lru_cache
import numpy as np
import skia as sk
import uharfbuzz as hb

ROOT=Path(__file__).resolve().parent
A=ROOT/'assets'
W=0xffffff
K=0x101012


def clip(a):return min(1.,max(0.,a))
def step(t,a,b):return clip((t-a)/(b-a))
def mix(a,b,x):return a+(b-a)*x
def zoom(a,b,x):return a*(b/a)**x
def pulse(t,center,r):return exp(-((t-center)/r)**2)
def ramp(t,a,b):
    v=step(t,a,b)
    return v*v*(3.-2.*v)
def ease(t,a,b,k=2.2):
    v=step(t,a,b)
    return v**k/(v**k+(1-v)**k)
def arrival(t,a,b,k=4):return 1.-(1.-step(t,a,b))**k
def spring(t,a,b,omega=5.45):
    p=step(t,a,b)
    return 1.-(1.-p)**3*cos(omega*p)
def curve(t,a,b,handle1=.2,handle2=.8):
    p=step(t,a,b)
    return p*(3*(1-p)*(1-p)*handle1+3*p*(1-p)*handle2+p*p)
def rgb(i):return (i>>16&255,i>>8&255,i&255)
def tint(a,b,x):return sum(round(mix(k,l,clip(x)))<<(16-j*8) for j,(k,l) in enumerate(zip(rgb(a),rgb(b))))
def color(i,o=1.):return int(i)|(round(clip(o)*255)<<24)
def paint(i=K,o=1.,stroke=0.,blur=0.):
    p=sk.Paint(AntiAlias=True,Color=color(i,o))
    if stroke:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    if blur>0:
        p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    return p
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(c,x,y,w,h,r=0.,i=K,o=1.,stroke=0.,blur=0.):
    if o>0 and w>0 and h>0:c.drawRoundRect(rect(x,y,w,h),r,r,paint(i,o,stroke,blur))
def box(c,x,y,w,h,r=0):
    c.clipRRect(sk.RRect.MakeRectXY(rect(x,y,w,h),r,r),doAntiAlias=True)
def disk(c,x,y,r,i=K,o=1.,stroke=0.,blur=0.):
    if o>0 and r>0:c.drawCircle(x,y,r,paint(i,o,stroke,blur))
def line(c,x,y,X,Y,w=2.,i=K,o=1.):
    if o>0:c.drawLine(x,y,X,Y,paint(i,o,w))
def path(c,pts,w=0.,i=K,o=1.,closed=False):
    p=sk.Path().moveTo(*pts[0])
    for q in pts[1:]:
        if len(q)==2:p.lineTo(*q)
        elif len(q)==4:p.quadTo(*q)
        else:p.cubicTo(*q)
    if closed:p.close()
    if o>0:c.drawPath(p,paint(i,o,w))
    return p
def xf(c,x=0.,y=0.,s=1.,angle=0.,sy=None):
    c.save()
    c.translate(x,y)
    if angle:c.rotate(angle)
    c.scale(s,s if sy is None else sy)
def frame(c,x,y,z,anchor=(960,540),angle=0.):
    xf(c,x,y,z,angle);c.translate(-anchor[0],-anchor[1])
def layer(c,o):
    if o>=.999:c.save()
    else:c.saveLayerAlpha(None,round(255*clip(o)))
@lru_cache(None)
def face(k):
    fn=A/(k+'.ttf')
    tf=sk.Typeface.MakeFromFile(str(fn))
    if not tf:raise ValueError(fn)
    em=tf.getUnitsPerEm()
    return hb.Font(hb.Face(fn.read_bytes())),sk.Font(tf,em),em
@lru_cache(1400)
def shape(s,k,ls):
    font,f,m=face(k)
    buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True,'liga':True})
    glyphs=f.getPaths([a.codepoint for a in buf.glyph_infos])
    outline=sk.Path();x=0
    for g,pos in zip(glyphs,buf.glyph_positions):
        if g is not None:outline.addPath(g,x+pos.x_offset,-pos.y_offset)
        x+=pos.x_advance+ls*m
    return outline,max(0.,x/m-ls),m
def width(s,z,k='Display',ls=-.02):
    return shape(s,k,ls)[1]*z if s else 0
def txt(c,s,x,y,z,i=K,k='Display',ls=-.02,align=.5,o=1.,angle=0.,base=.349,stroke=0.):
    if not s or o<.002 or z<=0:return
    q,w,m=shape(s,k,ls)
    xf(c,x,y,z/m,angle)
    c.translate(-m*w*align,m*base)
    c.drawPath(q,paint(i,o,stroke*m/z))
    c.restore()
def words(c,s,x,y,z,t,start,d=.8,k='Display',ls=-.025,color=W,lag=.105,stop=500,align=.5):
    x-=width(s,z,k,ls)*align
    for j,w in enumerate(s.split(' ')):
        a=start+lag*j
        u=arrival(t,a,a+d);end=ramp(t,stop+.04*j,stop+.58+.04*j)
        if u>0 and end<1:
            c.save()
            c.clipRect(rect(-10000,y-z*.7,20000,z*1.41))
            txt(c,w,x,y+(1.-u-end)*1.31*z,z,color,k,ls,0.)
            c.restore()
        x+=width(w+' ',z,k,ls)+ls*z
@lru_cache(8)
def img(name):
    return sk.Image.open(str(A/name))
def blit(c,name,x,y,w,h=None,o=1.,crop=None):
    im=img(name) if isinstance(name,str) else name
    s=crop or rect(0,0,im.width(),im.height())
    dest=rect(x,y,w,h if h is not None else w*s.height()/s.width())
    if not c.quickReject(dest):
        c.drawImageRect(im,s,dest,sk.SamplingOptions(sk.FilterMode.kLinear),paint(W,o))
@lru_cache(12)
def symbol(name):
    raw=(A/(name+'.svg')).read_bytes()
    pic=sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw))
    size=pic.containerSize()
    return pic,size.width(),size.height()
def svg(c,name,x,y,w,angle=0.):
    pic,a,b=symbol(name)
    xf(c,x,y,w/a,angle);c.translate(-a*.5,-b*.5)
    pic.render(c);c.restore()
def pointer(c,x,y,s=1.,angle=-12.,fill=K,o=1.):
    if s<.01 or o<.01:return
    xf(c,x,y,s,angle)
    q=sk.Path().moveTo(-1,-1).quadTo(0,-3,3,0).lineTo(42,36).quadTo(44,40,40,40).lineTo(25,41).lineTo(32,59).quadTo(32,60,30,61).lineTo(22,65).lineTo(13,46).lineTo(1,57).quadTo(-2,59,-2,56).close()
    c.save();c.translate(0,5);c.drawPath(q,paint(0x040411,.24*o,6,3.8));c.restore()
    c.drawPath(q,paint(W,o,6.1));c.drawPath(q,paint(fill,o))
    c.restore()
def mat(x=0,y=0,z=0):
    a,b,d=map(radians,(x,y,z))
    X=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
    Y=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
    Z=np.array([[cos(d),-sin(d),0],[sin(d),cos(d),0],[0,0,1]])
    return Z@Y@X

