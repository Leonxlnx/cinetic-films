"""Make a set of original scans from a simulated flat, loaded hog-bristle brush."""
from common import *
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
import math

# The colors move toward more absorbent and then opaque paint across the width.
PAPER=0xf7f7f4
PALETTE={
    'oxide':(0x671f0c,0xa42e09,0xd63e02,0xee4e00,0xfa6506,0xff8421,0xf5ab62),
    'cinder':(0x4a1515,0x88200b,0xb02c0c,0xd33c01,0xe95206,0xff7020,0xffad6b),
    'straw':(0x80310a,0xb15608,0xda7612,0xec992d,0xf7b849,0xf7d386,0xf5e2a7),
    'lapis':(0x0d1523,0x172845,0x21395d,0x304d87,0x4265a7,0x6683c3,0x9eabbf),
    'night':(0x11100f,0x161310,0x1e1d17,0x26251e,0x37362c,0x454239,0x605a50),
    'chalk':(0xb4a597,0xcec1ae,0xe2d6c5,0xece7df,0xf6f5f0,0xf7f7f4,0xffffff),
}
mix=lambda a,b,t:a+t*(b-a)
unit=lambda x:np.maximum(0.,np.minimum(1.,x))
def sm(t,a,b):
    f=unit((t-a)/(b-a))
    return f*f*(3.-2.*f)
def rgb(pixel):
    return np.array([(pixel>>16)&255,(pixel>>8)&255,pixel&255],np.float32)
def table(colors,f):
    f=np.clip(f,0.,.9999)*(len(colors)-1)
    v=f.astype(np.int16)
    C=np.stack([rgb(k) for k in colors])
    return mix(C[v],C[v+1],(f-v)[...,None])

