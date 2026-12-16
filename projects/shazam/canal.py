"""Two channels rise along the curves of the button and take the camera out to sea."""
from phone import *
from dataclasses import replace
from rhythm import glazed
from scipy.interpolate import CubicSpline,PchipInterpolator
R=34.697/108.
WIDTH=11.254/108.
BEND=pi*R
START=-35.206/108.
END=BEND+14.167/108.
def centerline(s):
    s=np.asarray(s)
    a=np.clip(s/R,0.,pi)
    x=-R*np.sin(a)-np.minimum(.0,s)+np.maximum(.0,s-BEND)
    y=R*np.cos(a)
    cx=(x-y)/np.sqrt(2.)-17.442/108.
    cy=(x+y)/np.sqrt(2.)+7.200/108.
    tx=-(np.cos(a)-np.sin(a))/np.sqrt(2.)
    ty=-(np.cos(a)+np.sin(a))/np.sqrt(2.)
    return cx,cy,tx,ty
def channel(g):
    # Chart coordinates use arc length, rounded shoulder width and height.
    arc=np.linspace(START-WIDTH,END+WIDTH,331)
    outer=np.linspace(.0,.79,7)
    a=np.linspace(0.,pi/2.,9)[1:8]
    lip=[(-1.,z,0.) for z in outer]
    lip+=[(-.866-.134*cos(t),.79+.21*sin(t),t*2./pi) for t in a]
    crest=[(x,1.,1.) for x in np.linspace(-.866,.866,24)]
    ring=lip+crest+[(-x,y,t) for x,y,t in lip[::-1]]
    s=np.repeat(arc,len(ring))
    x,y,v=np.tile(ring,(len(arc),1)).T
    grid=np.stack((s,x,y,v),axis=1)
    I=np.arange(len(s)).reshape(len(arc),len(ring))
    first=I[:-1,:-1].ravel()
    ids=first[:,None]+np.array([0,len(ring),1,len(ring),len(ring)+1,1])
    return g.buffer(np.asarray(grid,'f')),g.buffer(np.asarray(ids,'i'))
def fly(k,points):
    return tuple(map(float,k(points)))
# The long lens moves to arm's length before switching to a wide lens
# within the width of one stroke. Knots are absolute beats.
GUIDE=np.array([
# b             eye                     look at                  HFOV   roll
 [19.08,   -.071,.734,5.91,        .005,.417,.0,                   50.,1.14],
 [19.337,   .11,.398,5.58,         .00,.362,.038,                  50.,-.87],
 [19.72,    .426,-.68,3.54,       -.045,.132,.095,                 50.,-7.81],
 [20.016,   .55,-1.05,2.52,       -.032,.015,.103,                 50.,-8.3],
 [20.47,    .288,-1.117,2.30,     -.03,.0,.124,                    50.,-5.8],
 [20.983,  -.128,-1.23,2.158,     -.012,.003,.138,                 50.,2.34],
 [21.37,   -.624,-1.341,1.836,    -.018,-.003,.158,                50.,7.14],
 [21.785,  -.91,-1.266,1.318,     -.111,.002,.166,                 51.,4.11],
 [22.174,  -.852,-.774,.894,      -.263,.023,.163,                 54.,-2.6],
 [22.512,  -.6,-.424,.561,        -.421,.073,.202,                 59.,-9.73],
 [22.855,  -.487,-.139,.399,      -.484,.136,.213,                 66.,-11.24],
 [23.106,  -.484,-.016,.364,      -.418,.19,.199,                  70.,-4.1],
 [23.33,   -.467,.108,.337,       -.284,.315,.201,                 73.,5.46],
 [23.63,   -.356,.288,.296,       -.054,.536,.219,                 74.,12.51],
 [24.,     -.17,.495,.275,         .11,.719,.241,                  72.,14.18]
])
SPLINE=PchipInterpolator(GUIDE[:,0],GUIDE[:,1:],axis=0)
def current(b):
    ref=incoming(b)
    if b<RISE-.11:return ref
    value=SPLINE(clip((b-19.08)/(24.-19.08))*(24.-19.08)+19.08)
    weight=ease(b,19.05,19.344)
    air=ease(b,19.41,19.991)*(1.-ease(b,21.547,22.58))
    raw=np.array(ref.camera)*(1.-weight)+value[:3]*weight
    raw[2]+=.517*air+.056*gauss(b,23.29,.408)
    cam=tuple(raw)
    aim=np.array(ref.aim)*(1.-weight)+value[3:6]*weight
    aim[1]-=.081*air
    aim=tuple(aim)
    room=look(cam,aim)
    horizon=unit(np.cross([0.,0.,1.],room[:,2]))
    desired=math.degrees(math.atan2(horizon@room[:,1],horizon@room[:,0]))-13.4
    banking=mix(mix(ref.roll,float(value[7]),weight),desired,ease(b,22.616,23.113))
    lift=ease(b,19.256,19.951)
    height=.165+.075*gauss(b,20.05,.268)+.053*gauss(b,21.04,.218)+.041*ease(b,21.95,23.)
    run=ease(b,19.06,20.21)
    hand=ease(b,22.59,23.931)
    surge=(lift,height,run,hand)
    return replace(ref,camera=cam,aim=aim,lens=float(value[6]),roll=banking,surge=surge)
