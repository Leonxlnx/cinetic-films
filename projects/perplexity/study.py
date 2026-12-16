"""Inside the film. Geometry, the clock measured along the actual ray paths,
three lenses, and typesetting in the gap between the incident and return rays.
"""
from frame import *
import computer as comp

EARLY=1186
FIRST=1355
INNER=1387
SECOND=1418
ANGLED=1387
READ=1482
CONTROL=1588
DARK=1798
RETURN=1862
PHI=.814
POLISH=1.72
NW=1.334
START_NM=comp.DEFAULT_DEPTH
END_NM=comp.MIN_DEPTH

def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def add(a,b):return a[0]+b[0],a[1]+b[1]
def sub(a,b):return a[0]-b[0],a[1]-b[1]
def times(a,k):return a[0]*k,a[1]*k
def unit(a):return times(a,1./hypot(*a))
def reflect(i,n):
    return sub(i,times(n,2.*dot(n,i)))
def refract(i,n,eta):
    d=dot(n,i)
    det=1.-eta*eta*(1.-d*d)
    if det<0:return (0.,0.)
    return sub(times(i,eta),times(n,eta*d+sqrt(det)))
def roots(o,dir,r):
    a=sub(o,(0.,1.))
    b=dot(a,dir)
    q=sqrt(max(0.,b*b+r*r-dot(a,a)))
    return -b-q,-b+q
@dataclass(frozen=True)
class OpticalPath:
    a:tuple
    b:tuple
    c:tuple
    source:tuple
    first:tuple
    second:tuple
    through:tuple
    leg1:float
    leg2:float
    @property
    def delay(self):return NW*(self.leg1+self.leg2)

def gap(nm,mag):
    # Same radial exaggeration as optics setup in study.glsl.
    return .000002+mag*(nm/620.)*.084

def solve(nm=START_NM,mag=1.,angle=PHI):
    h=gap(nm,mag)
    center=(0.,1.)
    a=(0.,0.)
    incoming=sin(angle),cos(angle)
    normal1=(0.,-1.)
    first=reflect(incoming,normal1)
    wet=refract(incoming,normal1,1./NW)
    l1=roots(a,wet,1.-h)[0]
    b=times(wet,l1)
    normal2=unit(sub(b,center))
    wet2=reflect(wet,normal2)
    l2=roots(b,wet2,1.)[1]
    c=add(b,times(wet2,l2))
    normal3=unit(sub(c,center))
    second=refract(wet2,times(normal3,-1.),NW)
    through=refract(wet,normal2,NW)
    return OpticalPath(a,b,c,times(incoming,-1.),first,second,through,l1,l2)

SPEED=solve().delay/(SECOND-FIRST)
def propagation(f):
    return max(-1.6,min(1.62,(f-FIRST)*SPEED))

def thickness(f):
    return keys(f,[
        (1588.,620.,(.47,.02,.28,1.)),
        (1651.,451.,(.32,.08,.3,1.)),
        (1698.,222.,(.43,.01,.46,1.)),
        (1749.,117.,(.43,.0,.53,.77)),
        (1788.,51.,(.36,.44,.55,.95)),
        (1803.,4.)])
def depth_variation(f,nm):
    # The patch near measurement becomes homogeneous when close to black.
    return (.65+.29*smooth(f,1186.,1292.))*(.48+.52*smooth(f,1684.,1513.))*smooth(nm,4.,270.)

@dataclass(frozen=True)
class Lens:
    x:float
    y:float
    r:float
    pitch:float
    yaw:float
    roll:float
    level:float
    mag:float
    angle:float=PHI
    def project_vector(self,v):
        x=v[0]*cos(self.yaw)
        y=v[1]*cos(self.pitch)-v[0]*sin(self.yaw)*sin(self.pitch)
        return self.r*(x*cos(self.roll)-y*sin(self.roll)),self.r*(x*sin(self.roll)+y*cos(self.roll))
    def point(self,p):return add((self.x,self.y),self.project_vector(p))
    def intercept(self,p,dir,y):
        a,b=self.point(p)
        dx,dy=self.project_vector(dir)
        return a+dx*(y-b)/dy

def camera(f):
    if f<ANGLED:
        settle=curve(f,1186.,1378.,(.16,.47,.42,.99))
        q=smooth(f,1186.,1351.)
        position=curve(f,1186.,1370.,(.29,.31,.29,1.))
        return Lens(
            mix(960.,866.,position),
            mix(506.,595.,settle),
            mix(1591.,2371.,settle),
            mix(.616,.379,settle),
            .014+.25*sinc(f,1186.,1377.,1.23)-.134*q,
            -.128*sinc(f,1186.,1386.,1.14),
            mix(.018,.112,position),
            mix(.391,1.,curve(f,1186.,1319.,(.31,.09,.16,1.))))
    if f<READ:
        # The second contact gets the closest lens. Move with the pulse.
        q=curve(f,1387.,1482.,(.13,.21,.23,.91))
        return Lens(
            mix(783.923,635.,q),
            mix(464.361,526.,q),
            mix(3812.,3596.,q),
            mix(.199,.237,q),
            mix(-.438,-.276,q),
            mix(-.063,.045,q),
            mix(.123,.18,q),1.)
    q=curve(f,1482.,1674.,(.21,.57,.34,1.))
    closing=curve(f,1693.,1817.,(.43,.012,.27,1.))
    return Lens(
        mix(911.,942.,q)+18.*closing,
        mix(631.,655.,q)-31.*closing,
        mix(2290.,2237.,q)+72.*closing,
        mix(.419,.361,q)-.033*closing,
        mix(.069,-.041,q)+.041*closing,
        mix(-.027,.001,q)-.001*closing,
        mix(.193,.231,q)-.038*closing,
        1.)

