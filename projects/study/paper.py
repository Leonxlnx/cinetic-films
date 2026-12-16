"""Graphic tools for Why five? Distances are in a 1920 by 1080 gate."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PROJECT=HERE if HERE.name!='sealed' else HERE.parents[2]
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
import ink
from ink import *
import cv2 as cv
cv.setNumThreads(1)
D=PROJECT/'private'
S=PROJECT/'scratch'
S.mkdir(exist_ok=True)
WHITE=0xFFFFFF
PAPER=0xF9F9F9
BLACK=0x0C0C0D
PITCH=0x020203
STUDY=0x0267D2
STEEL=0x919191
def sheet(w=960,h=None):
    if h is None:h=round(w*9/16)
    s=sk.Surface(w,h)
    c=s.getCanvas();c.scale(w/1920,w/1920)
    return s,c
def pixels(s):
    return s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType)[:,:,:3].copy()
def encode(path,pic,quality=97):
    p=[cv.IMWRITE_PNG_COMPRESSION,2] if Path(path).suffix=='.png' else [cv.IMWRITE_JPEG_QUALITY,quality]
    if not cv.imwrite(str(path),pic[:,:,::-1],p):raise IOError(path)
def polygon(points,path=None):
    q=sk.Path() if path is None else path
    q.moveTo(*points[0])
    for xy in points[1:]:
        if len(xy)==6:q.cubicTo(*xy)
        elif len(xy)==4:q.quadTo(*xy)
        else:q.lineTo(*xy)
    q.close()
    return q
@lru_cache(1200)
def textshape(s,k='Display',ls=-.024):
    face0,font,em=face(k)
    buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
    hb.shape(face0,buf,{'kern':True,'liga':False,'calt':False})
    ids=[v.codepoint for v in buf.glyph_infos]
    if 0 in ids:raise ValueError(f'No glyph for {s!r} in {k}.')
    q=sk.Path()
    x=0.
    for p,item in zip(font.getPaths(ids),buf.glyph_positions):
        if p is not None:q.addPath(p,x+item.x_offset,-item.y_offset)
        x+=item.x_advance+ls*em
    return q
def boxshape(q):
    r=q.computeTightBounds()
    return r.x(),r.y(),r.width(),r.height()
@lru_cache(40)
def in_context(string,index,k='Text'):
    # Inter raises arithmetic operators between lining numerals. Keep that
    # exact alternate after a mark leaves the rest of its text run.
    face0,font,em=face(k)
    buf=hb.Buffer();buf.add_str(string);buf.guess_segment_properties()
    hb.shape(face0,buf,{'kern':True,'liga':True})
    seq=[item.codepoint for item in buf.glyph_infos if item.cluster==index]
    if len(seq)!=1:raise ValueError((string,index,k))
    return font.getPath(seq[0])
def transform(q,x=0.,y=0.,sx=1.,sy=None):
    v=sk.Path(q)
    v.transform(sk.Matrix.MakeAll(sx,0,x,0,sx if sy is None else sy,y,0,0,1))
    return v
def fitted(s,x,y,w=None,h=None,k='Display',ls=-.024,ax=0.,ay=0.):
    q=s if isinstance(s,sk.Path) else textshape(s,k,ls)
    u,v,a,b=boxshape(q)
    if w is None:w=a*h/b
    if h is None:h=b*w/a
    return transform(q,x-u*w/a-ax*w,y-v*h/b-ay*h,w/a,h/b)
def text(c,s,x,y,h,color=BLACK,k='Display',ls=-.024,ax=0.,ay=0.,w=None,opacity=1.,outline=0.):
    q=fitted(s,x,y,w,h,k,ls,ax,ay)
    if c is not None and opacity>0:c.drawPath(q,paint(color,opacity,outline))
    return q
def gradient(points,colors,stops=None):
    g=sk.GradientShader.MakeLinear([sk.Point(*v) for v in points],[color(v) for v in colors],stops)
    return sk.Paint(AntiAlias=True,Shader=g)
def setclip(c,q):
    c.save();c.clipPath(q,doAntiAlias=True)
def stroke(q,i=BLACK,o=1.,width=1.):
    line=paint(i,o,width)
    line.setStrokeJoin(sk.Paint.kMiter_Join)
    line.setStrokeCap(sk.Paint.kButt_Cap)
    return line
def square(c,x,y,u,fill=BLACK,o=1.):
    c.drawRect(rect(x,y,u,u),paint(fill,o))
def line0(c,a,b,width,i=BLACK,o=1.):
    c.drawLine(*a,*b,stroke(None,i,o,width))
def translated(c,q,x,y,shade):
    c.save();c.translate(x,y)
    c.drawPath(q,shade)
    c.restore()
def norm(p):
    u,v=p;return sqrt(u*u+v*v)
def hermite(t,keyframes):
    """C1 travel. All shape and camera channels stop at local reversals."""
    if t<keyframes[0][0]:return tuple(keyframes[0][1:])
    if t>=keyframes[-1][0]:return tuple(keyframes[-1][1:])
    n=next(i for i,row in enumerate(keyframes) if row[0]>t)
    a,b=keyframes[n-1:n+1]
    lo=keyframes[max(0,n-2)]
    hi=keyframes[min(len(keyframes)-1,n+1)]
    delta=b[0]-a[0]
    u=(t-a[0])/delta
    def speed(left,right):
        return 2*left*right/(left+right) if left*right>0 else 0.
    def interp(p,x,y,q):
        s=(y-x)/delta
        left=speed((x-p)/max(1e-8,a[0]-lo[0]),s)
        right=speed(s,(q-y)/max(1e-8,hi[0]-b[0]))
        return mix(x,y,u*u*(3.-2.*u))+delta*u*(1-u)*((1-u)*left-u*right)
    return tuple(interp(*items) for items in zip(lo[1:],a[1:],b[1:],hi[1:]))
