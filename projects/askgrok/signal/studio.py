"""Signal • private pipeline for the Grok Bot motion study. All timing is 60 Hz."""
import os,sys,math,re,time,json,hashlib,struct
from pathlib import Path
from functools import lru_cache as memo
from contextlib import contextmanager
from math import cos,sin,pi,exp,sqrt,floor
P=Path(__file__).parent.resolve()
Q=P.parent
D=P/'design'
A=P/'source'
R=Q/'references'
B=Q/'product'
ROOT=Q.parents[1]
J=Q.parent
sys.path[:0]=[str(J),str(ROOT/'cinetic-studio/scripts')]
import guard
guard.gentle()
import skia as sk
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import cv2 as cv
cv.setNumThreads(1)
import lettering
from fontTools.svgLib.path import parse_path

W,H=1920,1080
HW,HH=960,540
BLACK=0x07090C
PAPER=0xF5FAFD
PEARL=0xDCEEF3
TEAL=0x54B9A6
COLD=0x90CBFF
GLINT=0xADFDEE
LATO=Q/'fonts'/'Lato-Regular.ttf'
LATOB=Q/'fonts'/'Lato-Bold.ttf'
GEIST=J/'grok'/'assets'/'geist.ttf'
ONEST=J/'grok'/'assets'/'onest.ttf'
INTER=J/'cursor'/'assets'/'inter.ttf'
FONT=INTER
PORTRAITS='Eli Maya Ari Ben Dev Tess Ava Leo Kai Liv Finn Nina Noel Jo Bea Sam'.split()

def clamp(v):return 0. if v<0 else 1. if v>1 else v
def mix(a,b,u):return a+(b-a)*u
def limit(t,a,b):return clamp((t-a)/(b-a))
def ss(t,a,b):
    v=limit(t,a,b)
    return v*v*(3-2*v)
def ramp(t,a,b,c,d):return ss(t,a,b)*(1-ss(t,c,d))
def edge(t,a,b,p=2.2):
    v=limit(t,a,b)
    return v**p/(v**p+(1-v)**p)
def out(t,a,b,p=3):return 1-(1-limit(t,a,b))**p
def into(t,a,b,p=3):return limit(t,a,b)**p
def bell(t,c,s):return exp(-.5*((t-c)/s)**2)
def rgb(i):return (i>>16&255,i>>8&255,i&255)
def tint(a,b,u):return sum(round(mix(x,y,clamp(u)))<<(16-8*j) for j,(x,y) in enumerate(zip(rgb(a),rgb(b))))
def color(i,o=1):return (int(i)&0xffffff)|int(255*clamp(o)+.5)<<24
def ink(i,o=1,stroke=0,blur=0,blend=None):
    if isinstance(i,sk.Shader): q=sk.Paint(Shader=i,AntiAlias=True,Color=color(0,o))
    else:q=sk.Paint(AntiAlias=True,Color=color(i,o))
    if stroke:
        q.setStyle(sk.Paint.kStroke_Style)
        q.setStrokeWidth(stroke)
        q.setStrokeCap(sk.Paint.kRound_Cap)
        q.setStrokeJoin(sk.Paint.kRound_Join)
    if blur>.24:q.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    if blend:q.setBlendMode(blend)
    return q
@contextmanager
def save(c):
    n=c.save()
    try:yield c
    finally:c.restoreToCount(n)

def xy(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rect(x,y,w,h):return xy(x-w/2,y-h/2,w,h)
def paint(c,x,y,w,h,r,i,o=1,stroke=0,blur=0):
    c.drawRoundRect(xy(x,y,w,h),r,r,ink(i,o,stroke,blur))
def screen(w,h):
    return sk.Surface(w,h)
def pix(im):
    return im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def plate(draw,w=1920,h=1080,transparent=False):
    a=screen(w,h)
    c=a.getCanvas()
    c.clear(0 if transparent else color(BLACK))
    c.scale(w/1920,h/1080)
    draw(c)
    return a.makeImageSnapshot()
def img(im):
    if isinstance(im,Image.Image):return im.convert('RGB')
    if isinstance(im,sk.Image):im=pix(im)
    return Image.fromarray(im).convert('RGB')
def raster(draw,w=1920,h=1080):return img(plate(draw,w,h))
def sheet(items,path,cols=4,w=416,h=234):
    board=Image.new('RGB',(cols*w,math.ceil(len(items)/cols)*(h+18)),(31,35,39))
    draw=ImageDraw.Draw(board)
    label=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for j,(fn,s) in enumerate(items):
        a,b=j%cols*w,j//cols*(h+18)
        im=img(fn())
        board.paste(im.resize((w,h),Image.Resampling.LANCZOS),(a,b))
        draw.text((a+3,b+h+2),s,fill='#D4D9DD',font=label)
    board.save(path,quality=95,subsampling=0)
@memo(128)
def source(path):
    im=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(path)))
    assert im is not None, path
    return im