def optics(f,cam=None):
    if cam is None:cam=camera(f)
    nm=thickness(f)
    t=3.13+(f-1186.)/60.*.181
    variation=depth_variation(f,nm)
    return dict(center=(cam.x,cam.y),radius=cam.r,pose=cam.pitch,azimuth=cam.yaw,squeeze=cam.roll,time=t,
                light=cam.level,shift=0.,seed=1,style=0,exposure=.985,polish=POLISH,
                control=(nm,cam.mag,propagation(f),1.),
                extra=(1.,variation,cam.angle,0.))

# The incoming and reflected rays define a live V-shaped type mask.
BASE='Two reflections'
REST='can cancel.'
FULL=BASE+' '+REST
PSIZE=68.
PWT=450
PLS=-.024
P_Y=178.
P_X=960.
BW=width(BASE,PSIZE,PWT,PLS)
FW=width(FULL,PSIZE,PWT,PLS)
OFF1=letter_x(BASE,'reflections',PSIZE,PWT,PLS)
OFF2=letter_x(FULL,REST,PSIZE,PWT,PLS)
def cavity(cam,ray,y):
    return cam.intercept(ray.a,ray.source,y),cam.intercept(ray.a,ray.first,y)

def limits(cam,ray,y,pad=43.):
    a,b=cavity(cam,ray,y)
    return a+pad,b-pad

def captions(c,f,cam,nm):
    if f<1494:return
    q=curve(f,1634.,1706.,(.42,.01,.22,1.))
    x0=mix(P_X-.5*BW,P_X-.5*FW,q)
    ray=solve(nm,cam.mag,cam.angle)
    upper=P_Y-65.
    lower=P_Y+66.
    x1,x2=limits(cam,ray,upper)
    x3,x4=limits(cam,ray,lower)
    front=sk.Path()
    front.moveTo(x1,upper)
    front.lineTo(x2,upper)
    front.lineTo(x4,lower)
    front.lineTo(x3,lower)
    front.close()
    with stencil(c,front):
        u=curve(f,1499.,1540.,(.19,.62,.22,1.))
        v=curve(f,1494.,1552.,(.17,.57,.21,1.))
        w=curve(f,1648.,1719.,(.23,.52,.18,1.))
        ax=limits(cam,ray,P_Y)
        left=mix(ax[0]-171.,x0,u)
        right=mix(ax[1]+98.,x0+OFF1,v)
        tail=mix(ax[1]+72.,x0+OFF2,w)
        txt(c,'Two',left,P_Y+14.*(1.-u),PSIZE,SNOW,PWT,ls=PLS)
        txt(c,'reflections',right,P_Y+22.*(1.-v),PSIZE,SNOW,PWT,ls=PLS)
        if f>=1648.:txt(c,REST,tail,P_Y+17.*(1.-w),PSIZE,SNOW,PWT,ls=PLS)

def controls(c,f,cam,nm):
    if f<1524:return
    a=curve(f,1524.,1568.,(.27,.47,.21,1.))
    press=watch(f,1578.,1596.,1803.,1816.)
    x,y=744.,975.+41.*(1.-a)
    with crop(c,180.,862.,1050.,144.):
        comp.slider(c,x,y,nm,smooth(f,1524.,1551.),press,.976,f,reading=thickness(round(f)))
def draw(s):
    f=s.f
    cam=camera(f)
    nm=thickness(f)
    c=s.take('study',**optics(f,cam))
    captions(c,f,cam,nm)
    controls(c,f,cam,nm)

def inspect():
    ray=solve()
    print('optical speed',SPEED,'first',FIRST,'inner',FIRST+ray.leg1*NW/SPEED,'second',FIRST+ray.delay/SPEED,'word widths',BW,FW)
    for f in (1186,1218,1260,1313,1355,1386,1387,1418,1450,1481,1482,1524,1588,1651,1707,1750,1794,1803,1861):
        cam=camera(f)
        nm=thickness(f)
        path=solve(nm,cam.mag)
        a,b,d=[cam.point(q) for q in (path.a,path.b,path.c)]
        eyes=limits(cam,path,209.)
        goal=BW if f<1634 else FW
        space=(round(960.-.5*goal-eyes[0]),round(eyes[1]-960.-.5*goal))
        through=cam.intercept(path.b,path.through,975.)
        print('%4d %5.1f nm'% (f,nm),'ray taps',[(round(x),round(y)) for x,y in (a,b,d)],'caption margins',space,'transmit',round(through))
    print('digits',[width(str(i),36.,453) for i in range(10)])
if __name__=="__main__":
    inspect()
