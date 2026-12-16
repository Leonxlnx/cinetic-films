"""Direct raster photography of a frame, including a selective shutter.
No stored still sequence or intermediate movie is needed.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import zlib, hashlib
from functools import lru_cache
from math import cos,pi
from film import film
from stage import sk, np, W, H, INK, PAPER, color, rgb
from reprise import LIVE,VOID,NEXT,N,repeat_line
from finishline import LOCK

# These transitions are deliberately short. The exposure is centered on
# the timeline value. A wrap of the real playhead has no second, late image.
STOPS={0,10,39,44,240,269,356,471,586,701,816,932,1048,1853,VOID,LIVE,NEXT,2544,LOCK}
FAST=(
    (1,19),(107,144),(214,242),(260,270),(332,360),(425,468),
    (478,507),(643,678),(803,827),(847,890),(898,930),
    (1019,1057),(1137,1171),(1361,1395),(1460,1495),(1496,1524),
    (1592,1625),(1687,1726),(1798,1851),(1898,1926),
    (1940,1988),(2062,2108),(2500,2547),(2551,2588),
)
NORMAL=(
    (20,104),(145,176),(182,200),(242,258),(280,308),(407,421),
    (468,803),(930,1019),(1057,1092),(1152,1188),(1196,1228),
    (1247,1287),(1295,1348),(1395,1459),(1525,1541),(1626,1656),
    (1726,1798),(1854,1897),(1927,1939),(1991,2004),
    (2110,2196),(2429,2499),
)
@lru_cache(maxsize=24)
def exposure(radius,n):
    # A gentle apodization avoids multiple hard copies at a fast edge.
    grid=[2*i/(n-1)-1 for i in range(n)]
    weight=[.56+.44*cos(pi*x) for x in grid]
    return tuple((radius*x,w/sum(weight))for x,w in zip(grid,weight))

SWEEPS=((1,12),(108,135),(216,235),(338,351),(1025,1047),(1140,1154))
INK_MOTION=((236,240),(1461,1493),(1799,1850),(1942,1985),(2502,2545))
def motion_spec(f,quality='final'):
    if f in STOPS or f>=LOCK:return ((0.,1.),)
    if VOID<=f<NEXT:
        if quality=='preview':return ((0.,1.),)
        return ((-.105,.25),(0.,.50),(.105,.25))
    if 20<=f<=60 and quality!='preview':
        return ((-.078,.25),(0.,.50),(.078,.25))
    if any(a<=f<=b for a,b in SWEEPS):
        # The fastest wipe is over 150 pixels in a single position.
        # Sample these edges about one native pixel apart.
        return exposure(.051,5) if quality=='preview' else exposure(.055,13)
    if any(a<=f<=b for a,b in INK_MOTION):
        return exposure(.075,3) if quality=='preview' else exposure(.097,7)
    if any(a<=f<=b for a,b in FAST):
        if quality=='preview':return exposure(.078,3)
        return exposure(.130,5)
    if quality!='preview' and any(a<=f<=b for a,b in NORMAL):
        return ((-.093,.5),(.093,.5))
    return ((0.,1.),)

class Raster:
    def __init__(self,width,height,scale,x=0,y=0):
        self.pixels=np.empty((height,width,4),np.uint8)
        info=sk.ImageInfo.Make(width,height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.s=sk.Surface.MakeRasterDirect(info,self.pixels,width*4)
        self.c=self.s.getCanvas()
        self.c.scale(scale,scale)
        self.c.translate(-x,-y)
        self.level=self.c.getSaveCount()
        self.c.clear(color(INK))
    def frame(self,t):
        film(self.c,t)
        if self.c.getSaveCount()!=self.level:
            raise RuntimeError(f'unbalanced canvas at frame {t}')
        return self.pixels

def shutter(raster,k,mode):
    series=motion_spec(k,mode)
    if len(series)==1:return raster.frame(k)
    total=0.
    acc=None
    for dt,w in series:
        a=raster.frame(k+dt)
        if acc is None:
            acc=a.copy()
        else:
            cv2.addWeighted(acc,total/(total+w),a,w/(total+w),0,dst=acc)
        total+=w
    return acc

class Photo:
    def __init__(self,width=1920,quality='final',finish=True):
        self.finish=finish
        self.width=width
        self.height=width*9//16
        self.quality=quality
        self.scale=width/W
        self.full=Raster(width,self.height,self.scale)
        self.lips=None
        self.hold=None
        self.memo={}
        self.digests={}
        self.decoded_replays=0
    def shoot(self,k):
        if k>=LOCK:
            if self.hold is None:self.hold=self.full.frame(LOCK).copy()
            return self.hold
        if not VOID<=k<NEXT:return shutter(self.full,k,self.quality)
        # The strand needs the whole field. Keep the same centered shutter
        # and averaging order as the approved scored test. Reuse its exact
        # 115 positions, including all subpixel coverage, on the second bar.
        q=(k-VOID)%N
        w,h=self.width,self.height
        if q in self.memo:
            piece=np.frombuffer(zlib.decompress(self.memo.pop(q)),np.uint8).reshape(h,w,4)
            assert hashlib.sha256(piece).hexdigest()==self.digests[q]
            self.decoded_replays+=1
            return piece
        if self.lips is None:self.lips=Raster(2*w,2*h,2*self.scale)
        plate=self.lips
        piece=None
        total=0.
        for dt,amount in motion_spec(VOID+q,'final'):
            plate.c.clear(color(PAPER))
            repeat_line(plate.c,q+dt,self.finish)
            assert plate.c.getSaveCount()==plate.level
            image=cv2.resize(plate.pixels,(w,h),interpolation=cv2.INTER_AREA)
            if piece is None:piece=image
            else:cv2.addWeighted(piece,total/(total+amount),image,amount/(total+amount),0,dst=piece)
            total+=amount
        self.memo[q]=zlib.compress(piece,1)
        self.digests[q]=hashlib.sha256(piece).hexdigest()
        return piece
    def still(self,k,name=None):
        pix=self.shoot(k)
        fp=P/'proof'/(name or f'shutter-{k}.png')
        cv2.imwrite(str(fp),pix[:,:,:3])
        return fp

if __name__=='__main__':
    guard.budget(P,10)
    if len(sys.argv)!=2:raise SystemExit('One individual still frame number is required.')
    print(Photo().still(int(sys.argv[1])))
