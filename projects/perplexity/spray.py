"""A 3D instability model coupled to the exact spectral shell rupture.

Each source follows a specific azimuth on the moving cap. Attached strands
pinch at a finite age. Detached beads leave in the tangent/normal frame of
that same point. Distances are in initial bubble radii, and the independent
variable is rim travel (radians), not the shutter frame number.
"""
from machine import *
from dataclasses import dataclass
from math import sin,cos,tan,pi,exp,sqrt,hypot
from functools import lru_cache
import random
import numpy as np
import moderngl as gl
from paper import smooth,sat,mix,norm

@dataclass(frozen=True,slots=True)
class Axis:
    x:float
    y:float
    z:float
    def __add__(a,b):return Axis(a.x+b.x,a.y+b.y,a.z+b.z)
    def __sub__(a,b):return Axis(a.x-b.x,a.y-b.y,a.z-b.z)
    def __mul__(a,k):return Axis(a.x*k,a.y*k,a.z*k)
    __rmul__=__mul__
    def length(a):return sqrt(a.x*a.x+a.y*a.y+a.z*a.z)
    def unit(a):return a*(1./max(1e-8,a.length()))
    def cross(a,b):return Axis(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x)
    def tuple(a):return a.x,a.y,a.z

@dataclass(frozen=True,slots=True)
class Frame3:
    p:Axis
    t:Axis
    v:Axis
@dataclass(frozen=True,slots=True)
class Seed:
    alpha:float
    phi:float
    age:float
    size:float
    forward:float
    normal:float
    side:float
    drag:float
    limit:float
    shimmer:float
    tag:int

FIRST=2420.
LAST=2540.
HOLD=2584.
TAPER=2588.
AIM=(-.17,-.495)
S=Axis(*AIM,sqrt(1.-AIM[0]**2-AIM[1]**2)).unit()
A=S.cross(Axis(0,1,0)).unit()
B=A.cross(S).unit()
def travel(f):
    """Slightly faster in the thinner cap, slower on the wet side."""
    if f<FIRST:return 0.
    if f>LAST:return pi+(f-LAST)*pi*.0085
    x=(f-FIRST)/(LAST-FIRST)
    p=x+.064*sin(pi*x)+.017*sin(2.*pi*x)
    return p*pi

def jitter(phi,theta):
    # This matches the advancing() function in orb.glsl term by term.
    h=sin(phi*21.+theta*2.4)+.47*sin(phi*47.-theta*9.)+.31*cos(phi*83.+theta*3.8)
    env=sin(theta)*smooth(theta,0.,1.04)
    m=sin(phi*5.-3.4*theta)+.36*cos(phi*9.+theta*3.4)
    return .012*env*h+.021*sin(theta)*m

@lru_cache(maxsize=2400)
def along(phi,theta):
    u=A*cos(phi)+B*sin(phi)
    v=A*(-sin(phi))+B*cos(phi)
    a=theta-jitter(phi,theta)
    p=S*cos(a)+u*sin(a)
    t=S*(-sin(a))+u*cos(a)
    return Frame3(p,t,v)

def release_schedule(seed=72):
    r=random.Random(seed)
    seeds=[]
    def emit(alpha,phi,size,tag,width):
        forward=r.uniform(.41,1.04)
        normal=r.uniform(.035,.65)*(1. if r.random()>.29 else -1.)
        side=r.uniform(-.13,.13)
        el=r.uniform(.098,.253)
        limit=r.uniform(.91,2.14)
        bright=r.uniform(.76,1.52)
        seeds.append(Seed(alpha,phi,el,size,forward,normal,side,.135+.041/max(.05,size*500.),limit,bright,tag))
        count=r.randint(2,5) if size>.005 else r.randint(1,3)
        for k in range(count):
            frac=r.uniform(.25,.57)
            a=alpha+r.uniform(-.033,.083)
            pp=phi+r.gauss(.0,width)
            seeds.append(Seed(a,pp,el*r.uniform(.67,1.23),size*frac,
                         forward+r.uniform(-.29,.34),normal+r.uniform(-.24,.39),side+r.uniform(-.1,.1),
                         r.uniform(.37,.84),limit*r.uniform(.43,.88),r.uniform(.61,1.33),-tag))
    # Instabilities on groups of azimuths. A quiet beginning, the fastest
    # breakup of the wet rim around the equator, then a short final crown.
    for j in range(66):
        a=(.081+.781*r.betavariate(1.41,1.64))*pi
        phi=(2.*pi*j-2.4*a)/21.+r.uniform(-.053,.053)
        phi=(phi+pi)%(2*pi)-pi
        rad=(.0023+.0072*r.random()**2)*(.73+.24*sin(a))
        emit(a,phi,rad,j+1,.012)
    for j in range(16):
        a=r.uniform(.84,.988)*pi
        phi=2.*pi*(j+r.uniform(-.4,.4))/16.
        emit(a,phi,r.uniform(.0028,.0091),91+j,.028)
    return sorted(seeds,key=lambda s:s.alpha)

@dataclass(frozen=True,slots=True)
class Bead:
    seed:Seed
    launch:Axis
    v:Axis
    def point(self,d):
        # Aerodynamic drag over the few remaining milliseconds. The small
        # vertical term follows a 21 mm bubble retracting at about 4 m/s.
        k=self.seed.drag
        ds=(1.-exp(-k*d))/k
        p=self.launch+self.v*ds
        return Axis(p.x,p.y+.0064*d*d,p.z)

