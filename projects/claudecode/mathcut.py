"""Music and camera coordinates. Time in 60ths, lengths in native pixels."""
from source import *
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos, tan, pi, tau, radians, sqrt, exp, hypot, atan2

W,H=1920,1080
X,Y=W/2,H/2
FPS=60
SR=48000
SPF=SR//FPS
FRAMES=2700
DURATION=45
SAMPLES=FRAMES*SPF
CORAL='D97757'
GRAPH='211F1F'
PAPER='F8F6F0'
BONE='F5F1E9'
INK='242321'
MID='8E8983'
EMBER='EA7150'
FLAME='FF8A61'
CLAY='CD6043'
RUST='834431'

def clamp(a,b=0,c=1):return min(c,max(b,a))
def unit(a,b,t):return clamp((t-a)/(b-a))
def lerp(a,b,p):return a+(b-a)*p
def smooth(p):return p*p*(3-2*p)
def quinto(p):return p**3*(10+p*(6*p-15))
def ramp(a,b,t):return smooth(unit(a,b,t))
def velvet(a,b,t):return quinto(unit(a,b,t))
def fall(a,b,t,n=3):return 1-(1-unit(a,b,t))**n
def rise(a,b,t,n=3):return unit(a,b,t)**n
def wind(a,b,t,p=.36,n=2.6):
    """Accelerate smoothly to a chosen apex then carry the speed out to rest."""
    x=unit(a,b,t)
    if x<p:return p*(x/p)**n
    return 1-(1-p)*((1-x)/(1-p))**n

@lru_cache(maxsize=64)
def shoulder(p,n,r):
    """C2 join at a speed maximum with the prescribed acceleration on each side."""
    assert 0<r<min(p,1.-p)
    span=2.*r
    a,b=1.-r/p,1.-r/(1.-p)
    q0=p*a**n
    q1=n*a**(n-1.)*span
    q2=.5*n*(n-1.)/p*a**(n-2.)*span**2
    distance=1.-(1.-p)*b**n-q0-q1-q2
    speed=n*b**(n-1.)*span-q1-2.*q2
    acceleration=-n*(n-1.)/(1.-p)*b**(n-2.)*span**2-2.*q2
    return (q0,q1,q2,10.*distance-4.*speed+.5*acceleration,
            -15.*distance+7.*speed-acceleration,6.*distance-3.*speed+.5*acceleration)

def rounded(a,b,t,p=.36,n=2.6,frames=0.):
    """Round only the interval around maximum speed. Keep both ends unchanged."""
    x=unit(a,b,t)
    r=frames/(b-a)
    if abs(x-p)>=r:return wind(a,b,t,p,n)
    u=(x-p+r)/(2.*r)
    a0,a1,a2,a3,a4,a5=shoulder(p,n,r)
    return a0+u*(a1+u*(a2+u*(a3+u*(a4+u*a5))))
def crest(a,b,c,t):return ramp(a,b,t)*ramp(c,b,t)
def visible(t,a,b,c,d):return ramp(a,b,t)*ramp(d,c,t)
def move(t,*keys):
    if t<keys[0][0]:return keys[0][1]
    for i in range(len(keys)-1):
        a,b=keys[i:i+2]
        if a[0]<=t<=b[0]:
            f=b[2] if len(b)>2 else ramp
            return lerp(a[1],b[1],f(a[0],b[0],t))
    return keys[-1][1]
def velocity(fn,t,shutter=.38):
    return fn(t+shutter*.5)-fn(t-shutter*.5)
def movement(fn,t,shutter=.38):
    front=fn(t-shutter*.5)
    back=fn(t+shutter*.5)
    return tuple(q-p for p,q in zip(front,back))

@lru_cache(maxsize=256)
def unhex(value):
    value=value.lstrip('#')
    if len(value)==3:value=''.join(c*2 for c in value)
    return tuple(int(value[k:k+2],16)/255 for k in (0,2,4))
def rgb(value):return unhex(value) if isinstance(value,str) else value
def mix(a,b,x):
    v,w=rgb(a),rgb(b)
    return tuple(lerp(v[i],w[i],x) for i in range(3))

@dataclass(frozen=True)
class Plane:
    """Homography from the undeformed drawing into a pinhole camera.

    Origin P and its tangent vectors are homogeneous 3D points in screen space.
    Multiplication happens before perspective division. Subcontrols printed on
    a moving surface have exactly the same vanishing point as their substrate.
    """
    p:tuple=(0.,0.,1.)
    a:tuple=(1.,0.,0.)
    b:tuple=(0.,1.,0.)

    def raw(self,x=0.,y=0.):
        p,a,b=self.p,self.a,self.b
        return (p[0]+a[0]*x+b[0]*y,p[1]+a[1]*x+b[1]*y,p[2]+a[2]*x+b[2]*y)
    def __call__(self,x=0.,y=0.):
        u,v,w=self.raw(x,y)
        return (u/w,v/w)
    def shift(self,x,y):
        return Plane(self.raw(x,y),self.a,self.b)
    def basis(self,xx,xy,yx,yy,x=0.,y=0.):
        def join(a,b):return tuple(q*a+r*b for q,r in zip(self.a,self.b))
        return Plane(self.raw(x,y),join(xx,xy),join(yx,yy))
    def scaled(self,s,t=None):
        t=s if t is None else t
        return self.basis(s,0.,0.,t)
    def rotate(self,degrees):
        s,c=sin(radians(degrees)),cos(radians(degrees))
        return self.basis(c,s,-s,c)

flat=Plane()

def stage(x=X,y=Y,z=1.,yaw=0,pitch=0,roll=0,focus=1900.,ox=X,oy=Y,aspect=1.):
    """Positive yaw puts the right edge farther from the lens."""
    if yaw==0 and pitch==0 and roll==0:
        return Plane((x-z*ox,y-z*oy*aspect,1.),(z,0.,0.),(0.,z*aspect,0.))
    u,v,w=map(radians,(yaw,pitch,roll))
    cu,su,cv,sv,cw,sw=cos(u),sin(u),cos(v),sin(v),cos(w),sin(w)
    def axis(q,r,s,sz=z):
        d=s*sz/focus
        return ((q*cw-r*sw)*sz+x*d,(q*sw+r*cw)*sz+y*d,d)
    right=axis(cu,0,su)
    down=axis(-su*sv,cv,cu*sv,z*aspect)
    return Plane((x,y,1.),right,down).shift(-ox,-oy)

