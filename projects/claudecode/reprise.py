"""The second pickup lifts the five recorded bars into the final macro."""
from interface import *
import contours
from dataclasses import dataclass

FLASH=hit(79)
FULL=2319.

@dataclass(frozen=True)
class Cut:
    field:str='171312'
    bounce:str='41231B'
    copper:str='EF8654'
    other:str='A69180'
    white:str='FFE0B4'
    dark:str='3B1715'
    mid:str='A93A28'
    hot:str='F87550'
    lip:str='FFD6B4'
    tint:float=.46
    edge:float=2.2
    shutter:float=.328
    stock:float=.76
    pigment:float=.24
    motion:float=1.
    trim:float=1.
    art:tuple=(1.,.025,.61,1.)
    flip:float=.0

CUT=Cut()

class Transfer:
    def __init__(self,c,a):
        self.c=c
        self.a=a
        g=c.gl
        self.pr=program(g,'flat','reprise')
        self.surface=g.vertex_array(self.pr,[])
    def draw(self,pl,body,art):
        c=self.c
        c.flush()
        assert c.keep is not None
        c.tex[c.keep].use(0)
        c.tex[c.current].use(1)
        self.a.tex.use(2)
        c.current=c.spare()
        c.fbos[c.current].use()
        c.keep=None
        settings={'uPast':0,'uNew':1,'uWave':2,'uBody':body,'uArt':art,
                  'uOrigin':pl.p,'uRight':pl.a,'uDown':pl.b}
        for name,value in settings.items():self.pr[name]=value
        self.surface.render(gl.TRIANGLE_STRIP,vertices=4)

def develop(c,a,*args):
    if not hasattr(c,'transfer'):c.transfer=Transfer(c,a)
    c.transfer.draw(*args)

class Shutter:
    def __init__(self,c):
        self.c=c
        self.sh=program(c.gl,'flat','sample_motion')
        self.vao=c.gl.vertex_array(self.sh,[])
    def draw(self,t,span):
        c=self.c
        c.flush()
        assert c.keep is None
        c.tex[c.current].use(0)
        c.current=c.spare()
        c.fbos[c.current].use()
        self.sh['uPicture']=0
        self.sh['uOutput']=c.shape
        for key,f in (('uFront',t-.5*span),('uNow',t),('uBack',t+.5*span)):
            m=sample_plane(f)
            self.sh[key].write(np.asarray([m.a,m.b,m.p],dtype='f4').tobytes())
        self.vao.render(gl.TRIANGLE_STRIP,vertices=4)

def move_film(c,t,span):
    if span<.001:return
    if not hasattr(c,'acousticMotion'):c.acousticMotion=Shutter(c)
    c.acousticMotion.draw(t,span)

def drives(t):
    angle=wind(2296.,2348.,t,.377,2.77)
    arc=wind(2321.,2418.,t,.391,2.95)
    closing=wind(2409.,2478.,t,.597,2.21)
    signal=wind(2295.,2341.,t,.399,2.24)
    return angle,arc,closing,signal

def keys(t):
    m=CUT
    angle,arc,closing,signal=drives(t)
    h=201.+143.*signal+69.*arc+81.*closing
    x=X-115.*arc
    y=553.6+65.*angle+113.*arc
    half=800.+443.*signal+1381.*arc+535.*closing
    z=1.+.14*signal+.23*arc
    yaw=-4.*angle-24.*arc-3.*closing
    pitch=14.*angle+10.*arc
    roll=-1.52*angle-9.39*arc
    loft=586.*signal+554.*arc
    light=lerp(1510.,390.,wind(2293.,2415.,t,.454,2.45))+670.*wind(2418.,2500.,t,.39,2.27)
    height=wind(2296.,2324.,t,.49,2.46)
    details=640
    return dict(x=x,y=y,gap=0.,fade=.01,width=half,height=h,depth=loft,
             scale=z,pitch=pitch,roll=roll,yaw=yaw,offset=.500+.111*arc+.056*closing,
             reach=.5-.207*arc,blur=.142*angle,soften=.405*height-.158*arc,
             drift=.004*height-.267*arc,tint=m.tint,count=19,spread=326.,highlight=light,
             dark=m.dark,mid=m.mid,hot=m.hot,lip=m.lip,edge=m.edge,fiber=.31,details=details,
             decay=.18*height,variation=.62*height,flip=m.flip,bookend=1.-wind(2321.,2348.,t),
             carry=m.trim,limit=lerp(132.,4.7+14.2*ramp(2320.,2356.,t),m.trim))

