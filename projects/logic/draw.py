"""Motion primitives and shaped native type for the Bell Street film."""
import sys
from pathlib import Path
from functools import lru_cache as memo
from math import *
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
import skia as sk
import uharfbuzz as hb
A=D/'assets'
CACHE=D/'cache'
OUT=D/'proof'
W=0xffffff
B=0x08090a
Y=0xffbc02
def sat(x):return min(1.,max(0.,x))
def u(t,a,b):return sat((t-a)/(b-a))
def pwr(t,a,b,n=2.2):
    k=u(t,a,b)
    return k**n/(k**n+(1-k)**n)
def lift(t,a,b,n=4.):return 1.-(1.-u(t,a,b))**n
def soft(t,a,b):
    k=u(t,a,b)
    return k*k*(3.-2*k)
def at(t,a,b,q):return a+(b-a)*t if not q else a*(b/a)**t
def between(a,b,k):return a+(b-a)*k
def blend(a,b,k):return tuple(x+(y-x)*k for x,y in zip(a,b))
def fade(t,on1,on2,off1,off2):return soft(t,on1,on2)*(1.-soft(t,off1,off2))
def pop(t,a,b,h=4.25):
    k=u(t,a,b)
    return 1-cos(k*h)*(1.-k)**3
def ink(i,a=1.):return int(i)|(round(sat(a)*255)<<24)
def channels(i):return (i>>16&255,i>>8&255,i&255)
def shade(a,b,k):
    x=sat(k)
    return sum(round(between(u,v,x))<<s for s,u,v in zip((16,8,0),channels(a),channels(b)))
@memo(128)
def filt(sd):return sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,sd)
def pen(i=W,a=1.,w=0.,blur=0.,shader=None):
    f=sk.Paint(AntiAlias=True,Color=ink(i,a))
    if w:
        f.setStyle(sk.Paint.kStroke_Style)
        f.setStrokeWidth(w)
        f.setStrokeCap(sk.Paint.kRound_Cap)
        f.setStrokeJoin(sk.Paint.kRound_Join)
    if blur>0:f.setMaskFilter(filt(round(blur,2)))
    if shader:f.setShader(shader)
    return f
def gr(x,y,z,v,lo,hi):
    return sk.GradientShader.MakeLinear([(x,y),(z,v)],[ink(lo),ink(hi)])
def stops(x,y,z,v,pairs):
    return sk.GradientShader.MakeLinear([(x,y),(z,v)],[ink(*p[1:]) for p in pairs],[p[0]for p in pairs])
def bloom(c,x,y,r,i,a=1.,shape=None):
    if a<=0 or r<.01:return
    q=shape or [(0,1),(.26,.65),(.67,.14),(1,0)]
    s=sk.GradientShader.MakeRadial((x,y),r,[ink(i,a*k) for j,k in q],[j for j,k in q])
    c.drawCircle(x,y,r,pen(shader=s))
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(c,x,y,w,h,r=0,i=B,a=1.,sw=0.,blur=0.,s=None):
    if a<=.001 or w<=0 or h<=0:return
    d=rect(x,y,w,h)
    f=pen(i,a,sw,blur,s)
    if r:c.drawRoundRect(d,r,r,f)
    else:c.drawRect(d,f)
def disc(c,x,y,r,i=W,a=1.,w=0.,blur=0.,s=None):
    if a>0 and r>0:c.drawCircle(x,y,r,pen(i,a,w,blur,s))
def oval(c,x,y,rx,ry,i=W,a=1.,w=0.,blur=0.,s=None):
    if a>0 and rx>0 and ry>0:c.drawOval(rect(x-rx,y-ry,rx*2,ry*2),pen(i,a,w,blur,s))
def arc(c,x,y,r,start,sweep,w,i=W,a=1.):
    if a>0 and sweep:c.drawArc(rect(x-r,y-r,2*r,2*r),start,sweep,False,pen(i,a,w))
def line(c,x,y,z,v,w=1.,i=W,a=1.):
    if a>0:c.drawLine(x,y,z,v,pen(i,a,w))
def path(c,p,w=0.,i=W,a=1.,close=False,s=None):
    if a<=0:return
    f=sk.Path().moveTo(*p[0])
    for q in p[1:]:
        if len(q)==2:f.lineTo(*q)
        elif len(q)==4:f.quadTo(*q)
        else:f.cubicTo(*q)
    if close:f.close()
    c.drawPath(f,pen(i,a,w,0,s))
    return f
def mask(c,x,y,w,h,r=0):
    if r:c.clipRRect(sk.RRect.MakeRectXY(rect(x,y,w,h),r,r),doAntiAlias=True)
    else:c.clipRect(rect(x,y,w,h),doAntiAlias=True)
def loc(c,x,y,z=1.,turn=0.,zy=None):
    c.save();c.translate(x,y)
    if turn:c.rotate(turn)
    if z!=1 or zy is not None:c.scale(z,z if zy is None else zy)
def aim(c,x,y,z=1.,cx=960.,cy=540.,turn=0.):
    loc(c,cx,cy,z,turn);c.translate(-x,-y)
def opacity(c,a):c.save() if a>=.999 else c.saveLayerAlpha(None,round(sat(a)*255))
def pose(v,w,e):return tuple(a*(b/a)**e if j==2 else between(a,b,e) for j,(a,b)in enumerate(zip(v,w)))
@memo(None)
def fontkey(weight):
    fn=CACHE/f'F{weight}.ttf'
    tf=sk.Typeface.MakeFromFile(str(fn))
    if not tf:raise RuntimeError(fn)
    em=tf.getUnitsPerEm()
    return sk.Font(tf,em),em,hb.Font(hb.Face(fn.read_bytes()))
@memo(2500)
def shape(words,weight,tracking,num):
    font,em,face=fontkey(weight)
    b=hb.Buffer();b.add_str(words);b.guess_segment_properties()
    hb.shape(face,b,{'kern':True,'liga':True,'tnum':num})
    x=0;q=sk.Path()
    if any(not gl.codepoint for gl in b.glyph_infos):raise ValueError(f'Unsupported glyph in {words!r}')
    outlines=font.getPaths([g.codepoint for g in b.glyph_infos])
    for pos,p in zip(b.glyph_positions,outlines):
        if p is not None:q.addPath(p,x+pos.x_offset,-pos.y_offset)
        x+=pos.x_advance+tracking*em
    return q,em,(x/em)-tracking
def chevron(c,x,y,r=3,rot=0,w=1.35,i=W,a=1.):
    loc(c,x,y,r,rot)
    path(c,[(-.5,-1),(.5,0),(-.5,1)],w/r,i,a)
    c.restore()
def render_image(func,w=1920,h=1080):
    surface=sk.Surface(w,h)
    c=surface.getCanvas()
    c.clear(ink(B))
    c.scale(w/1920,h/1080)
    func(c)
    return surface.makeImageSnapshot()
def show(func,name,w=1920):
    im=render_image(func,w,w*9//16)
    im.save(str(OUT/name),sk.kPNG,99)
