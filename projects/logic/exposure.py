"""CPU-only native vector compositor. The shutter never straddles a contact or cut."""
from draw import *
from finish import film
from clockwork import *
from bell import angle_strike
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
CUTS={0,48,68,93,106,136,148,155,194,217,331,438,634,672,691,802,963,1207,1241,1544,
      1657,1669,1678,DROP,when(13),when(13,2.5),1999,2150,2302,2440,2457,2485,2532,2548,2598}
CONTACTS=set(CUTS)
CONTACTS.update([f for f,_ in [*LEAD,*STACK,*DRUM_EVENTS]])
CONTACTS.update([28,43,180,when(9,3),1598,RETURN,2512,2527])
CONTACTS.update([when(q,b)for q in (7,12,14,16) for b,_ in CHORDS])
def mechanical(f):
    if f in (0,28,43):return 1,0.
    deg=abs(angle_strike(f+.42)-angle_strike(f-.42))
    if deg>8:return 7,.25
    if deg>4:return 5,.24
    if deg>1.3:return 3,.28
    return 1,0.
def kernel(f):
    if f<48:return mechanical(f)
    if f<79:return (7,.145)if f<64 else (5,.23)
    if f<114:return 3,.33
    if f<136:return 1,0
    if f<156:return 7,.15
    if f<180:return 5,.14
    if f<194:return 1,0
    if f<218:return 7,.16
    if f<438:
        if 308<=f<=331:return 3,.29
        if any(-10<=f-on<9 for on,_ in LEAD):return 3,.34
        return 1,0.
    if f<479:return 5,.215
    if f<570:return 1,0.
    if f<622:return (5,.23)if 583<=f<614 else (3,.24)
    if f<634:return 7,.12
    if f<802:
        if f in (634,672,691):return 1,0
        if 696<=f<724 or 750<=f<786:return 5,.22
        if any(-7<=f-on<=10 for on,_ in DRUM_EVENTS):return 3,.25
        return 1,0.
    if f<963:
        if any(-4<=f-on<=5 for on,_ in DRUM_EVENTS):return 3,.25
        return 1,0.
    if f<1034:return 5,.18
    if f<1207:return 1,0.
    if f<1241:return 5,.15
    if f<1287:return 1,0.
    if f<1355:return 3,.25
    if f<1441:return 1,0.
    if f<1523:return 3,.34
    if f<1544:return 1,0.
    if f<1613:return 3,.28
    if f<1657:return 1,0.
    if f<1695:return 5,.22
    # Spokes are integrated separately over their actual angular path.
    if f<1847:return 1,0.
    if f<1942:return 3,.24
    if f<1976:return 1,0.
    # The near pier travels 145 native pixels per frame. Dense integration
    # keeps individual edge samples only 1.4 pixels apart at delivery size.
    if f<1998:return 13,.114
    if f<2150:return 2,.22
    if f<2241:return 1,0.
    if f<2302:return 3,.26
    if f<2440:return 1,0.
    if f<2468:return 5,.23
    if f<2486:return 5,.19
    if f<2532:return mechanical(f-2484)
    if f<2549:return 5,.20
    if f<2596:return 3,.26
    return 1,0.
@memo(None)
def shutter(f,quality='master'):
    n,d=kernel(f)
    if quality=='rough':n=1
    elif quality=='preview':
        if n<3:n=1
        elif n==3:n=2
        else:n=3
    if n==1:return ((float(f),1.),)
    if f in CONTACTS:
        return tuple((f+d*.59*i/(n-1),1.1-.85*i/(n-1))for i in range(n))
    if n==2:return ((f-.28*d,1.),(f+.28*d,1.))
    return tuple((f+((i/(n-1))-.5)*d,.70+.30*cos((i/(n-1)-.5)*tau))for i in range(n))
class Surface:
    def __init__(self,width=1920):
        self.w=width
        self.h=round(width*9/16)
        self.pixels=np.empty((self.h,self.w,4),dtype=np.uint8)
        info=sk.ImageInfo.Make(self.w,self.h,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.pixels,self.w*4)
        self.canvas=self.surface.getCanvas()
        self.canvas.scale(self.w/1920,self.h/1080)
    def draw(self,t,func=film):
        c=self.canvas
        count=c.getSaveCount()
        c.save()
        # Transparent geometry cannot leak through from a previous exposure.
        c.clear(ink(B))
        func(c,t)
        c.restore()
        if c.getSaveCount()!=count:raise RuntimeError(f'Unbalanced coordinate frame at {t}')
        return self.pixels
class Lens:
    def __init__(self,width=1920,quality='master'):
        self.a=Surface(width)
        self.b=Surface(width)
        self.quality=quality
        self.nstates=0
        self.last=-1
    def draw(self,f,func=film):
        if SIGN<=self.last<2700 and SIGN<=f<2700:return self.a.pixels
        samples=shutter(f,self.quality)
        self.nstates+=len(samples)
        (ti,total)=samples[0]
        acc=self.a.draw(ti,func)
        for t,wt in samples[1:]:
            p=self.b.draw(t,func)
            active=wt/(total+wt)
            cv2.addWeighted(acc,1.-active,p,active,0,dst=acc)
            total+=wt
        self.last=f
        return acc
if __name__=='__main__':
    for q in ('rough','preview','master'):
        print(q,sum(len(shutter(f,q))for f in range(SIGN+1)))
