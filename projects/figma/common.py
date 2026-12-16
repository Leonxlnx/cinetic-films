"""Court No. 1 · project geometry, timing and drawing primitives."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
# Frozen render parts live two levels below the local scratch directory.
PROJECT_ROOT=HERE.parents[2] if HERE.name=='frozen-source' else HERE
sys.path.insert(0,str(PROJECT_ROOT.parent))
import guard
guard.gentle()
from ink import *
ROOT=PROJECT_ROOT
import cv2 as cv
cv.setNumThreads(2)
import zipfile
import os

S=ROOT/'scratch'
D=ROOT/'private'
S.mkdir(exist_ok=True)
B=60/128
FPS=60
LENGTH=96*B
CHALK=0xFFFAED
LEMON=0xD6FA3A
COURT=0x1234D4
CLAY=0xFF5836
SEL=0x0799FF
PAPER=0xF5F5F5
TEXT=0x1E1E1E
SUB=0x767676
RULE=0xE6E6E6

def bez(p,a,b):
    v=1-p
    return 3*v*v*p*a+3*v*p*p*b+p*p*p

def timing(x,ax,ay,bx,by):
    if x<=0:return 0.
    if x>=1:return 1.
    left=0.;right=1.
    for _ in range(24):
        p=(left+right)*.5
        if bez(p,ax,bx)<x:left=p
        else:right=p
    return bez((left+right)*.5,ay,by)

def out(t,a,b):return timing(step(t,a,b),0,0,.58,1)
def glide(t,a,b):return timing(step(t,a,b),.76,.02,.22,1)

def stamp(c,s,x,y,w,h,ink=CHALK,ls=-.01,shear=0.,face='Anton',o=1.,stroke=0.):
    if not s or w<=0 or h<=0 or o<=0:return
    q,_,_=shape(s,face,ls)
    r=q.computeTightBounds()
    sx=w/r.width();sy=h/r.height()
    xf(c,x+shear*h,y)
    c.skew(-shear,0.)
    c.scale(sx,sy);c.translate(-r.left(),-r.top())
    c.drawPath(q,paint(ink,o,stroke/sy));c.restore()

def gradient(c,x,y,w,h,stops,xy1,xy2):
    colors=[(color(i,o) if isinstance(item,tuple) else color(item)) for item in stops for i,o in [(item if isinstance(item,tuple) else (item,1))]]
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeLinear([xy1,xy2],colors))
    c.drawRect(rect(x,y,w,h),p)

def oval(c,x,y,rx,ry,i=K,o=1.,ang=0.,level=None):
    if rx<=0 or ry<=0 or o<.002:return
    xf(c,x,y,rx,ang,ry)
    stops=level or [(0,1),(.26,.86),(.51,.56),(.79,.12),(1,0)]
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeRadial((0,0),1,[color(i,o*a) for t,a in stops],[t for t,a in stops]))
    c.drawRect(rect(-1,-1,2,2),p)
    c.restore()

@lru_cache(None)
def identity(asset):
    archive=zipfile.ZipFile(D/'brand.zip')
    raw=archive.read('Figma Brand Assets/'+asset+'.svg')
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw))

def lockup(c,x,y,w):
    # The source document includes internal safe margins. Width is its visible ink.
    xf(c,x,y,w/640.)
    c.translate(-512,-320)
    identity('Figma Lockup/Figma Lockup').render(c)
    c.restore()

@lru_cache(1)
def textures():
    """Tileable, stationary material maps. Each channel has a separate role."""
    rng=np.random.default_rng(77)
    n=1024
    def normal(m):
        return rng.standard_normal((m,m),dtype=np.float32)
    def norm(a):return (a-a.mean())/max(a.std(),.01)
    def blur(a,s):
        w=int(4*s+3)
        return cv.GaussianBlur(np.pad(a,w,mode='wrap'),(0,0),s)[w:-w,w:-w]
    def power(m=1):
        a=normal(n//m)
        if m==1:return a
        return cv.resize(np.pad(a,1,mode='wrap'),((a.shape[0]+2)*m,)*2,interpolation=cv.INTER_CUBIC)[m:-m,m:-m]
    sand=normal(n)
    clump=norm(blur(sand,.63))*.72+normal(n)*.42+power(4)*.30+power(8)*.21+power(32)*.15
    bed=norm(clump*.5+power(16)*.3+power(64)*.18+normal(n)*.1)
    # Cotton directly below the loose strands. Warp short anisotropic
    # streaks by the swirl of combed nap to break up directional repetition.
    a=normal(n);b=normal(n)
    q=norm(.47*norm(blur(a,.63))+.25*norm(blur(a,2.4))+.67*b)
    y,x=np.mgrid[0:n,0:n].astype('f')
    angle=power(64)*3.+power(16)*.9+power(4)*.7
    brush=np.zeros_like(q)
    dx=np.cos(angle)
    dy=np.sin(angle)
    for k in range(-5,6):
        brush+=cv.remap(q,x+dx*k*.61,y+dy*k*.61,cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)*(1-abs(k)/7)
    felt=norm(norm(brush)*.65+norm(clump)*.38+q*.5)
    grain=norm(clump+power(2)*.22+power(128)*.10)
    r=np.stack([felt,grain,norm(sand),bed],axis=-1)
    return np.clip(128+r*43.,0,255).astype('uint8')

