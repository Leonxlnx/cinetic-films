"""The last few feet of the dolly become a tracking shot. The line signs off the film."""
from signoff import *
import taro_revision as gait

def bound(b):
    """Run up, push from the rear toe and reach with the front one.
    The jump advances through just the airborne part of one stride.
    """
    def gradient(a,c):
        x=step(b,a,c)
        return 6.*x*(1.-x)/(c-a)
    ph=b-52.+.46*ramp(b,61.42,63.15)-.92*ramp(b,63.1,64.9)
    rate=1.+.46*gradient(61.42,63.15)-.92*gradient(63.1,64.9)
    height=max(0.,1.-((b-64.)/.607)**2)**1.17
    return ph,rate,height

def running_frame(b):
    t=(b-52.)*4/7.
    pose=pulse(b,64.,.71)
    x=-349.+62.*sin(t*1.41)+87.*pose
    angle=-6.+4.*sin(t*2.7)-10.*pose
    pull=1640.*ease(b,66.86,69.34,1.76)
    return x,angle,pull

@lru_cache(maxsize=160)
def touchdown(cycle,fore,far):
    # Find this toe's reference instant even in the accelerating run-up
    # and the nearly suspended stride over the last flower.
    p=.276 if fore else .606
    t0=cycle+p+(gait.FAR_LAG if far else 0.)
    if t0<=9.42:beat=t0+52.
    elif t0>=12.44:beat=t0+52.46
    else:
        lo,hi=61.42,64.9
        for j in range(24):
            mid=.5*(lo+hi)
            if bound(mid)[0]<t0:lo=mid
            else:hi=mid
        beat=.5*(lo+hi)
    x0,a0,pull0=running_frame(beat)
    spec=gait.FORE if fore else gait.REAR
    toe=gait.toe_x(gait.cycle(spec,p),a0)
    return t0,x0,pull0,toe

def footprints(b,phase):
    x,_,pull=running_frame(b)
    planted=1.-ramp(b,67.24,67.46)
    points=[]
    for fore in (True,False):
        for far in (False,True):
            pivot=(.276 if fore else .606)+(gait.FAR_LAG if far else 0.)
            t0,x0,pull0,toe=touchdown(round(phase-pivot),fore,far)
            points.append(float(toe+(x0-x+366.52*(t0-phase)+(pull0-pull)*planted)/1.14))
    return tuple(points)

def accents(s,b,crown):
    # The three gestures we saw the illustrator draw at the beginning.
    if b<63.45 or b>64.72:return
    with s.group(*s.local(crown),s=1.94,rz=-14.):
        for j,(x,y,theta) in enumerate([(-31,0,-23),(-1,-6,-2),(26,-5,24)]):
            start=63.45+.127*j
            u=arrival(b,start,start+.18,2.1)
            drift=ease(b,64.12+.05*j,64.48+.08*j,1.65)
            if u<.015 or drift>.955:continue
            with s.group(x,y,0.,rz=theta):
                def accent(c):
                    daub(c,'M 3 39 Q 1 36 2 6 Q 1 1 5 1 Q 9 2 8 7 L 7 39 Q 6 42 3 39Z',PERSIMMON,.15)
                s.card(s.plate('pencil-accent',10.,42.,accent,scale=3.),0.,-37.*drift,0.,w=8.,h=40.*u*(1-drift),anchor=(.5,1.),o=1-ramp(drift,.66,.97))

def shadetip(c):
    for a,b,o in [(304,27,.07),(226,17,.14),(166,9,.23)]:
        c.drawOval(rect(326-a,49-b,2*a,2*b),paint(0x173E37,o,0,6.))