@lru_cache(maxsize=1)
def population():
    points=[]
    for seed in release_schedule():
        axis=along(seed.phi,seed.alpha)
        v=axis.t*seed.forward+axis.p*seed.normal+axis.v*seed.side
        points.append(Bead(seed,axis.p,v))
    return points

def capsule(p,q,r0,r1,opacity,coc,power,kind,flash):
    return (*p.tuple(),*q.tuple(),r0,r1,opacity,coc,power,kind,flash,0.)
def projected(f,base):
    angle=travel(f)
    if angle<=.0 or f>=HOLD:return []
    r=base['radius']
    cx,cy=base['center']
    sx=1.+base.get('squeeze',0.)
    sy=1.-1.8*base.get('squeeze',0.)
    dt=(travel(f+.5)-travel(f-.5))*.34
    end=smooth(f,TAPER-1.,LAST+4.)
    focus=.56*cos(min(pi,angle))+.142
    def proj(p):return Axis(cx+r*sx*p.x,cy+r*sy*p.y,p.z)
    vertices=[]
    for bead in population():
        s=bead.seed
        d=angle-s.alpha
        if d<-.009:break
        if d>s.limit:continue
        opacity=smooth(d,-.009,.041)*smooth(d,s.limit,s.limit*.54)*end
        if opacity<.012:continue
        tip=bead.point(max(0.,d))
        p=proj(tip)
        if p.x< -26. or p.x>1946. or p.y< -26. or p.y>1106.:continue
        depth=abs(tip.z-focus)
        coc=min(5.2,.17+depth*depth*1.52)
        shimmer=.64+.36*sin(7.*s.phi+3.16*angle)**2
        k=1.21*s.size*r*(.52+.48*smooth(d,0.,s.age))
        spin=cos((d-s.age)*23.+s.phi)*exp(-max(.0,d-s.age)*4.)
        k*=1.+.13*spin
        line=proj(bead.point(max(.0,d+dt*.5)))
        tail=proj(bead.point(max(.0,d-dt*.5)))
        # Brief ligaments, with a bright tip and capillary pinch at the neck.
        if d<1.38*s.age and angle<pi and s.tag>0:
            adv=along(s.phi,angle)
            q=proj(adv.p)
            frac=d/s.age
            k0=max(.19,k*.41)
            pinch=smooth(frac,.39,1.)
            trunk=adv.p+(tip-adv.p)*(.37+.17*pinch)
            trunk=trunk+adv.v*(.0047*sin(d*13.+s.phi)) + adv.p*(.0028*sin(frac*pi))
            u=proj(trunk)
            width=.71+.31*shimmer
            if frac<1.:
                vertices.append(capsule(q,u,k0*width,k0*(1.-.91*pinch),
                                opacity*.86,coc*.54,s.shimmer,.97,shimmer))
            z=sat((frac-1.)/.38)
            u=u+(p-u)*z
            vertices.append(capsule(u,p,k0*(1.-.77*pinch),k0*.89,
                            opacity*(1.-z)*.97,coc*.71,s.shimmer,.91,shimmer))
        energy=(1.-.48*depth/(1.+depth))*(.92+.19*shimmer)
        spread=hypot(line.x-tail.x,line.y-tail.y)
        aperture=min(1.,(2.*k+.91)/(spread+1.e-6))
        vertices.append(capsule(tail,line,k,k*(.89+.12*spin),opacity*energy*aperture,
                        coc,s.shimmer,0.,shimmer))
    return vertices

class Spray:
    def __init__(self,stage):
        self.c=c=stage.ctx
        self.p=p=c.program(vertex_shader=(P/'spray.vert').read_text(encoding="utf-8-sig"),
                           fragment_shader=(P/'spray.frag').read_text(encoding="utf-8-sig"))
        self.vbo=c.buffer(reserve=2048*14*4,dynamic=True)
        self.va=c.vertex_array(p,[(self.vbo,'3f 3f 4f 4f /i','origin','finish','optics','liquid')])
    def draw(self,f,base,width):
        data=projected(f,base)
        if not len(data):return
        a=np.array(data,dtype='f',order='C')
        self.vbo.write(a.tobytes())
        e=base.get('squeeze',0.)
        params=dict(viewport=(1920.,1080.),pixel=1920./width,phase=travel(f),radius=float(base['radius']),
                    center=base['center'],pole=S.tuple(),stretch=(1.+e,1.-1.8*e))
        for k,v in params.items():
            if k in self.p:self.p[k].value=v
        c=self.c
        c.enable(gl.BLEND)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.va.render(mode=gl.TRIANGLES,vertices=6,instances=len(data))
        c.disable(gl.BLEND)
    def close(self):
        self.va.release()
        self.vbo.release()
        self.p.release()

if __name__=="__main__":
    print('spray events',len(population()))
    base=dict(center=(960.,540.),radius=412.,squeeze=0.)
    for f in (2419,2420,2426,2432,2450,2474,2496,2514,2530,2540,2558,2570,2580,2586,2588):
        a=projected(f,base)
        n=sum(int(u[11]==0) for u in a)
        m=max([u[8] for u in a] or [0.])
        print(f,round(travel(f)/pi,3),n,'beads',len(a)-n,'threads',round(m,3))
