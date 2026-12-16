"""Reproject a photographed Tokyo sign on a ruled convex surface."""
from light import *
from scipy.interpolate import PchipInterpolator
import neon

# Manual trace on the 960 × 961 locator. The red paper and the bottom
# bracket are separate surfaces, with the rim in front of the paper.
PAPER=[
(133,638,662),(136,604,702),(145,560,741),(160,534,772),
(176,516,794),(203,501,816),(224,495,833),(266,487,847),
(305,481,851),(402,458,855),(524,434,852),(594,424,847),
(653,417,844),(685,421,841),(720,437,826),(749,460,802),
(770,485,770),(789,522,740),(800,575,728),(807,650,713),(810,675,708)]
BASE=[
(749,589,606),(751,568,639),(757,545,660),(767,531,679),(775,522,692),(794,516,711),
(816,510,711),(827,508,708),(837,521,704),(846,538,696),(858,568,669),(864,606,637)]
@cache
def paper(rows):
    points=np.array(BASE if rows else PAPER)
    coord=uv(122 if rows else 186,56 if rows else 146)
    first,last=points[0,0],points[-1,0]
    v0=first+coord[...,1]*(last-first)
    extent=PchipInterpolator(points[:,0],points[:,1:],axis=0)(v0)
    x0,x1=extent[...,0],extent[...,1]
    angle=(coord[...,0]-.5)*PI
    radius=(x1-x0)*.5
    x=(x0+x1)*.5+radius*np.sin(angle)
    y=v0
    z=radius*np.cos(angle)*.85
    if rows:z+=149.
    p=np.stack(((x-599.)*(1.-z/1360.),(y-498.)*(1.-z/1360.),z),axis=-1)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    uv0=np.stack((x/960.,y/961.),axis=-1)
    return a(p),a(n),a(uv0)

def hinge(t):
    lean=math.exp(-max(t-11.,0.)*.29)
    roll=(1.74*lean+.65)*math.sin(t*2.39+.72)
    pitch=.8*math.cos(1.84*t)
    pan=-2.71+3.1*math.sin(1.633*t+.84)*lean
    return trs(45.,-399.,-32.,pitch,pan,roll)@trs(-45.,399.,32.)
def fixture(s,t):
    with s.group(hinge(t)):
        for mode in [False,True]:
            g,n,coord=paper(mode)
            s.add(g,n,coord,(1.,1.,1.),(11.,float(mode),.0))
        for x in [30.,54.]:
            neon.rod(s,(x,-391.,-16.),(x+3.,-429.,-7.),6.3,neon.COPPER,.83)
        neon.rod(s,(42.,-425.,0.),(42.,-1761.,6.),5.6,neon.DARK,.17)
        neon.rod(s,(15.,-371.,-8.),(72.,-371.,-2.),9.,neon.RUBBER,.29)
        for k in range(4):
            y=-382.+5.*k
            neon.rod(s,(-6.,y,0.),(95.,y,0.),4.6,neon.DARK,.54)
    neon.cable(s,(-1605.,-621.,-44.),(1548.,-669.,-158.),178.,7.)
    neon.cable(s,(-1157.,-629.,-90.),(1876.,-628.,-160.),151.,3.7)
def settle(t):
    t=float(np.clip(t,8.5,20.))
    return Eye((30.-53.*step(10.7,12.7,t),-76.+57.*step(10.9,12.34,t),107.),
               1020.+428.*step(10.67,12.04,t),1415.,
               (5.-4.7*step(11.,12.,t),-8.+7.*step(11.,12.914,t),6.-5.*step(10.92,12.48,t)),18.)
def restaurant(s,t,cam,jitter,still=False,brightness=1.,rain=.36,translated=.0,lit=.0):
    if still:t=16.09
    sh=Shot(t,exposure=.937*brightness,glare=.653,rain=rain,grain=.68)
    s.start(cam,sh,jitter)
    back=s.photo('entry','lift5.jpg',2690)
    light=s.photo('sign','restaurant2.jpg',2110)
    s.screen(s.hdr,'dusk.glsl',dict(door=back),spillShift=lit)
    fixture(s,t)
    s.draw(textures=dict(art=light),event=(.0,.0,translated,lit))
def expose(s,t,jitter=(0.,0.)):
    restaurant(s,t,settle(t),jitter)
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='entrance')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [10.54,11.12,11.6,12.25,12.82]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

