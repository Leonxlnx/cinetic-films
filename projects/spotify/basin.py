"""Night Swim artwork, a small hand-painted pool with one traveling capillary wave.

The geometry in the library, the open title and the close-up is the same. The pool
floor and buoy shadow sit under the refractive surface. The two lane ropes and
rope grab lines sit above it. Coordinates are normalized to the 1,000 unit cover.
"""
from ui import *
from dataclasses import dataclass

HIT=747
SETTLED=783
SIZE=2176
def image(a):
    return sk.Image.fromarray(a,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)

def pool_floor(c):
    rng=random.Random(1557)
    u=rng.uniform
    box(c,0,0,1000,1000,linear((112,0),(710,1000),[0x0d2151,0x047daa,0x15dfed]))
    with save(c):
        c.rotate(-21,500,500)
        for x in range(-150,1151,39):
            line(c,x,-300,x,1300,0x10385d,2.1,.29)
            line(c,x+2,-300,x+2,1300,0x74ddeb,.67,.22)
        for y in range(-300,1401,39):
            line(c,-190,y,1250,y,0x10385d,1.9,.26)
            line(c,-190,y+2,1250,y+2,0x74ddeb,.67,.16)
        for b in (-310,80,540,966):
            line(c,b,-250,b,1300,0x05113c,40,.7)
            line(c,b-73,823,b+73,823,0x05113c,38,.68)
        for n in range(420):
            x=u(-210,1270);y=u(-200,1180)
            k=rng.choice([0x4af5fe,0xb5ffeb,0x1cb6e0,0x3478ce])
            w=u(10,130)
            poly(c,[(x,y),(x+w*.48,y+u(-43,41),x+w,y+u(-36,25))],k,u(.18,.58),u(.9,5.5))
        for x in [-117,311,759,1201]:
            line(c,x+42,-250,x+42,1250,0x040d32,29,.46)
    # The cast shadow has a true hole, so the tiles remain visible inside it.
    dot(c,501,521,135,0x0a1234,.49,78)
    dot(c,501,521,179,0x0a1234,.22,6.)
    dot(c,501,521,95,0x2bf7ff,.27,2.6)
    haze(c,516,479,183,0x1cdcff,.41)
    haze(c,166,135,291,0x2ce3ff,.5)
    haze(c,673,677,420,0x2ce3ff,.19)
    for x,y,h in [(192,139,112),(441,503,46),(651,523,44),(366,726,66),(791,73,80)]:
        haze(c,x,y,h,0x93f6ff,.34,.52*h)

def lane_rope(c,t):
    """Individual floats bob very slightly as the one disturbance passes them."""
    with save(c):
        c.rotate(-21,500,500)
        for x in [-117,311,759,1201]:
            for i,y in enumerate(range(-240,1230,22)):
                dst=hypot(x-516.,y-476.)
                off=(dst-t.front)/53.
                dx=t.power*(4.4*cos(off*2.7)*exp(-off*off*.36))*(1 if x>516 else -1)
                k=0xff4a21 if i%16<11 else 0xffe6a8
                line(c,x+dx,y-3,x+dx,y+21,0xffd692,7)
                box(c,x+dx-12,y,24,20,k,1,6)
                box(c,x+dx-13,y,8,19,0xfdffda,.66,4)
                box(c,x+dx+8,y+2,4,15,0x8e3039,.41,2)
                if i%4==0:line(c,x+dx-5,y+4,x+dx+7,y+4,0xffedb5,1.35,.67)
        box(c,-350,974,1700,600,0xff6d46)
        box(c,-350,974,1700,18,0xffedbe)
def buoy(c,t):
    with save(c):
        c.translate(504+t.shift*3.,470-5.*t.shift)
        c.rotate(32.+2.65*t.shift)
        c.scale(1.+.009*t.shift,1.-.019*t.shift)
        # Cord and the four knotted return sections.
        oval(c,0,0,183,183,0xffcf82,1.,5)
        for i in range(4):
            with save(c):
                c.rotate(i*90)
                poly(c,[(-112,151),(-49,193,51,193,112,151)],0xffdda0,1,5.3)
                for x in [-103.,103.]:
                    line(c,x,127,x*1.081,151,0xcc4d27,7.2)
                    line(c,x-1.,127,x*1.081-1.,151,0xffdda0,4.4)
        dot(c,0,0,131,0x9b2739,1,86)
        dot(c,-3,-5,131,0xff4924,1,78)
        dot(c,-7,-13,133,0xffad59,.84,30)
        for i in range(4):
            with save(c):
                c.rotate(i*90)
                poly(c,[(-35,81),(-60,164),(0,184,60,164),(35,81),(0,98,-35,81)],0xfff0c2)
                poly(c,[(-60,165),(0,185,60,165)],0xe59a71,1.,7)
                poly(c,[(-51,145),(0,164,50,145)],0xffffff,.55,2.1)
                for j in range(9):
                    x=-44+j*11
                    y=154.-.0011*x*x
                    line(c,x,y,x+2.6,y-.002*x,0xbe6423,1.43,.57)
        dot(c,-1,-4,120,0xfff0bd,.54,4)
        poly(c,[(-156,12),(-151,-59,-135,-80,-105,-106)],0xffedb6,.69,3.8)
        poly(c,[(-64,-115),(-47,-125,-24,-129,-11,-130)],0xfffeec,.84,3.6)
        # Sunlight reflected on the wet edge. It travels only a few degrees.
        if t.power:
            with save(c):
                c.rotate(4.+17.*t.shift)
                for x,y in [(-143,-55),(-126,-98),(-156,-18)]:
                    a=t.shift
                    haze(c,x,y,49,0xfff6d2,a*.39)
                    haze(c,x,y,29,0xfffffd,a*.74,5.)
                    dot(c,x,y,2.1,0xfffff8,a)