@lru_cache(maxsize=1)
def fountain():
    rng=np.random.default_rng(8145)
    n=914
    arm=np.where(rng.uniform(size=n)>.427,1.,-1.)
    place=np.clip(rng.uniform(-.478,1.264,size=n),START,END)
    speed=rng.uniform(.36,1.2,size=n)
    time=rng.choice([19.704,20.956,21.72,22.35,22.934,23.364],n,p=[.24,.24,.14,.12,.13,.13])
    time+=rng.standard_normal(size=n)*.136
    close=time>22.023
    arm[close]=1.
    place[close]=np.clip(.375-(time[close]-22.21)*.481+rng.standard_normal(size=close.sum())*.197,START,END)
    cx,cy,tx,ty=centerline(place)
    normal=rng.choice([-1.,1.],n)
    r=rng.uniform(.044,.094,size=n)*normal
    x=(cx-r*ty)*arm;y=(cy+r*tx)*arm
    side=rng.uniform(.031,.467,size=n)*normal
    axis=rng.uniform(-.59,.188,size=n)
    vx=(tx*axis-ty*side)*arm;vy=(ty*axis+tx*side)*arm
    radius=rng.uniform(.0011,.0032,size=n)+rng.uniform(size=n)**5*.0054
    return np.stack((time,x,y,vx,vy,speed,radius),axis=1)
def plumes(b):
    time,x,y,vx,vy,h,r=fountain().T
    t=(b-time)*BEAT
    z=.168+h*t-2.136*t*t
    m=(t>.0)&(z>.0)&(t<.62)
    opacity=np.clip(t*16.,.0,.95)*np.clip(z*19.,.0,1.)*soft(b,23.96,23.63)
    return np.stack((x+vx*t,y+vy*t,z,r,.947-.077*np.abs(h-4.272*t),opacity,np.ones_like(t)),axis=1)[m].astype('f')
def tracks(b,plan,shot,fraction):
    # Integrate each drop across just the band of time assigned to this
    # subexposure. Express the closing transform in the opening camera.
    data=plumes(b)
    if not len(data):return data
    drift=np.zeros((len(data),3))
    if b<22.02:return np.column_stack((data,drift)).astype('f')
    time,x,y,vx,vy,h,r=fountain().T
    t=(b-time)*BEAT
    z=.168+h*t-2.136*t*t
    m=(t>.0)&(z>.0)&(t<.62)
    dt=fraction/FPS
    travel=np.stack((vx,vy,h-4.272*t-2.136*dt),axis=1)[m]*dt
    ahead=plan(b+dt/BEAT)
    initial=look(shot.camera,shot.aim,shot.roll)
    final=look(ahead.camera,ahead.aim,ahead.roll)
    pos=(data[:,:3]+travel-np.array(ahead.camera))@final
    pos[:,:2]*=tan(radians(.5*shot.lens))/tan(radians(.5*ahead.lens))
    start=(data[:,:3]-np.array(shot.camera))@initial
    drift=(pos-start)@initial.T
    return np.column_stack((data,drift)).astype('f')
class Canals(Handset):
    def __init__(self,studio,strip=None):
        super().__init__(studio,strip)
        g=self.g
        prefix=studio.common+source('hooks.glsl')+'\n'
        surface=g.program(vertex_shader=prefix.replace('#version 430','#version 430\n#define VERTEX')+source('canals.vert'),
                          fragment_shader=prefix+source('canals.frag'))
        self.vbo,self.ibo=channel(g)
        self.river=surface,g.vertex_array(surface,[(self.vbo,'4f','curve')],self.ibo)
        self.horizon,self.haze=target(g,studio.w,studio.h,depth=False)
        vert=studio.common.replace('#version 430','#version 430\n#define VERTEX\n#define FLIGHT')
        drop=g.program(vertex_shader=vert+source('splash.vert'),fragment_shader=studio.common+source('splash.frag'))
        self.drift=g.buffer(reserve=2048*10*4,dynamic=True)
        self.drops=drop,g.vertex_array(drop,[(self.drift,'4f 3f 3f/i','sphere','lean','velocity')])
        setup(surface,clouds=0,fields=1,screen=6,ocean=7,photo=8,photoB=9)
        setup(self.controls[0],ocean=7)
    def world(self,b,jitter):
        s=self.s
        shot=glazed(s,b-32.)
        s.sub(shot,0.,jitter)
        self.g.copy_framebuffer(self.haze,s.base)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=current):
        shot=plan(b)
        g=self.g;s=self.s
        if b>22.551:
            self.world(b,jitter)
        self.horizon.use(7)
        info=self.draw(shot,jitter)
        if b>19.255:
            g.copy_framebuffer(s.distort,s.base)
            s.behind.use(6)
            s.base.use()
            g.enable(gl.DEPTH_TEST)
            p,vao=self.river
            # Reuse the printed surf as glints on the rising channels.
            f=mix(126.,163.,soft(b,19.12,23.785))
            part=self.strip.bind((shot.plate,shot.plate,('spray',f)))[2]
            s.behind.use(6);self.horizon.use(7)
            setup(p,**info,photoBlend=part)
            vao.render(instances=2)
            drops=tracks(b,plan,shot,getattr(s,'exposure',weight*.416))
            if len(drops):
                g.copy_framebuffer(s.distort,s.base)
                s.base.use();s.behind.use(6)
                self.drift.write(drops)
                setup(self.drops[0],**info,plate=6)
                g.enable(gl.BLEND)
                g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
                self.drops[1].render(vertices=6,instances=len(drops))
                g.disable(gl.BLEND)
            g.disable(gl.DEPTH_TEST)
        self.accumulate(weight)
if __name__=='__main__':
    a=args([19.09,19.33,19.57,19.82,20.08,20.31,20.57,20.78,21.,21.18,21.36,21.64,21.92,22.19,22.41,22.67,22.89,23.1,23.27,23.42,23.64,23.725,23.846,24.],'run')
    reviews(Canals(Studio(a.w)),a.b,a.n,a.tag,current)

