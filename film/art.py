"""Shared optical type, paths and easing. All drawing coordinates in the 1920 × 1080 gate."""
from pathlib import Path
import skia as sk, uharfbuzz as hb
from math import *
from functools import lru_cache
import random
A=Path(__file__).parent/'assets'
W=0xffffff; INK=0x111216; GREY=0x62656b; BLUE=0x1265ef; PALE=0xeff5ff
def clip(x,a=0,b=1):return min(b,max(a,x))
def u(t,a,b):return clip((t-a)/(b-a))
def mix(a,b,x):return a+(b-a)*x
def expmix(a,b,x):return a*(b/a)**x
def smooth(t,a,b):
 p=u(t,a,b);return p*p*(3-2*p)
def e(t,a,b,k=2.7):
 p=u(t,a,b)
 return p**k/(p**k+(1-p)**k)
def out(t,a,b):
 p=u(t,a,b);return 1-(1-p)**4
def rubber(t,a,b):
 p=u(t,a,b);return 1-(1-p)**3*cos(6*p)
def bell(t,t0,r):return exp(-((t-t0)/r)**2)
def rgb(i):return (i>>16&255,i>>8&255,i&255)
def tint(a,b,p):
 return sum(round(mix(x,y,clip(p)))<<(16-8*i) for i,(x,y) in enumerate(zip(rgb(a),rgb(b))))
def color(i,o=1):return i|round(clip(o)*255)<<24
def paint(i=INK,o=1,blur=0,stroke=0):
 p=sk.Paint(AntiAlias=True,Color=color(i,o))
 if stroke:
    p.setStyle(sk.Paint.kStroke_Style);p.setStrokeWidth(stroke)
    p.setStrokeCap(sk.Paint.kRound_Cap);p.setStrokeJoin(sk.Paint.kRound_Join)
 if blur>.01:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
 return p
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(c,x,y,w,h,r=0,i=INK,o=1,blur=0,stroke=0):
 if o>0 and w>0 and h>0:c.drawRoundRect(rect(x,y,w,h),r,r,paint(i,o,blur,stroke))
def clipbox(c,x,y,w,h,r=0):c.clipRRect(sk.RRect.MakeRectXY(rect(x,y,w,h),r,r),doAntiAlias=True)
def disk(c,x,y,r,i=INK,o=1,blur=0,stroke=0):
 if r>0 and o>0:c.drawCircle(x,y,r,paint(i,o,blur,stroke))
def line(c,x,y,x1,y1,w=2,i=INK,o=1):
 if o>0:c.drawLine(x,y,x1,y1,paint(i,o,0,w))
def path(c,pts,w=2,i=INK,o=1,closed=False):
 p=sk.Path().moveTo(*pts[0])
 for a in pts[1:]:
    if len(a)==2:p.lineTo(*a)
    elif len(a)==4:p.quadTo(*a)
    else:p.cubicTo(*a)
 if closed:p.close()
 c.drawPath(p,paint(i,o,stroke=w))
 return p
def xf(c,x=0,y=0,s=1,angle=0):
 c.save();c.translate(x,y)
 if angle:c.rotate(angle)
 c.scale(s,s)
def layer(c,o):
 if o>=.999:c.save()
 else:c.saveLayerAlpha(None,int(255*clip(o)))
@lru_cache(8)
def cast(w,h,r):
 buf=sk.Surface(w+288,h+288)
 under=buf.getCanvas();under.clear(0);under.translate(144,144)
 rr(under,-2,26,w+4,h+5,r,0x243553,.095,38)
 rr(under,0,8,w,h+1,r,0x1e2c42,.062,12)
 rr(under,0,2,w,h,r,0x29354a,.045,3)
 return buf.makeImageSnapshot()
def soft(c,x,y,w,h,r,o=1):
 # Blur in object space. Sample the soft penumbra as a continuous texture at any focal length.
 if w==1320 or w==603:im=cast(int(w),int(h),int(r))
 else:im=cast(1354,394,38)
 sx=w/(im.width()-288);sy=h/(im.height()-288)
 c.drawImageRect(im,rect(x-144*sx,y-144*sy,w+288*sx,h+288*sy),sk.SamplingOptions(sk.FilterMode.kLinear),paint(W,o))
@lru_cache(None)
def face(k):
 fn=(Path('C:/Windows/Fonts/consola.ttf') if k=='Mono' else A/(k+'.ttf'));tf=sk.Typeface.MakeFromFile(str(fn))
 return hb.Font(hb.Face(fn.read_bytes())),sk.Font(tf,tf.getUnitsPerEm()),tf.getUnitsPerEm()
@lru_cache(1024)
def shape(s,k='Medium',ls=0):
 h,f,m=face(k)
 b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(h,b,{'kern':True,'liga':True})
 pieces=f.getPaths([v.codepoint for v in b.glyph_infos])
 q=sk.Path();x=0
 for path,pos in zip(pieces,b.glyph_positions):
    if path is not None:q.addPath(path,x+pos.x_offset,-pos.y_offset)
    x+=pos.x_advance+ls*m
 return q,max(0,(x-ls*m)/m),m
