"""Wefto • Sunday Fetch

All motion is evaluated on the same zero-based 60 Hz clock, including the
material animation, local character rigs and shutter. There are no frame-rate
interpolators or timing decisions in the encoder.
"""
from paint import *
import opening,pinning,material,breakpoints,jump,relay,linked,ribbon_run,fieldday,signature
import stitch_motion
import gc
from dataclasses import dataclass

@dataclass(frozen=True)
class Direction:
    iris:int=3
    color:int=3
    landscape:int=0
    close:int=0
    woven:bool=True

CUTS=frozenset((0,54,232,420,503,733,1067,1225,relay.CUT,1572,2004,2026,2040,2048,2055,2584))
MAIN=Direction()
ALTERNATE=Direction(iris=0,color=0)

def compose(c,t,edition=MAIN):
    if t<54:
        opening.portrait(c,t)
    elif t<220:
        opening.sentence(c,t)
    elif t<420:
        pinning.studio(c,t)
    elif t<503:
        if edition.woven:stitch_motion.reveal(c,t)
        else:material.close(c,t)
    elif t<651:
        pinning.studio(c,t)
    elif t<1110:
        breakpoints.breakpoint_scene(c,t,progress=jump.rep(t))
    elif t<1225:
        jump.leap(c,t)
    elif t<1572:
        relay.passage(c,t,edition.iris)
    elif t<2004:
        linked.scene(c,t,style=edition.color)
    elif t<2298:
        ribbon_run.run_scene(c,t,edition.landscape)
    elif t<2400:
        fieldday.star(c,t)
    else:
        signature.signature(c,t,edition.close)

# A narrow shutter protects the lettering. The fastest rigid objects and
# paws use more actual evaluations. At a cut only expose the incoming drawing.
# Each row is exclusive end, count, fraction of a frame.
SHUTTER=(
 (  25,3,.28),(  54,5,.31),(  77,4,.27),(  99,2,.22),
 ( 148,5,.26),( 181,2,.25),( 245,4,.29),( 262,3,.25),
 ( 341,2,.26),( 389,3,.24),( 420,5,.21),( 503,1,0),
 ( 537,5,.22),( 648,3,.295),( 726,4,.24),( 790,2,.25),
 ( 863,4,.24),( 914,2,.21),( 981,4,.24),(1031,2,.19),
 (1075,4,.26),(1114,2,.23),(1198,4,.23),(1228,1,0),
 (1380,5,.31),(1514,4,.32),(1556,5,.28),(1596,2,.25),
 (1615,3,.22),(1668,5,.31),(1678,3,.24),(1695,2,.21),(1774,3,.28),(1862,2,.26),
 (1880,1,0),(1919,3,.23),(1953,2,.22),(1982,4,.296),(2004,2,.22),(2068,4,.265),
 (2177,5,.29),(2233,4,.26),(2288,4,.32),(2390,2,.21),
 (2406,3,.29),(2446,5,.195),(2498,3,.29),(2528,3,.23),
 (2574,3,.27),(2700,1,0))
@memo(128)
def schedule(n,width):
    # A finite gate with soft shoulders. The exposure remains centered
    # on the named frame even on a recoil, except for a cut, below.
    at=tuple((j+.5)/n-.5 for j in range(n))
    k=tuple(1+.26*cos(2*pi*q) for q in at)
    return tuple((v*width,s/sum(k))for v,s in zip(at,k))
def shutter(f,mode='master'):
    assert int(f)==f and 0<=f<COUNT
    if mode=='crisp':return ((float(f),1.),)
    for end,n,width in SHUTTER:
        if f<end:break
    if mode=='preview':
        if n<3:n=1
        elif n<5:n=2
        else:n=3
        width*=.81
    if mode=='long' and n>1:
        n+=2
        width=min(.46,width*1.52)
    if f in CUTS:
        return tuple((f+(dt+width*.5)*.49,w)for dt,w in schedule(n,width))
    return tuple((f+dt,w)for dt,w in schedule(n,width))

class Raster:
    """A bounded CPU backing store for deterministic picture sampling."""
    def __init__(self,width=W,mode='master',edition=MAIN):
        assert width>0 and width%16==0
        self.width=width
        self.height=width*9//16
        self.scale=width/W
        self.dim=(self.width,self.height)
        self.mode=mode
        self.edition=edition
        self.locked=None
        self.pixels=np.empty((self.height,self.width,4),dtype=np.uint8)
        self.info=sk.ImageInfo.Make(self.width,self.height,sk.ColorType.kBGRA_8888_ColorType,
                                    sk.AlphaType.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(self.info,self.pixels)
        self.canvas=self.surface.getCanvas()
        self.canvas.scale(self.scale,self.scale)
        self.draws=0
        self.loaded=False
    def expose(self,t):
        active=420<=t<503
        if self.loaded and not active:
            material.knit.cache_clear()
            stitch_motion.interval.cache_clear()
        self.loaded=active
        c=self.canvas
        c.clear(argb(0xf9f8f6))
        compose(c,t,self.edition)
        if c.getSaveCount()!=1:raise RuntimeError('Unbalanced draw context at '+str(t))
        self.draws+=1
        return self.pixels
    def picture(self,f):
        if f>=signature.LOCK and self.locked is not None:return self.locked
        plan=shutter(f,self.mode)
        t,w=plan[0]
        y=self.expose(t)
        if len(plan)==1:
            if f>=signature.LOCK:
                self.locked=y.copy()
                return self.locked
            return y
        result=y.copy()
        for t,wi in plan[1:]:
            p=self.expose(t)
            q=w+wi
            cv2.addWeighted(result,w/q,p,wi/q,0,result)
            w=q
        return result
    def close(self):
        self.locked=None
        material.knit.cache_clear()
        stitch_motion.interval.cache_clear()
    def still(self,t):
        # One chosen pose, deliberately no video or exposure sequence.
        fn=D/'proof'/f'frame-{t:g}.png'
        ok=cv2.imwrite(str(fn),self.expose(t),[cv2.IMWRITE_PNG_COMPRESSION,2])
        assert ok
        print(fn.name,self.dim,'BGRA',tuple(int(k)for k in self.pixels[0,0]))
        return fn

if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('pose',type=float)
    parser.add_argument('--width',type=int,default=W)
    parser.add_argument('--alternate',action='store_true')
    arg=parser.parse_args()
    clock=time.perf_counter()
    a=Raster(arg.width,'crisp',ALTERNATE if arg.alternate else MAIN)
    a.still(arg.pose)
    print('single drawing and PNG',round(time.perf_counter()-clock,4),'s')
    a.close()