@dataclass(frozen=True)
class Surface:
    frame:float
    @property
    def age(self):return self.frame-HIT
    @property
    def front(self):return 12.+446.*(max(.0,self.age)/26.)**.87
    @property
    def power(self):return out(-2,3,self.age,2.4)*(1.-smooth(18.,36.,self.age))
    @property
    def shift(self):return smooth(-4.,6.,self.age)*(1.-smooth(6.,31.,self.age))

@lru_cache(maxsize=2)
def floor_tile(size):
    c,b=new_canvas(size,size,True)
    c.scale(size/1000,size/1000)
    pool_floor(c)
    # The texture belongs to the paper at the bottom of the pool.
    noise=np.random.default_rng(216).normal(0,3.6,(size,size)).round().astype('int16')
    for ch in range(3):
        b[:,:,ch]=np.clip(b[:,:,ch]+noise,0,255).astype('uint8')
    return b
@lru_cache(maxsize=2)
def lattice(size):
    n=size//3
    x=(np.arange(n,dtype='float32')[None,:]+.5)*(1000/n)-504.
    y=(np.arange(n,dtype='float32')[:,None]+.5)*(1000/n)-470.
    r=np.sqrt(x*x+y*y+.1)
    # Refractive slopes of the little pre-existing wind waves.
    t=x*.045+y*.044+np.sin(.08*y)*.59
    s=x*.073-y*.053+np.sin(x*.027+y*.07)*.67
    dx=1.47*np.cos(t)+.82*np.sin(s)
    dy=1.14*np.cos(t)-.72*np.sin(s)
    d=r+dx*3.1+dy*1.93
    rim=1.-np.exp(-.0024*(r-136.)**2)
    return x/r,y/r,d,dx,dy,rim

def bend(size,t):
    x,y,d,dx,dy,rim=lattice(size)
    front=t.front
    p=t.power
    # The primary crest and its slower low-amplitude wake.
    j=d-front
    l=d-front*.59+32.
    w=41.+t.age*.43
    lead=np.exp(-(j/w)**2)
    wake=np.exp(-(l/31.)**2)
    lane=p*(.82+.18*rim)
    slope=lane*(lead*9.3*np.sin(j*.102)+wake*4.4*np.sin(l*.167))
    mx=(x*slope+dx*p)*size*.001
    my=(y*slope+dy*p)*size*.001
    vx=cv.resize(mx,(size,size),interpolation=cv.INTER_CUBIC)
    vy=cv.resize(my,(size,size),interpolation=cv.INTER_CUBIC)
    vx+=np.arange(size,dtype='float32')[None,:]
    vy+=np.arange(size,dtype='float32')[:,None]
    bent=cv.remap(floor_tile(size),vx,vy,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    brightness=lane*(lead*np.cos(j*.124)+.55*wake*np.cos(l*.173))
    # A thin caustic folds light back onto the tiles. The shadow is much softer.
    positive=np.clip(brightness,0.,1.15)
    focus=.56*positive+.46*positive**10.+.17*np.minimum(0.,brightness)
    focus*=.92+.19*np.sin(dx*.52+dy*1.6)
    focus=cv.resize(focus,(size,size),interpolation=cv.INTER_CUBIC)
    # Refracted light bends farther in the blue. Keep saturated paper color in the shadows.
    for ch,amp in enumerate([74.,93.,69.]):
        bent[:,:,ch]=np.clip(bent[:,:,ch]+amp*focus,0.,255.).astype('uint8')
    return bent
@lru_cache(maxsize=3)
def artwork(frame=0,size=SIZE):
    """All motion samples in a shutter interval see a single underlying wave state."""
    t=Surface(float(frame))
    buf=bend(size,t) if t.power else floor_tile(size).copy()
    c=sk.Canvas(buf,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    c.scale(size/1000,size/1000)
    lane_rope(c,t)
    buoy(c,t)
    return image(buf)
def texture(f,raster):
    if f<742 or f>=SETTLED:return cover('swim')
    key=int(floor(f+.5))
    size=SIZE if raster>=1920 else max(640,round(SIZE*raster/1920))
    return artwork(key,size)
def bake():
    guard.budget(H,11)
    a=artwork().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    write('media/swim.png',a)
    print(a.shape,flush=True)
if __name__=='__main__':bake()