def width(s,z,k='Medium',ls=0):return shape(s,k,ls)[1]*z if s else 0
def txt(c,s,x,y,z,i=INK,k='Medium',ls=0,align=.5,o=1,base=.347):
 if not s or o<.001 or z<=0:return
 q,w,m=shape(s,k,ls)
 xf(c,x-z*w*align,y+z*base,z/m)
 c.drawPath(q,paint(i,o));c.restore()
def rise(c,s,x,y,z,t,start,dur=.85,i=INK,k='Medium',ls=-.038,delay=.14,leave=200,align=.5):
 # Maintain shaping within a word. Reveal each word behind its own moving baseline.
 sx=x-width(s,z,k,ls)*align
 for j,word in enumerate(s.split(' ')):
    a=start+j*delay;v=out(t,a,a+dur)
    b=smooth(t,leave+j*.064,leave+.56+j*.064)
    if v>0 and b<1:
        c.save();c.clipRect(rect(-6000,y-z*.66,12000,z*1.35))
        txt(c,word,sx,y+z*(.99*(1-v)-b*1.43),z,i,k,ls,0)
        c.restore()
    sx+=width(word+' ',z,k,ls)+ls*z
logo=sk.Image.open(str(A/'codex.png'))
def mark(c,x,y,w):
 box=rect(x-w*.5,y-w*.5,w,w)
 if not c.quickReject(box):c.drawImageRect(logo,box,sk.SamplingOptions(sk.FilterMode.kLinear))
def pointer(c,x,y,s=1,o=1,angle=-12):
 if o<.002 or s<.001:return
 xf(c,x,y,s,angle)
 p=sk.Path().moveTo(-2,3).quadTo(-2,-3,3,1).lineTo(39,36).quadTo(44,41,37,41).lineTo(23,41).lineTo(30,57).quadTo(31,60,28,61).lineTo(21,64).quadTo(18,65,17,62).lineTo(10,46).lineTo(0,57).quadTo(-3,60,-3,53).close()
 c.save();c.translate(0,4);c.drawPath(p,paint(0x001333,.24*o,4.3,5));c.restore()
 c.drawPath(p,paint(W,o,0,6));c.drawPath(p,paint(0x0d0e10,o));c.restore()
def icon(c,name,x,y,size=32,i=GREY,o=1,sw=1.75):
 xf(c,x,y,size/24)
 def l(*a):line(c,*a,sw,i,o)
 def a(pts):path(c,pts,sw,i,o)
 def circ(x,y,r):disk(c,x,y,r,i,o,stroke=sw)
 if name=='plus':l(0,-8,0,8);l(-8,0,8,0)
 elif name=='mic':
    rr(c,-3.3,-10,6.6,13,3.3,i,o,stroke=sw)
    a([(-7,-.8),(-7,8.6,7,8.6,7,-.8)]);l(0,6.4,0,10)
 elif name=='up':l(0,8,0,-8);a([(-7,-1),(0,-8),(7,-1)])
 elif name=='down':a([(-5,-2),(0,3),(5,-2)])
 elif name=='right':a([(-2,-5),(3,0),(-2,5)])
 elif name=='folder':
    a([(-10,-5),(-10,-8,-7,-8),(-3,-8),(-1,-8,0,-6.8),(1.4,-5.3),(7,-5.3),(10,-5.3,10,-2.4),(10,5.6),(10,8,7.5,8),(-7.4,8),(-10,8,-10,5.4),(-10,-5)])
    l(-10,-2,9,-2)
 elif name=='branch':
    circ(-6,7,2.4);circ(6,-6,2.4);l(-6,4.5,-6,-9);a([(6,-3.5),(6,3,-6,0,-6,5)])
 elif name=='check':a([(-7,-.5),(-2,4.5),(7,-5)])
 elif name=='cross':l(-5,-5,5,5);l(-5,5,5,-5)
 elif name=='infinity':
    a([(0,0),(3.2,-4,4.1,-5.6,6.5,-5.6),(12.8,-5.6,12.8,5.6,6.5,5.6),(1,5.6,-1,-5.6,-6.5,-5.6),(-12.8,-5.6,-12.8,5.6,-6.5,5.6),(-4.1,5.6,-3.2,4,0,0)])
 elif name=='earth':
    circ(0,0,9.5);l(-9.5,0,9.5,0);a([(0,-9.5),(-5.4,-5,-5.4,5,0,9.5),(5.4,5,5.4,-5,0,-9.5)])
 elif name=='sun':
    circ(0,0,4.4)
    for j in range(8):
        c.rotate(45);l(0,-8,0,-10)
 elif name=='moon':a([(8.6,3.2),(-.4,7,-7,-2,-3,-9.3),(-13.5,-5.6,-9,10,1,9),(5.4,8.8,7.8,6,8.6,3.2)])
 elif name=='play':a([(-6,-8),(7,0),(-6,8),(-6,-8)])
 elif name=='clock':
    circ(0,0,9.5);a([(0,-5),(0,0),(4,2)])
 elif name=='terminal':
    rr(c,-10,-8,20,16,3,i,o,stroke=sw);a([(-5,-3),(-2,0),(-5,3)]);l(1,3,5,3)
 elif name=='external':a([(-6,6),(6,-6)]);a([(-3,-6),(6,-6),(6,3)])
 elif name=='rotate':
    a([(-8,0),(-8,-11,8,-11,8,0),(8,9,0,10,-5,6)]);a([(-10,-4),(-8,0),(-4,-2)])
 c.restore()
