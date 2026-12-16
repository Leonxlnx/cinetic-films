"""Scene resolver and shutter. One normalized coordinate space throughout.

The source of time is an integer 60 Hz position, never wall-clock time.
Each exposure renders its own intermediate geometry at the required times.
No image interpolation or previous frame participates in this calculation.
"""
from common import *
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
from sign import signed
from intro import intro
from source import first
from question import ask_height
from design import present
from conditional import volume
from keep import review
from ink import W,H,PAPER,sk,color,progress
from functools import lru_cache
from bisect import bisect_right
import shutter

LENGTH=2700
FPS=60
RATE=48000
HELD=2592

# The switch points are kept separate from hard edit points. A moving
# element may cross an internal boundary without changing its velocity.
PARTS=(0,296,903,1310,1846,2076,2376)
DRAW=(intro,first,ask_height,present,volume,review,signed)
CUTS=set((0,58,98,145,161,191,203,214,269,296,313,336,378,479,504,
    584,593,602,617,667,712,716,903,916,933,1020,1026,1062,1086,1091,1097,
    1112,1115,1124,1137,1138,1155,1224,1260,1310,1336,1440,1558,1559,1579,1629,
    1630,1637,1660,1665,1764,1831,1846,1857,1946,1952,1984,1999,
    2034,2048,2076,2136,2256,2279,2339,2376,2406,2418,2541,2592,2700))
# Native shutter widths in frames and ray count by passage. A short power
# sweep receives more temporal samples. A tiny pointer moving across held
# lettering keeps a very crisp edge. Zero-angle ranges are deliberate.
SECTIONS=(
 (0,.26,9),(14,.22,3),(25,0.,1),
 (37,.28,9),(68,.31,3),(79,0.,1),
 (98,.31,5),(106,.238,13),(130,.27,5),(137,0.,1),
 (145,.295,7),(168,.31,3),(191,.26,5),(213,.205,3),(236,0.,1),
 (263,.295,5),(272,.208,15),(294,.22,5),(333,.278,3),(350,.294,5),
 (376,.295,5),(414,.29,3),(435,.272,5),(468,.17,3),
 (477,.294,5),(485,.27,7),(507,.28,3),(540,.30,5),
 (564,.175,3),(580,.22,5),(617,.208,3),(653,0.,1),
 (666,.23,7),(701,.24,3),(711,0.,1),(716,.28,5),(734,.29,3),
 (769,.297,5),(828,.289,3),(872,.245,3),(887,0.,1),
 (902,.267,7),(922,.253,5),(934,.28,3),(982,0.,1),
 (1001,.285,5),(1013,.287,7),(1020,.246,3),(1034,.293,5),
 (1049,.21,3),(1074,0.,1),(1102,.25,5),(1137,.242,3),
 (1157,0.,1),(1260,.257,5),(1287,.29,5),(1301,.20,3),
 (1311,.272,5),(1343,.295,3),(1385,.265,5),(1412,.285,3),
 (1426,.274,5),(1458,.263,3),(1480,.246,5),(1504,.228,3),
 (1534,.26,5),(1566,.255,3),(1586,.27,5),(1614,.19,3),
 (1630,.29,5),(1657,.268,5),(1684,.259,3),(1717,0.,1),
 (1738,.265,5),(1763,.29,5),(1789,.207,3),(1792,0.,1),(1828,.194,3),
 (1830,.25,5),(1848,.242,7),(1869,.265,5),(1898,.21,3),
 (1925,.28,5),(1946,.261,5),(1984,.279,7),(1999,.28,5),
 (2015,.24,3),(2023,.302,5),(2034,.212,9),(2039,.235,5),
 (2048,.25,3),(2076,.233,3),(2087,.222,5),(2104,.231,5),
 (2111,.22,13),(2126,.236,5),(2136,.245,5),(2168,.265,3),
 (2190,.28,3),(2229,0.,1),(2255,.238,7),(2281,.244,3),
 (2325,0.,1),(2339,.229,3),(2351,.281,5),(2378,.249,9),
 (2405,.229,3),(2415,.241,3),(2431,.235,5),(2461,.252,5),
 (2497,.23,3),(2510,.234,5),(2520,.218,9),(2540,.23,3),
 (2550,.227,5),(2578,.249,5),(2586,.23,3),(2592,0.,1))
assert tuple(sorted(SECTIONS))==SECTIONS
LIMITS=tuple(s[0] for s in SECTIONS)
def profile(f,quality='native'):
    if 1102<=f<=1214 and quality!='sharp':
        from taller import shutter_profile
        return shutter_profile(f,quality)
    if f in CUTS or quality=='sharp':return 0.,1
    _,width,taps=SECTIONS[bisect_right(LIMITS,f)-1]
    if quality=='native':
        width=shutter.SLEW.get(f,width)
        taps=shutter.proposed(f,taps)
    if quality=='proxy' and taps>1:
        taps=3 if taps<=7 else 5
    if quality=='timing':
        taps=1 if taps<=3 else 3 if taps<=9 else 5
    return width,taps