class Oil:
    def __init__(self,w,h,seed):
        self.w,self.h=w,h
        self.r=np.random.default_rng(seed)
        y,x=np.indices((h,w),np.float32)
        self.x=x
        self.y=y
        self.u=(x+.5)/w
        self.v=(y+.5)/h*2.-1.
    def field(self,sx,sy,offset=0):
        """Value noise at separate scales parallel and transverse to the brush."""
        ny,nx=max(1,round(self.h/sy)),max(1,round(self.w/sx))
        n=self.r.standard_normal((ny,nx),np.float32)
        raw=cv.resize(n,(self.w,self.h),interpolation=cv.INTER_CUBIC)
        if isinstance(offset,int) and offset==0:return raw
        return cv.remap(raw,self.x,self.y+offset,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
    def brush(self,name,ragged=1.,stain=1.,full=False):
        w,h,u,v,x,y,n=self.w,self.h,self.u,self.v,self.x,self.y,self.field
        # Coarse bundles are pulled by friction and then converged as the brush lifts.
        drag=1.-.7*sm(u,0,.31)+sm(u,.69,1.)
        wisp=(n(220,65)*2.1+n(105,41)*.55+n(63,28)*.26)
        offset=wisp+.75*n(350,94)+n(26,21)*.11+drag*v*(3.+7.*np.sin(u*math.pi*2.7))
        large=n(470,79,offset)
        sweep=n(650,31,offset)
        lock=n(276,11,offset)
        rib=n(310,3.8,offset)
        thread=n(189,1.3,offset)
        pins=n(48,1.,offset)
        shreds=n(20,1.45,offset)
        bristle=thread*.58+rib*.31+pins*.19+shreds*.14
        # The edge is not a silhouette. Wet fibers leave an irregular print then run dry.
        fuzz=large*.024+lock*.024+rib*.015+thread*.025+pins*.008
        load=-.12*(u-.5)+.013*bristle
        tip=.06*sm(u,.83,1.)-.085*sm(u,0,.08)
        span=.82+load+tip
        e=(span+ragged*fuzz-np.abs(v+offset*2./h))
        fibers=(thread*.33+pins*.24+shreds*.19+lock*.3+rib*.21)
        ink=sm(e+np.maximum(0.,fibers-.75)*.095,-.024,.019)
        # Angled old ferrule, broken dry end and random outlying hairs.
        head=.018+.022*v*v+.013*v+(.004*lock+.003*rib+.004*thread)*ragged
        tail=.943-.05*v*v+.016*v+(.014*lock+.012*rib+.013*thread+.006*shreds)*ragged
        pressure=sm(u,head-.016,head+.002)*sm(u,tail+.003,tail-.03)
        fleck=sm(fibers+n(11,2)*.12,.62,1.12)
        coverage=ink*np.maximum(pressure,sm(u,.004,.014)*sm(u,.997,.96)*sm(e+.095,-.006,.002)*fleck)
        coverage*=sm(e,-.19,-.1)*sm(u,.002,.006)*sm(u,1.,.992)
        if full:coverage=np.ones_like(u)
        # Paper tooth interrupts fine strands at lower pressure.
        tooth=n(2.4,1.9)
        grain=n(1,1)
        gap=sm(bristle+.2*tooth+.12*grain,-.67,-1.62)
        dry=sm(u,.52,1.)*.44+sm(e,.124,-.01)*.55+sm(u,.064,.006)*.5
        alpha=coverage*(1.-gap*(.08+dry*.89)*ragged)*(1.-(1.-stain)*unit(1.05-.29*sweep))
        alpha=unit(alpha)
        # Interleaved veins of locally mixed pigments.
        t=.514+.086*large+.042*sweep+.029*lock+.012*thread+.026*np.sin(u*4.85+1.4*v)
        t+=.025*sm(v,-.2,.72)-.028*sm(v,-.2,-.63)
        t+=.134*sm(sweep+.39*lock,.7,1.8)-.085*sm(lock-.4*large,-1.42,-.57)
        t+=.08*sm(bristle+.43*rib,.65,1.36)+.047*sm(e,.044,-.016)
        # A bristle creates a trough bordered by thin ridges in the wet paste.
        raised=np.abs(.66*thread+.15*lock+.24*pins)
        paste=(.052*tooth+.042*grain+.076*shreds+.159*thread+.214*rib+.256*lock+.36*sweep)
        paste+=.224*np.exp(-np.square(np.abs(bristle)-.57)*33.)-.16*np.exp(-raised*raised*3.1)
        paste+=.26*sm(e,.078,.018)*sm(e,-.013,.018)
        paste+=.42*sm(u,head+.029,head+.001)+.25*sm(u,tail-.066,tail-.016)
        paste*=alpha
        z=cv.GaussianBlur(paste,(3,3),.55)
        nx=-cv.Sobel(z,cv.CV_32F,1,0,scale=.51)
        ny=-cv.Sobel(z,cv.CV_32F,0,1,scale=.305)
        nz=1./np.sqrt(1.+nx*nx+ny*ny)
        nx*=nz
        ny*=nz
        # A long soft light on the upper edge and a dim warm bounce.
        lit=(.70*nz-.1*nx-.695*ny)
        spec=unit(.913*nz-.072*nx-.395*ny)**51.
        light=.984+.175*(lit-.66)+.017*grain+.012*tooth-.024*gap
        albedo=table(PALETTE[name],t)
        out=albedo*light[...,None]
        out+=((unit(spec)*(.10+.033*paste))[...,None]*(rgb(0xfff6e1)-.61*out))
        out+=sm(e,.045,.009)[...,None]*rgb(0x060304)
        out=np.dstack((out,alpha*255))
        return np.clip(np.round(out),0,255).astype(np.uint8)
def save_rgba(name,channels):
    path=f'assets/{name}.png'
    ok=cv.imwrite(path,cv.cvtColor(channels,cv.COLOR_RGBA2BGRA),[cv.IMWRITE_PNG_COMPRESSION,2])
    if not ok:raise OSError(path)
    print(path,Path(path).stat().st_size,flush=True)
def main():
    gated()
    for i,name in enumerate(PALETTE):
        if len(sys.argv)>1 and name not in sys.argv[1:]:continue
        pulse()
        print(now(),name)
        rough=(1.,1.15,.88,.94,.87,1.08)[i]
        out=Oil(1792,320,63711+i*23).brush(name,rough)
        save_rgba(name,out)
    print(pulse())
if __name__=='__main__':main()