def plate(opts):
    return stage(opts['x'],opts['y'],opts['scale'],opts['yaw'],opts['pitch'],opts['roll'],1970.,X,553.6)

def sample_plane(t):
    opts=keys(t)
    pitch=opts['width']/opts['reach']
    first=X+(.5-opts['offset'])*pitch
    return plate(opts).shift(first,553.6).scaled(pitch,opts['height'])

def substrate(c):
    c.world(CUT.field,CUT.bounce,lamp=(920.,586.,1160.,780.),grain=.017,shade=.09)

def ink(c,a,t,pl,width,height):
    substrate(c)
    on=wind(FLASH+1.,2312.,t,.52,2.32)
    a.ui(position_at(t),plane=pl,y=537.6,width=2.*width,height=496.,amplitude=height,
         scale='997C6D',done=CUT.copper,ahead=CUT.other,polish=.31+.44*on,
         line=.0,ruler=1.-wind(2297.,2308.,t),flag=12.,pen=4.,
         radius=1.-on,weight=.72+.249*on)

def needle(c,a,t,pl,width):
    def collapse(f):return wind(2297.,2316.,f,.52,2.62)
    tighten=collapse(t)
    span=496.*(1.-tighten)
    if span<.3:return
    change=velocity(collapse,t,.381)
    motion=(2.*width*velocity(position_at,t,.364),264.*change,-232.*change,
            velocity(lambda f:12.*(1.-collapse(f))**1.62,t,.381))
    a.ui(position_at(t),plane=pl,solo=1.,y=lerp(537.6,553.6,tighten),
         width=2.*width,height=span,pin=CUT.white,pen=4.+1.9*sin(pi*tighten),
         flag=12.*(1.-tighten)**1.62,ruler=0.,alpha=1.-ramp(2310.,2316.,t),pin_motion=motion)

def progress(t):
    return -.242+1.638*wind(FLASH+.96,FULL,t,.405,1.365)

def volume(c,a,t):
    opts=keys(t)
    pl=plate(opts)
    width,height=opts['width'],opts['height']
    if t<FULL:
        ink(c,a,t,pl,width,height)
        if t<FLASH+2.:
            needle(c,a,t,pl,width)
            return
        c.store()
    substrate(c)
    fraction=(.973-.54*ramp(2322.,2352.,t)+.19*ramp(2412.,2456.,t))*CUT.motion
    span=CUT.shutter*sqrt(max(.0,1.-fraction**2))
    contours.expose(a,keys,t,shutter=span,stock=CUT.stock,pigment=CUT.pigment)
    if t<FULL:
        phase=progress(t)
        dt=velocity(progress,t,.45)
        develop(c,a,pl.shift(X,553.6),(width,height,phase,dt),CUT.art)
        needle(c,a,t,pl,width)
    move_film(c,t,CUT.shutter*fraction)
    if t>=2303.:
        shift=wind(2317.,2366.,t,.53,2.53)
        settle=wind(2366.,2412.,t,.415,2.19)
        exit=wind(2444.,2512.,t,.38,2.35)
        f=wind(2309.,2369.,t,.407,2.45)
        c.lens((.21,1.,641.-169.*shift+113.*settle+127.*exit,11.7*f),grain=.003)

def show(c,a,t):
    import replay
    if t<=FLASH:replay.play(c,a,t)
    else:volume(c,a,t)

