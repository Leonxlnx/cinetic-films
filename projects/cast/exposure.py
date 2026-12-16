"""A short virtual exposure of the actual geometry, centered on the delivery clock.

All positions use the real 60 Hz simulation. Fast motion receives shutter
integration in linear light. The aperture and number of shutter samples depend
on the speed of the particular gesture. The controls, type and paper are
reevaluated at those times, with no interpolation between rendered images.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import cv2
cv2.setNumThreads(1)
import numpy as np
import dataclasses,math
from functools import lru_cache
from atlas import Sheet
from ink import W,H,phase,smooth,spine,release,skia
from last import signature_film


FULL=(0,0,W,H)
LINE=(0,312,W,769)
MAIN=(0,118,W,985)
UPPER=(0,0,W,314)
WORDS=(0,345,W,960)
CURVE=(0,200,W,1078)
KEYS=(0,136,W,952)


@dataclasses.dataclass(frozen=True)
class Motion:
    """An edge distance estimates the footprint of a short exposure in pixels."""
    a:float
    b:float
    distance:float
    clip:tuple=FULL
    shape:tuple=(.44,2.4,3.2)

    def travel(self,t):
        if not self.shape:return phase(t,self.a,self.b)
        if self.shape[0]=="release":return release(t,self.a,self.b,self.shape[1])
        if self.shape[0]=="smooth":return smooth(t,self.a,self.b)
        if self.shape[0]=="curve":
            from inkbeats import distance_fraction
            return distance_fraction(t)
        return spine(t,self.a,self.b,*self.shape)

    def speed(self,t):
        return self.distance*abs(self.travel(t+.5)-self.travel(t-.5))


def edit():
    straight=()
    ease=("smooth",)
    land=("release",3.3)
    # Aim the rolling surfaces independently of the faster moving text cuts.
    # Bounds are generous and keep fixed ink outside the integration pass.
    return (
        Motion(77,104,930,FULL,(.526,2.77,2.75)),
        Motion(90,102,92,FULL,ease),
        Motion(100,112,92,FULL,ease),
        Motion(110,122,92,FULL,ease),
        Motion(137,153,518,LINE,(.48,2.2,2.84)),
        Motion(144.5,164,767,LINE,(.5,2.2,2.5)),
        Motion(151,164,155,LINE,ease),
        Motion(238,257,286,LINE,land),
        Motion(244,260,131,LINE,land),
        Motion(302,325,230,LINE),
        Motion(326,341,375,LINE),
        Motion(333,352,1010,FULL,(.39,2.64,3.5)),
        Motion(335,355,210,LINE),
        Motion(393,407,1478,FULL,(.525,2.4,3.54)),
        Motion(394,408,513,MAIN,(.44,2.1,2.3)),
        Motion(392,427,924,FULL,(.39,2.35,3.7)),
        Motion(428,451,100,LINE,land),
        Motion(437,460,100,LINE,land),
        Motion(446,469,100,LINE,land),
        Motion(441,492,110,FULL),
        Motion(484,524,149,MAIN),
        Motion(501,527,695,FULL),
        Motion(581,617,149,MAIN),
        Motion(586,610,695,FULL,(.54,2.8,3.5)),
        Motion(592,648,960,FULL,(.420,2.52,2.35)),
        Motion(656,670,132,LINE,("release",2)),
        Motion(657,678,606,LINE,(.37,2.15,3.4)),
        Motion(664,696,162,MAIN,land),
        Motion(664,697,777,(1035,168,1843,557),("release",3.2)),
        Motion(750,777,148,LINE),
        Motion(756,783,155,LINE),
        Motion(869,897,548,FULL),
        Motion(872,911,961,FULL,(.48,2.4,3.8)),
        Motion(870,953,1200,WORDS,(.46,2.34,2.85)),
        Motion(887,972,1080,(0,344,W,H),(.50,2.63,2.45)),
        Motion(910,927,326,(552,390,W,H),(.39,2.1,2.6)),
        Motion(913,946,675,FULL,(.46,2.38,3.8)),
        Motion(994,1008,162,(140,575,751,994),(.40,2.15,3.54)),
        Motion(1021,1048,264,UPPER),
        Motion(1033,1053,74,FULL),
        Motion(1145,1158,215,LINE,ease),
        Motion(1149,1164,452,LINE,(.46,2.17,2.56)),
        Motion(1156,1164,130,LINE,ease),
        Motion(1164,1179,117,LINE,land),
        Motion(1207,1227,434,FULL),
        Motion(1219,1238,413,FULL),
        Motion(1232,1250,160,MAIN,(.63,2.6,1.76)),
        Motion(1357,1379,627,FULL,(.469,2.45,1.96)),
        Motion(1357,1376,495,FULL,(.445,2.1,2.09)),
        Motion(1358,1393,841,FULL),
        Motion(1413,1443,772,(400,129,1600,366),straight),
        Motion(1445,1476,1410,KEYS,(.48,2.38,2.38)),
        Motion(1450,1471,475,KEYS,(.494,1.61,1.74)),
        Motion(1488,1508,164,KEYS,ease),
        Motion(1498,1528,378,MAIN,(.28,2.6,3.8)),
        Motion(1501,1525,206,MAIN,("release",2.4)),
        Motion(1504,1536,130,WORDS),
        Motion(1575,1596,190,MAIN,ease),
        Motion(1572,1615,272,MAIN),
        Motion(1583,1608,156,MAIN,land),
        Motion(1604,1663,1540,FULL,straight),
        Motion(1736,1789,754,FULL,(.39,2.4,3.83)),
        Motion(1739,1783,552,FULL,(.39,2.4,3.83)),
        Motion(1835,1863,537,LINE,(.39,2.64,3.2)),
        Motion(1852,1889,286,FULL),
        Motion(1858,1887,389,MAIN,(.49,2.15,2.51)),
        Motion(1877,1885,89,MAIN,ease),
        Motion(1923,1943,629,(181,343,1724,968),(.42,2.2,2.8)),
        Motion(2037,2064,666,(1390,0,1740,H),(.52,2.41,2.36)),
        Motion(2064,2104,673,FULL,(.35,2.03,3.98)),
        Motion(2152,2178,168,LINE),
        Motion(2158,2184,168,LINE),
        Motion(2236,2249,172,LINE),
        Motion(2238,2265,1170,FULL,(.56,2.45,3.07)),
        Motion(2241,2266,983.4,FULL,("curve",)),
        Motion(2255,2266,250,UPPER,(.43,2.26,3.32)),
        Motion(2262,2283,142,UPPER,land),
        Motion(2274,2314,762,FULL,(.41,2.71,3.49)),
        Motion(2358,2388,723,(92,464,1826,H),(.43,2.2,2.8)),
        Motion(2484,2509,207,UPPER,(.47,2.27,2.46)),
        Motion(2510,2548,762,FULL,(.42,2.4,3.83)),
        Motion(2560,2590,387,(417,177,1548,918),(.48,2.8,2.45)),
    )


MOVES=edit()
# At a cut or a precisely timed discrete edit, show the selected state. Never
# integrate a previous key onto its attack. Final contact is a solid signature.
STEPS=frozenset((0,102,112,122,164,238,349,357,365,520,528,535,541,648,729,850,
                 972,994,1003,1012,1053,1164,1228,1239,1248,1295,1417,1427,1437,
                 1498,1679,1720,1902,1912,1922,1943,2064,2145,2226,2266,2337,
                 2347,2357,2388,2509,2590))
# These ranges have genuinely static compositions. Adjacent ranges with
# different content, e.g. one more typed character, deliberately have distinct keys.
REST=(
    (128,135),(164,237),(357,364),(365,386),(541,579),
    (1394,1412),(1477,1486),(1537,1571),
    (1790,1834),(1889,1901),(1902,1911),(1912,1921),(1944,1973),(1977,2002),(2006,2036),
    (2317,2336),(2337,2346),(2347,2356),(2390,2408),(2412,2437),(2441,2483),
    (2549,2559),(2590,2699),
)


def resting(f):
    for a,b in REST:
        if a<=f<=b:return a
    return None


@dataclasses.dataclass(frozen=True)
class Exposure:
    speed:float
    shutter:float
    samples:int
    box:tuple


def plan(f,scale=1.,quality="master"):
    if f<0 or f>2699 or int(f)!=f:raise ValueError(f)
    if quality not in ("master","proof","preview","wide","point"):raise ValueError(quality)
    clear=Exposure(0.,0.,1,FULL)
    if f in STEPS or quality=="point" or resting(f) is not None:return clear
    moves=[(m.speed(f),m.clip) for m in MOVES if m.a<=f<=m.b]
    if 688<=f<869 or 2093<=f<2236:
        from pressure import moving
        moves.extend(moving(f,scale))
    if not moves:return clear
    velocity=max(speed for speed,region in moves)*scale
    if velocity<9.8:return clear
    extent=[(round(v[0]*scale),round(v[1]*scale),round(v[2]*scale),round(v[3]*scale)) for speed,v in moves]
    collective=(min(v[0] for v in extent),min(v[1] for v in extent),
                max(v[2] for v in extent),max(v[3] for v in extent))
    if 1617<=f<=1650:
        p=phase(f,1601,1668)
        u=math.sin(math.pi*p)
        v=.213+.077*u-.182*math.sin(math.pi*p*2.08)
        y=-305+1736*p+48*u*u
        d=abs(v)*968
        low=max(0,math.floor((y-d-282)*scale))
        high=min(round(H*scale),math.ceil((y+d+184)*scale))
        if high>low:collective=(0,low,round(W*scale),high)
    # Edges resolve in about 1.6–2.2 native pixels per temporal integration
    # sample. Use less exposure for letter handoffs than broad sheets.
    hand=137<=f<=164 or 1923<=f<=1944 or 2358<=f<=2388
    action=688<=f<869 or 2104<=f<2236
    amount=.192 if action else (.213 if hand else .257)
    width=min(velocity*amount*smooth(velocity,7.8,15),11.8 if hand else 15.6)
    if quality=="wide":width=min(velocity*.385,19.5)
    elif quality=="preview":width=min(width,6.6)
    # The moving diagonal in the g crop travels across two ink edges at
    # once. Compensate its higher apparent speed with a narrower aperture.
    if 142<=f<=152 and quality!="preview":
        width=min(width,velocity*.124)
    if 994<=f<=1008 and quality!="preview":
        width=min(width,velocity*.185)
    step=1.89 if quality!="preview" else 2.45
    count=max(3,2*math.ceil((width/step-1)/2)+1)
    if 142<=f<=152 and velocity>15:count=max(count,9)
    if quality=="preview":count=min(count,3)
    else:
        count=min(count,11)
        # The 1 px rim travels faster than its center at the right edge.
        if 1609<=f<=1662:count=max(count,9)
    return Exposure(round(velocity,3),width/velocity,count,collective)


def scene_white(s):
    return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)


def display_white(s):
    return np.where(s<=.0031308,12.92*s,1.055*s**(1/2.4)-.055)


RANGE=65184
TO_CODE=np.rint(display_white(np.minimum(1,np.arange(65536,dtype=np.float64)/RANGE))*255).astype(np.uint8)


@lru_cache(10)
def shutter(n):
    if n<3 or not n%2:raise ValueError(n)
    u=np.arange(n,dtype=np.float64)-(n-1)*.5
    curve=.83+.17*np.cos(2*np.pi*u/n)
    curve=curve/curve.sum()
    tables=[]
    for j in (*[k for k in range(n) if k!=n//2],n//2):
        lut=np.rint(scene_white(np.arange(256,dtype=np.float64)/255)*RANGE*curve[j]).astype(np.uint16)
        tables.append((u[j]/n,lut))
    # Static ink and the opaque alpha channel must round-trip exactly.
    interior=sum((lut.astype(np.int64) for _,lut in tables))
    assert interior.max()<=65535
    err=TO_CODE[interior].astype(np.int32)-np.arange(256)
    if err.any():
        code=np.rint(scene_white(np.arange(256,dtype=np.float64)/255)*RANGE).astype(np.int64)
        correction=(code-interior)*np.where(err!=0,1,0)
        final=tables[-1][1].astype(np.int64)+correction
        assert np.min(final)>=0
        tables[-1]=(tables[-1][0],final.astype(np.uint16))
    total=sum(lut.astype(np.int64) for _,lut in tables)
    assert np.array_equal(TO_CODE[total],np.arange(256))
    return tables


class Camera:
    """The returned view is valid until the next call. Exactly one writable canvas."""
    def __init__(self,width=1920,height=1080,quality="master",draw=signature_film):
        self.sheet=Sheet(width,height)
        self.draw=draw
        self.scale=width/W
        if abs(self.scale-height/H)>.001:raise ValueError("use square 16:9")
        self.quality=quality
        self.accum=np.empty((height,width,4),np.uint16)
        self.work=np.empty_like(self.accum)
        self.last=None
        self.positions=0
        self.draws=0

    def expose(self,t,rect=None):
        c=self.sheet.start()
        if rect is not None:
            c.save()
            c.clipRect(skia.Rect.MakeLTRB(*(v/self.scale for v in rect)))
        self.draw(c,float(t))
        if rect is not None:c.restore()
        self.draws+=1
        return self.sheet.finish()

    def frame(self,f):
        raw=self.scene(f)
        if 1653<=f<=1672:
            from recent import overprint
            return overprint(self,raw,f)
        return raw

    def scene(self,f):
        self.positions+=1
        at_rest=resting(f)
        if at_rest is not None and self.last==at_rest:return self.sheet.finish()
        self.last=at_rest
        its=plan(f,self.scale,self.quality)
        if its.samples==1:return self.expose(f)
        x,y,r,d=its.box
        sums=self.accum[y:d,x:r]
        tmp=self.work[y:d,x:r]
        for j,(delta,lut) in enumerate(shutter(its.samples)):
            pic=self.expose(f+its.shutter*delta,its.box if delta!=0 else None)
            region=pic[y:d,x:r]
            if j==0:
                cv2.LUT(region,lut,dst=sums)
            else:
                cv2.LUT(region,lut,dst=tmp)
                cv2.add(sums,tmp,dst=sums)
        cv2.LUT(sums,TO_CODE,dst=region)
        return pic