def facewho(i):
    if isinstance(i,str):i=PORTRAITS.index(i)
    p=source(A/'people.png')
    s=p.width()/4
    return p,xy(s*(i%4)+6,s*(i//4)+6,s-12,s-12)

@memo(1024)
def line(s,w=475,k=-.038,f=FONT):
    a={'wght':w,'opsz':32.} if f==INTER else {'wght':w} if f in (ONEST,GEIST) else {}
    return lettering.shape(f,s,tracking=k,axes=a)
def place(s,x,y,size,w=475,k=-.038,f=FONT,align=.5,center=True):
    return line(s,w,k,f).place(size,x,y,align=align,center_ink=center)
def write(c,s,x,y,size,w=475,k=-.038,f=FONT,i=PAPER,o=1,align=.5,center=True,blur=0):
    if o<=0:return None
    t=place(s,x,y,size,w,k,f,align,center)
    c.drawPath(t.path,ink(i,o,blur=blur))
    return t

class Pen:
    def __init__(self):self.path=sk.Path()
    def moveTo(self,p):self.path.moveTo(*p)
    def lineTo(self,p):self.path.lineTo(*p)
    def curveTo(self,p,r,q):self.path.cubicTo(*p,*r,*q)
    def qCurveTo(self,p,q):self.path.quadTo(*p,*q)
    def closePath(self):self.path.close()
    def endPath(self):pass
@memo(32)
def svgpath(src):
    pen=Pen();parse_path(src,pen)
    return pen.path
@memo(36)
def profile(path):
    s=(B/f'profile-{path}.svg').read_text('utf8')
    return tuple(re.findall(r' d="([^"]+)',s)),int(re.search(r'fill="#([A-Fa-f0-9]{6})',s)[1],16),float(re.search(r'scale\(([^)]+)',s)[1])

CENTER=114.2705
@memo(1)
def logo():
    # The round Grok Bot graphic. Same three contours as the product's black mark.
    a=sk.Path()
    for path in profile('00')[0]:a.addPath(svgpath(path))
    a.setFillType(sk.PathFillType.kEvenOdd)
    m=sk.Matrix()
    m.setTranslate(-CENTER,-CENTER)
    m.postScale(400/(CENTER*2),400/(CENTER*2))
    m.postTranslate(256,256);a.transform(m)
    return a

def sdf(mask,span,soften=0):
    k=(mask>=128).astype('uint8')
    dx=cv.distanceTransform(1-k,cv.DIST_L2,cv.DIST_MASK_PRECISE)
    dy=cv.distanceTransform(k,cv.DIST_L2,cv.DIST_MASK_PRECISE)
    d=dx-dy
    # Subpixel edge correction using the fractional area of actual vector outlines.
    e=np.where(d>0,-.5,.5).astype(np.float32)
    d+=e
    edge=(mask>0)&(mask<255)
    d[edge]=.5-mask[edge]/255.
    if soften>0:d=cv.GaussianBlur(d,(0,0),soften)
    return d/span
def pack_dist(d):
    u=np.round(np.clip(.5+d*.5,0,1)*65535).astype(np.uint16)
    return np.stack((u>>8,u&255),-1).astype(np.uint8)
def distance_field(draw,res=1536,span=1.,sample=2):
    w=res*sample
    sf=sk.Surface(w,w)
    c=sf.getCanvas();c.clear(0)
    c.scale(w,w);draw(c)
    m=pix(sf.makeImageSnapshot())[:,:,3]
    del sf,c
    d=sdf(m,w/span,1.35)
    return pack_dist(cv.resize(d,(res,res),interpolation=cv.INTER_AREA))
def ink_distance(res=1536):
    """Distance from the original three paths, with inner and outer normals."""
    from fontTools.pens.recordingPen import RecordingPen
    from scipy.spatial import cKDTree
    segments=[]
    orientation=[]
    for layer,path in enumerate(profile('00')[0]):
        p=RecordingPen();parse_path(path,p)
        for tag,k in p.value:
            if tag=='moveTo':a=np.array(k[0]);first=a;continue
            if tag=='closePath':
                if np.allclose(a,first):continue
                k=[first];tag='lineTo'
            b=np.array(k[-1])
            pts=np.array([a,*k])
            length=np.linalg.norm(np.diff(pts,axis=0),axis=-1).sum()
            n=max(1,int(math.ceil(length*5)))
            u=np.arange(n)[:,None]/n
            if tag=='curveTo':
                e=(1-u)**3*a+3*u*(1-u)**2*k[0]+3*u*u*(1-u)*k[1]+u**3*b
            elif tag=='lineTo':e=a+(b-a)*u
            else:raise ValueError((tag,k))
            segments.append((e-CENTER)*(400/512/(CENTER*2))+.5)
            orientation.append(np.full(n,1. if layer==0 else -1.))
            a=b
    pts=np.concatenate(segments)
    more=np.roll(pts,-1,0)
    # close the only jumps between separate shapes
    gaps=np.flatnonzero(np.linalg.norm(more-pts,axis=1)>.001)
    for i,prev in zip(gaps,np.roll(gaps,1)):more[i]=pts[(prev+1)%len(pts)]
    tangent=more-pts
    # The outline coordinate system runs downwards.
    norm=np.stack([tangent[:,1],-tangent[:,0]],-1)
    norm/=np.linalg.norm(norm,axis=1,keepdims=True)+1e-14
    norm*=np.concatenate(orientation)[:,None]
    mid=pts+tangent*.5
    geom=cKDTree(mid)
    sf=sk.Surface(res,res)
    c=sf.getCanvas();c.clear(0);c.scale(res,res);shape_draw(c)
    mask=pix(sf.makeImageSnapshot())[:,:,3]
    far=sdf(mask,res,1.3)
    result=np.zeros((res,res,4),dtype='uint8')
    result[:,:,:2]=pack_dist(np.clip(far*4.,-1.,1.))
    for y0 in range(0,res,96):
        y,x=np.nonzero(np.abs(far[y0:y0+96])<.021)
        if len(y)==0:continue
        y+=y0
        q=(np.stack((x,y),axis=1)+.5)/res
        _,ids=geom.query(q,k=3,workers=1)
        v=q[:,None,:]-pts[ids]
        d=tangent[ids];a=np.sum(d*v,axis=2)/np.maximum(np.sum(d*d,axis=2),1e-19)
        dv=v-np.clip(a,0,1)[:,:,None]*d
        r=np.linalg.norm(dv,axis=2)
        i=np.argmin(r,axis=1);j=np.arange(len(y))
        dist=r[j,i]
        direction=dv[j,i]/np.maximum(.0000001,dist[:,None])
        normal=norm[ids[j,i]]
        expected=np.where(mask[y,x]>=128,-1.,1.)
        orientation=np.sign((direction*normal).sum(axis=1))
        sign=orientation*np.where((orientation*expected).mean()>0,1.,-1.)
        sign=np.where(dist<.9/res,sign,expected)
        result[y,x,:2]=pack_dist(dist*sign*4.)
        N=direction*sign[:,None]
        result[y,x,2:]=np.clip(np.round(127.5+127.5*N),0,255).astype('uint8')
    # Antique lines of the official vector eye paths stay literal for the lock-up.
    # Roll the side-wall polish across joints so its reflections remain continuous.
    a=9
    for channel in (2,3):
        vec=result[:,:,channel].astype(np.float32)/127.5-1
        zone=(np.abs(far)<.018).astype(np.float32)
        scale=cv.GaussianBlur(zone,(0,0),a)
        smooth=cv.GaussianBlur(vec*zone,(0,0),a)/np.maximum(scale,.00001)
        mask=(np.abs(far)<.009)
        vec[mask]=smooth[mask]*.992+.008*vec[mask]
        result[:,:,channel]=np.clip(np.round(127.5*(vec+1)),0,255).astype('uint8')
    return result

def shape_draw(c):
    c.scale(1/512,1/512);c.drawPath(logo(),ink(0xffffff))
def at_draw(c):
    write(c,'@',.5,.5,1.02,460,0,INTER)
def texture(file,data):
    name=A/(file+'.tex')
    z=np.ascontiguousarray(data,dtype=np.uint8)
    h,w,l=z.shape
    with name.open('wb') as f:
        f.write(struct.pack('<III',w,h,l));f.write(z.tobytes())
    print(file,w,h,l,'size',z.nbytes)
def build():
    print(guard.report(P))
    texture('crest',ink_distance())
    texture('mention',distance_field(at_draw,1024))
    rng=np.random.default_rng(1520)
    texture('salt',rng.integers(0,256,(256,256,4),dtype=np.uint8))
    def mask(c):
        c.scale(2,2)
        c.drawPath(logo(),ink(0xffffff))
    a=plate(mask,960,540,True)
    print(logo().computeTightBounds(),place('@',.5,.5,1.02,460,0,INTER).ink)
    print(guard.report(P))

if __name__=='__main__':build()