def chase(s,b):
    t=(b-52.)*4/7
    stage=arrival(b,52.,53.52,2.1)
    view=ease(b,53.01,55.25,2.18)
    look=ease(b,56.35,58.74,2.05)
    back=ease(b,59.86,62.24,2.15)
    breakaway=pulse(b,64.,.71)
    away=ease(b,66.86,69.34,1.76)
    phase,rate,airborne=bound(b)
    speed=374.*phase
    base,incline,pull=running_frame(b)
    dx=base+pull
    kx=397+68*sin(t*1.82)+52*breakaway+1295*away
    ky=-170+59*sin(t*1.96)-49*breakaway-357*away
    x=mix(mix(dx+116.,-8.,view),kx,look)
    y=mix(mix(88.,7.,view),ky,look)
    x=mix(x,-8.,back)
    y=mix(y,-11.,back)
    span=zoom(767.,1926.,view)
    span=zoom(span,1123.,look)
    span=zoom(span,1950.,back)
    span*=1.-.084*breakaway
    roll=-5.*(1.-view)+5.*look-6.*back+2.2*sin(1.34*t)*view
    rx=-3.+4.4*sin(t*.71);ry=-5*cos(t*.85)
    end=ramp(b,68.12,68.96)
    rx*=1.-end;ry*=1.-end;roll*=1.-end
    span=mix(span,1980.,end)
    focal=mix(1.74,1.8,end)
    s.cam(x,y,0,span=span,rx=rx,ry=ry,rz=roll,aperture=.45+.21*view-.42*end,
          focus=mix(88.,492.,end),sun=(.25+.06*end,.4+.04*end),focal=focal)
    meadow(s,t,gust=speed)
    if b<52.65:
        # Carry the actual score on the spine into the first tracking frames.
        fold=1.-ramp(b,52.,52.65)
        s.card(None,-2.5-speed*.12,-50.,-447.4,5.,974.,color=0x478E9E,o=.17*fold,cast=False,lit=.2)
        s.card(None,2.25-speed*.12,-50.,-447.2,2.5,974.,color=PULP,o=.56*fold,cast=False,lit=.2)
    marks={}
    # The compressed ink oval is present at paw contact and dissipates in the jump.
    floor=369.+15*sin(t*.86)
    shade=s.plate('ground-shadow',652,98,shadetip)
    f=(phase+.5)%1.-.5
    flying=exp(-((f+.005)/.15)**2)
    taking_off=ease(b,67.17,68.61,1.78)
    travel=footprints(b,phase)
    s.card(shade,dx,floor+5.,45.,w=467.-113*flying,o=(.86-.48*flying)*stage*(1.-.82*breakaway)*(1.-taking_off),cast=False,lit=.16)
    a=run(s,t,x=dx,y=159.,z=98.,size=1.14,angle=incline,
           phase=phase,floor=floor-125*airborne-123*taking_off,lock=stage,gaze=-5.-4*sin(t*4.2),
           markers=marks,travel=travel,suspend=airborne)
    accents(s,b,marks['crown'])
    wink=ramp(b,58.69,58.93)*(1.-ramp(b,59.19,59.46))
    k=flight(s,t,kx,ky,95.,.814,29+8*sin(t*1.83),6+12*sin(t*1.97),-14+12*sin(t*2.39),wink=wink)
    cord(s,t,a,k,.068+.018*sin(t),4.4)
    if b>67.12:
        with s.group(M=affine(x,y,0.,rx=rx,ry=ry,rz=roll)):
            motion=ease(b,67.63,69.,1.76)
            right=-1280.+motion*2450.+748.*ramp(b,68.78,69.)
            scale=(span*focal-492.)/(span*focal+66.)
            with s.group(0.,0.,492.,s=scale):
                page(s,b,t,right,sin(pi*motion),marks['pennant'])

def page(s,b,t,x,phase,end):
    # A real curled sheet. The resting position exactly equals the next desk.
    def xyz(u,y):
        skew=(.073*y+59*np.sin(y*.0034+.35)+16.)*phase
        z=(36.+66*phase)*np.exp(-u/132.)*(.92+.19*np.sin(y*.0035+.12))
        return np.stack((x+skew-u,y,z),axis=-1).astype('f4')
    us=np.r_[np.linspace(0.,598.,36),1320.,3840.]
    q,v1=np.meshgrid(us,np.linspace(-1080.,1080.,37))
    uv=np.stack((1.-q/3840.,(v1+1080.)/2160.),axis=-1).astype('f4')
    bed=xyz(q,v1)
    surface=(3840.,2160.)
    s.mesh(bed-v(0.,0.,5.),color=0xEBDBB3,uv=uv,surface=surface)
    s.mesh(bed+v(2.,0.,0.),color=PULP,uv=uv,surface=surface)
    y=32.+31*sin(t*3.)
    hole=s.plate('button',114,114,brass,2.)
    u,z=np.meshgrid(np.linspace(45.,122.,13),np.linspace(y-38.,y+38.,7))
    s.mesh(xyz(u,z)+v(2.,0.,2.4),hole)
    start=xyz(83.5,y)+v(2.,0.,6.)
    target=s.local(end)
    entering=ramp(b,67.12,67.77)
    sag=211.-128.*phase+71.*sin(t*3.)
    h=1.-iso(110,entering)[:,None]
    drape=mix(start,target,h)+np.sin(pi*h)*v(0.,sag,10.)
    # Slip over the lip and pass under the pennant at its free end.
    amount=np.exp(-((h-.127)/.14)**2)
    drape[:,2]+=88.*amount[:,0]*np.minimum(h[:,0]*80.,1.)
    drape[:,2]-=865.*np.sin(pi*h[:,0])*(h[:,0]**5)
    drape[:,1]-=59.*np.sin(pi*h[:,0])*(h[:,0]**5)
    if entering>0.:
        s.line(drape,8.,PERSIMMON)

