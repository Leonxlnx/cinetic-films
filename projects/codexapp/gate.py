"""Time sampling and image formation. Nominal frame times are integers at 60 Hz.
The shutter is centered except on hard steps in the source edit. No frame interpolation.
"""
from film import *
from finish import LINEAR,GAMMA
from dataclasses import dataclass
from functools import lru_cache
import statistics
EXACT={0,1420,1543,1603,2598,*KEY_NOTE,*KEY_DRAFT,*FIRST_KEYS}
@dataclass(frozen=True)
class Format:
    width:int
    scale:float
    detail:int
    base:int
    @property
    def size(self):return self.width,self.width*9//16
    @property
    def label(self):return f'{self.width}x{self.width*9//16}'
FORMATS={
    'preview': Format(960,1.52,1,3),
    'final': Format(1920,1.28,2,4),
}
# First frame, relative temporal density, exposure angle, movement.
TRACKS=[
 (   0,1,162,'Aster'),
 (  17,2,131,'open'),
 (  54,1,154,'hover'),
 (  66,3,121,'part'),
 (  96,1,164,'promise'),
 ( 175,2,124,'Codex'),
 ( 206,3,102,'desktop'),
 ( 215,4,91,'side rail'),
 ( 230,3,103,'split'),
 ( 242,1,153,'browser'),
 ( 262,3,118,'annotate'),
 ( 295,1,162,'place'),
 ( 328,2,132,'glyph'),
 ( 342,3,105,'corners'),
 ( 364,1,140,'choose'),
 ( 396,3,110,'comment'),
 ( 428,1,170,'write'),
 ( 528,3,111,'pin'),
 ( 554,1,151,'apply'),
 ( 599,3,109,'arrow'),
 ( 605,5,85,'send sweep'),
 ( 620,3,109,'button field'),
 ( 625,1,161,'press'),
 ( 641,2,126,'plus'),
 ( 665,1,163,'changed'),
 ( 700,2,146,'unfold'),
 ( 708,4,118,'row split'),
 ( 729,2,150,'caption arrival'),
 ( 736,2,170,'line'),
 ( 793,2,144,'script'),
 ( 838,1,159,'handler'),
 ( 911,2,138,'fold'),
 ( 941,3,121,'fan'),
 ( 977,2,139,'rise'),
 (1018,1,148,'hold'),
 (1041,3,111,'leave'),
 (1061,2,138,'restore'),
 (1093,1,161,'try'),
 (1156,2,132,'enter'),
 (1220,1,148,'follow'),
 (1330,2,136,'close'),
 (1390,2,114,'direct'),
 (1418,3,93,'focus'),
 (1455,1,164,'type'),
 (1550,3,118,'send'),
 (1590,1,159,'reply'),
 (1634,2,137,'inspect'),
 (1681,1,159,'resize'),
 (1701,2,145,'drag'),
 (1728,3,118,'cross'),
 (1757,2,144,'coast'),
 (1780,1,153,'touch source'),
 (1865,2,150,'site'),
 (1903,1,168,'tap'),
 (1937,2,123,'catch'),
 (1978,1,144,'dusk'),
 (2003,2,129,'glass'),
 (2049,1,156,'reflection'),
 (2105,2,131,'out'),
 (2161,1,145,'return'),
 (2210,2,134,'shut'),
 (2249,2,127,'behind'),
 (2296,1,154,'dock'),
 (2331,3,99,'field'),
 (2378,1,167,'prompt'),
 (2461,4,94,'caret'),
 (2470,3,106,'upstroke'),
 (2500,1,164,'icon'),
 (2530,2,139,'name'),
 (2568,1,174,'identity'),
]
def setting(f):
    for first,q,angle,name in reversed(TRACKS):
        if f>=first:return q,angle
    return 1,160
