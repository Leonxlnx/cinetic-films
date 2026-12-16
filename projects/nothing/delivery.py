"""A single mounted print emerges, tilts in open space and presents the reverse."""
from binding import *
from scipy.interpolate import PchipInterpolator
from math import atan2

feedpath=PchipInterpolator(
    [1518.,1528.,1548.,1556.,1560.,1583.,1611.,1640.,1650.,1682.,1700.,1726.,1738.,1774.,1796.,1800.],
    [.03,.44,7.63,8.85,9.04,13.07,21.73,27.23,28.11,34.81,39.46,47.41,47.61,47.61,53.35,55.14])
def feed_distance(t):
    x=float(feedpath(np.clip(t,1518.,1800.)))
    y=.024*sin(x*pi/.71)*smooth_envelope(t,1519.,1528.,1726.,1735.)
    return x+y
def smooth_envelope(t,a,b,c,d):
    return soft(a,b,t)*(1.-soft(c,d,t))

def deliver(t):
    feed=feed_distance(t)
    act=Active(bg=1.169,feed=feed,contact=1.-soft(1774.,1798.,t),curl=.16*soft(1519.,1614.,t))
    if t<1575.:
        # The chrome lip occupies the two outlines of the last white edge
        # at the splice. They meet at screen y=515 px despite the change of
        # depth and the move from one scale reference to the next.
        u=soft(1518.,1580.,t)
        pose=Pose(a=(1.25-5.31*u,34.3+.95*u,-5.67),xy=(960.,571.75+21.55*u),s=44.37-3.1*u,
                  yaw=-13.04+4.23*u,pitch=50.17-8.6*u,roll=7.443-5.413*u,lamp=.10+.53*u,focal=5748.)
    elif t<1660.:
        u=soft(1552.,1682.,t)
        pose=Pose(a=(-7.54,39.7+3.46*u,-5.7),xy=(974.-23.*u,585.-34.*u),s=17.88-.94*u,
                  yaw=-23.3+4.92*u,pitch=28.7-6.02*u,roll=4.46-8.6*u,lamp=.53-.86*u,focal=5578.)
    else:
        u=soft(1641.,1761.,t)
        release=soft(1771.,1814.,t)
        pose=Pose(a=(0.,20.,0.),xy=(952.+23.*u,557.+166.*release),s=7.68+.21*u+.93*release,
                  yaw=-15.82-3.43*u,pitch=21.76-4.77*u,roll=-7.55+3.29*u-2.67*release,
                  lamp=-.4+.84*u+.17*release,focal=5451.)
        act.bg=1.159+.041*release
    return pose,act

def glide(a,b,t,cap=.19):
    # Trapezoidal velocity keeps the lenticular view changes readable through
    # the middle of the stroke and avoids a stop on every individual sample.
    x=lin(a,b,t)
    if x<cap:return x*x/(2.*cap*(1.-cap))
    if x>1.-cap:return 1.-(1.-x)**2/(2.*cap*(1.-cap))
    return (x-cap*.5)/(1.-cap)

def standalone(t):
    # The print is one rigid body throughout all three reads. Let the lens
    # breathe across the second reversal so there is no cut or stop there.
    a=glide(1810.,1867.,t,.21)
    b=glide(1882.,1949.,t,.23)
    turn=a-b
    lamp=soft(1789.,1945.,t)
    settle=soft(1786.,1823.,t)
    rise=soft(1920.,2011.,t)
    u=glide(1971.,2015.,t,.19)
    reverse=power(2014.,2092.,t,1.96)
    sweep=power(2175.,2269.,t,2.)
    r=soft(2093.,2186.,t)
    yaw=-21.18+1.02*settle+43.26*turn+.31*b-.35*rise+43.02*u+157.18*reverse+180.*sweep
    pitch=7.8+3.4*a-8.2*b+3.7*rise+4.*u-10.7*reverse+4.1*sweep
    roll=-7.3+12.42*turn+1.38*lamp+1.07*rise+7.*u-2.15*reverse-6.7*sweep
    scale=16.09+.56*settle-.61*turn+1.61*rise+10.92*soft(2034.,2080.,t)-18.9*soft(2188.,2222.,t)
    pose=Pose(xy=(931.+45.*lamp-21.*turn-16.*rise,582.-34.*settle-17.*turn-12.*rise+4.*reverse),
              s=scale,yaw=yaw,pitch=pitch,roll=roll,
              lamp=-.57+1.15*lamp-.27*rise-.59*u+.47*reverse+.51*r,focal=5250.+1581.*rise)
    return pose,Active(bg=2.-.74*soft(2207.,2222.,t),cardOffset=(0.,0.,0.),reveal=soft(2045.,2081.,t))