@lru_cache(None)
def kernel(width,n):
    if n==1:return (0.,)
    assert n%2==1 and 0.<width<1.
    # An odd central ray exactly on the frame and a little more exposure
    # at its heart. Quantized accumulation would mis-weight either edge.
    def sample(i):
        s=(2.*i+1.-n)/n
        return s*(.881+.119*s*s)*width*.5
    offsets=tuple(sample(i) for i in range(n))
    assert offsets[n//2]==0. and abs(sum(offsets))<1.e-6
    return offsets
def exposure(f,quality='native'):
    return tuple(f+d for d in kernel(*profile(f,quality)))
def scene(c,t):
    if not 0.<=t<LENGTH:raise ValueError(t)
    c.clear(color(PAPER))
    DRAW[bisect_right(PARTS,t)-1](c,t)

def raster(w,h):
    pixels=np.empty((h,w,4),dtype=np.uint8)
    info=sk.ImageInfo.Make(w,h,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,pixels,w*4)
    if not surface:raise MemoryError((w,h))
    return pixels,surface
class ExposureSum:
    """Compare scanlines exactly and skip summing unchanged borders.
    This only avoids redundant integer additions. Every ray still draws
    every object and there is no dependence on any other movie position.
    """
    def __init__(self,pixels):
        self.pixels=pixels
        h,w,d=pixels.shape
        self.out=np.empty_like(pixels)
        self.accum=np.empty_like(pixels,dtype=np.uint16)
        descriptor=np.dtype(f'V{w*d}')
        self.src=pixels.reshape(h,-1).view(descriptor).reshape(-1)
        self.saved=self.out.reshape(h,-1).view(descriptor).reshape(-1)
        self.h=h
        self.begin()
    def begin(self):
        self.count=0
        self.lo=self.h
        self.hi=0
    def open(self,a,b):
        if b<=a:return
        target=self.accum[a:b]
        if self.count==1:np.copyto(target,self.out[a:b],casting='safe')
        else:np.multiply(self.out[a:b],self.count,out=target,dtype=np.uint16)
    def accept(self):
        if not self.count:
            np.copyto(self.out,self.pixels)
        else:
            changed=np.flatnonzero(self.src!=self.saved)
            if changed.size:
                a=int(changed[0])
                b=int(changed[-1])+1
                if self.lo>=self.hi:self.open(a,b)
                else:
                    self.open(a,self.lo)
                    self.open(self.hi,b)
                self.lo=min(self.lo,a)
                self.hi=max(self.hi,b)
            if self.hi>self.lo:
                add=self.accum[self.lo:self.hi]
                cv.add(add,self.pixels[self.lo:self.hi],dst=add,dtype=cv.CV_16U)
        self.count+=1
    def expose(self):
        if self.lo<self.hi:
            rows=slice(self.lo,self.hi)
            cv.convertScaleAbs(self.accum[rows],self.out[rows],alpha=1./self.count)
        return self.out

class Camera:
    """Small CPU-only buffer set. The caller must consume a picture before
    asking for the next one. Data are contiguous BGRA with opaque alpha.
    """
    def __init__(self,width=1920,quality='native'):
        self.w=width
        self.h=round(width*H/W)
        self.quality=quality
        self.pixels,self.surface=raster(self.w,self.h)
        self.c=self.surface.getCanvas()
        self.c.scale(width/W,width/W)
        self.depth=self.c.getSaveCount()
        self.sum=ExposureSum(self.pixels)
    def draw(self,t):
        scene(self.c,t)
        if self.c.getSaveCount()!=self.depth:
            raise RuntimeError(f'Unbalanced canvas transform at {t:.4f}')
        return self.pixels
    def photo(self,frame):
        if not int(frame)==frame or not 0<=frame<LENGTH:raise ValueError(frame)
        times=exposure(frame,self.quality)
        if len(times)==1:return self.draw(frame)
        self.sum.begin()
        for t in times:
            self.draw(t)
            self.sum.accept()
        return self.sum.expose()
    def save(self,frame,path):
        a=self.photo(frame)
        assert np.min(a[...,3])==255 and np.max(a[...,3])==255
        return store_picture(path,a)
def store_picture(path,a,q=97):
    p=Path(path)
    if p.suffix.lower() not in ('.png','.jpg'):raise ValueError(path)
    if a.shape[-1]==4:a=cv.cvtColor(a,cv.COLOR_BGRA2BGR)
    params=[cv.IMWRITE_JPEG_QUALITY,q] if p.suffix.lower()=='.jpg' else [cv.IMWRITE_PNG_COMPRESSION,3]
    if not cv.imwrite(str(p),a,params):raise OSError(str(p))
    return str(p)
if __name__=="__main__":
    # A single private still and scheduling statistics. No video export.
    q=Camera(960)
    f=int(sys.argv[1]) if len(sys.argv)>1 else 1204
    a=q.photo(f)
    print(f,exposure(f),a[0,0],a.dtype,a.shape,a.strides)
    assert a[...,3].min()==255
    n=sum(len(exposure(k)) for k in range(LENGTH))
    print('rays',n,'average',n/LENGTH)
    store_picture(f'proofs/exposure-{f}.jpg',a)