def rotation(count):
    # Equal spatial footprint on quiet and moving positions. A reverse pass cancels
    # correlations between shutter direction and base-pattern phase.
    s=.229
    if count==1:return ((.0,.0),)
    if count==2:return ((-s,s),(s,-s))
    if count%4==0:
        pattern=((s,-s),(-s,s),(-s,-s),(s,s))
    elif count%3==0:
        pattern=tuple((.327*cos(tau*i/3.+.84),.327*sin(tau*i/3.+.84)) for i in range(3))
    else:
        pattern=tuple((.32*cos(tau*i/count),.32*sin(tau*i/count))for i in range(count))
    m=len(pattern)
    return tuple(pattern[i%m if i//m%2==0 else m-1-i%m]for i in range(count))
@lru_cache(maxsize=256)
def aperture(n,angle,flat=False):
    dt=[.0 if flat else (angle/360.)*((i+.5)/n-.5) for i in range(n)]
    weight=[1.-.315*((2*i+1)/n-1.)**4 for i in range(n)]
    total=sum(weight)
    points=rotation(n)
    return tuple((t,w/total,tuple(p))for t,w,p in zip(dt,weight,points))
def schedule(f,spec,count=None,angle=None):
    k,opening=setting(f)
    values=aperture(count or (k*spec.base),opening if angle is None else angle, f in EXACT or f>=2598)
    return tuple(((f+t+1.e-8)/60.,w,q)for t,w,q in values)

class Camera(Movie):
    def __init__(self,spec,shutter=1):
        super().__init__(spec.width,spec.scale,spec.detail)
        self.spec=spec
        self.method=shutter
        self.paper_scale=2416./1920.
        if shutter:
            self.compile('resolve',LINEAR)
            self.compile('flat',GAMMA)
        self.guardrail()
    def guardrail(self):
        # Account for the caster mip chain in addition to the owned buffers.
        mem=self.alloc+int(768*768*4*.334)
        if mem>177000000:raise MemoryError(mem)
        self.memory=mem
        return mem
    def integrate(self,series):
        g=self.gl
        self.integrated.clear(.0,.0,.0,.0)
        scale=1920./self.render_size[0]
        for now,gain,pt in series:
            self.jitter=(pt[0]*scale,pt[1]*scale)
            self.now=now
            self.window=REGION
            self.stage(now)
            assert not self.draw.batch
            g.disable(gl.DEPTH_TEST)
            g.enable(gl.BLEND)
            g.blend_func=gl.ONE,gl.ONE
            self.full('resolve',self.integrated,(('frame',self.units['image']),),gain=gain,
                      taps=(1./self.render_size[0],1./self.render_size[1]))
            g.disable(gl.BLEND)
        self.full('flat',self.output,(('frame',self.units['sum']),))
        self.guardrail()
        return self.output.read(components=3,alignment=1)
    def expose(self,f,count=None,angle=None):
        return self.integrate(schedule(f,self.spec,count,angle))
    def picture(self,f,count=None,angle=None):
        return Image.frombytes('RGB',self.size,self.expose(f,count,angle))
    def finish(self):
        if self.gl.error!='GL_NO_ERROR':raise RuntimeError('GL failed')
        self.gl.finish()
        self.gl.release()

def expense(name,spec):
    room()
    start=time.perf_counter()
    cam=Camera(spec)
    # Isolated stage priming. No adjacent frames, frame dump or moving picture.
    for f in (2073,1843,236,863,963,2477):cam.expose(f,1)
    overhead=time.perf_counter()-start
    costs=[]
    sections=[]
    timing=TRACKS+[(2700,0,0,'')]
    for (a,n,angle,description),(b,*_)in zip(timing,timing[1:]):
        room()
        f=round(mix(a,b,.45634))
        point=time.perf_counter()
        buf=cam.expose(f)
        elapsed=time.perf_counter()-point
        costs.append((f,elapsed))
        sections.append(dict(frame=f,duration=b-a,shutter=angle,samples=n*spec.base,
                name=description,seconds=round(elapsed,6),projection=round(elapsed*(b-a),3)))
    total=sum(q['projection']for q in sections)
    print(name,'projected seconds from sparse poses',round(total,1),'setup',round(overhead,1),
          'avg sub-samples',sum(q['duration']*q['samples']for q in sections)/2700.,'buffers',cam.memory,flush=True)
    records=sorted(sections,key=lambda p:-p['projection'])
    print('highest',[(q['name'],round(q['projection'],2))for q in records[:7]])
    save(SEE/('timings-'+name+'.json'),dict(spec=vars(spec),overhead=overhead,keyposes=sections,projected=total,alloc=cam.memory))
    cam.finish()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--cost',choices=tuple(FORMATS),required=True)
    x=p.parse_args()
    expense(x.cost,FORMATS[x.cost])