def locate_card(pose,target,scale,yaw,pitch,roll):
    # Invert the pinhole for a measured screen-space placement. The print and
    # the hardware then share one real lighting and depth pass.
    sx=target[0]-pose.xy[0];sy=pose.xy[1]-target[1]
    depth=pose.focal*(1./pose.s-1./scale)
    loc=np.array([sx/scale,sy/scale,depth])
    world=np.asarray(pose.a)+pose.mat().T@loc
    q=ry(atan2(-sx,pose.focal))@rx(atan2(sy,np.hypot(sx,pose.focal)))
    local=pose.mat().T@q@rotate(yaw,pitch,roll)
    return world,local
def partners(t):
    u=power(2203.,2274.,t,1.94)
    entrance=soft(2222.,2268.,t)
    turn=glide(2300.,2354.,t,.238)
    air=soft(2269.,2374.,t)
    # Keep the whole camera outside the gate until after the moving edge
    # and keep the same flag in the sky as the reverse changes ownership.
    lead=1.-soft(2222.,2257.,t)
    pose=Pose(xy=(2521.-1247.*u+38.*lead,607.-101.*u+12.*air),
              s=8.04+.22*u,yaw=-5.4-14.4*u+7.82*air,pitch=21.-6.3*u,
              roll=7.66-10.69*u+2.10*air,lamp=-.75+1.04*u+.23*air+1.32*lead,focal=6810.)
    # Enter the moving pair on the nine-pixel paper edge.
    # Match the incoming angular speed of the back-to-front sweep, then
    # transfer that motion to the leftward slide as the shutter comes in.
    velocity=180.*2./94.
    yaw=-90.+69.84*lag(2222.,2268.,t,velocity*46./69.84)+42.94*turn
    pitch=2.05+4.83*entrance-2.01*turn
    roll=-3.35-6.51*entrance+10.2*turn
    target=(960.-417.*soft(2222.,2270.,t)+17.*turn,540.+90.*soft(2222.,2270.,t)-9.*turn)
    offset,cardMat=locate_card(pose,target,10.28-.62*entrance,yaw,pitch,roll)
    act=Active(bg=1.26-.06*entrance,occlude=entrance,cardOffset=offset,cardMat=cardMat,reveal=1.)
    return pose,act

class Delivery:
    def __init__(self,c,target,flat,r):
        self.c=c;self.src=target;self.flat=flat;self.r=r
        self.message=line_map(c,'A photo you can play.',size=74.,width=856,height=148,k=3,weight=472,space=-.024)
        self.r.message=self.message
    def release(self):self.message.release()
    def sample(self,t):
        if t<1800.:
            pose,act=deliver(t)
            self.r.draw(self.src,pose,act,time=t/60.,machine=True,stock=True)
        elif t<2222.:
            pose,act=standalone(t)
            self.r.draw(self.src,pose,act,time=t/60.,machine=False,stock=True)
        else:
            pose,act=partners(t)
            self.r.draw(self.src,pose,act,time=t/60.,machine=True,stock=True)
        return self.src.resolve()
