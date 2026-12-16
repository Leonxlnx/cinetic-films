"""Return study. The cursor turns its edge to camera, then brushes the ball into topspin."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from racquet import Pose,UNIT,unit
import rally as master
FIRST=72.288
LAST=72.512
MID=.5*(FIRST+LAST)
WIPE=74.63
AXIS=unit(np.array([-.511,.422,-.771]))
SPEED=182.85

def turn(age,speed=SPEED):
    v=AXIS
    angle=radians(age*speed)
    x,y,z=v
    K=np.array(((0.,-z,y),(z,0.,-x),(-y,x,0.)))
    return np.eye(3)+sin(angle)*K+(1.-cos(angle))*(K@K)

def decompose(m):
    # Decompose in the same intrinsic rotation convention as mat.
    ax=atan2(m[2,1],m[2,2])
    ay=asin(min(1.,max(-1.,-m[2,0])))
    az=atan2(m[1,0],m[0,0])
    return tuple(map(degrees,(ax,ay,az)))

def spin(b,speed=SPEED):
    p=step(b,FIRST,LAST)
    t=b if b<WIPE else WIPE+.616*(1.-exp(-1.54*(b-WIPE)))+.051*(b-WIPE)
    u=p*p*(LAST-FIRST)*.5+max(0.,t-LAST)
    d=b-56. if b<FIRST else t-56.-u
    angles=170.-29*d,69.+44*d,205.+87*d
    return angles if not u else decompose(turn(u,speed)@mat(*angles))

def force(b):
    return sin(pi*step(b,FIRST,LAST))

def base(b):
    grow=timing(step(b,70.32,71.43),.64,.01,.27,1.)
    wind=ramp(b,70.32,71.44)
    back=ramp(b,71.49,71.97)
    swing=ramp(b,71.77,72.99)
    track=ramp(b,72.48,73.64)
    finish=ramp(b,72.81,74.18)
    hit=force(b)
    age=max(0.,b-LAST)
    ring=-.234*sin(33.*age)*exp(-9.2*age)
    scale=mix(2.02/UNIT,1.065,grow)+.201*swing-.208*finish
    pose=Pose(0.,0.,scale,
              -15*wind+34*swing-9*finish,-21*wind-87*swing+17*finish,-12.-6*wind+56*swing+8*finish,
              hit+ring,(0.,0.,1.))
    tx,ty=pose.tip()
    pose.x=mix(1341.-tx,1129.,grow)+238*back-426*swing+1241*track+531*finish
    pose.y=mix(617.-ty,517.,grow)+31*back-89*swing+111*finish
    return pose

def trapped(b):
    # Lock the pole of the ball to a deflecting string, in racquet space.
    hit=force(b)
    pose=base(b)
    z=-11.2-69.*hit+184.*(1.-.273*hit)/pose.scale
    return pose.project([[-38.,-3.,z]])[0]

def fly(b):
    t=step(b,70.32,71.44)
    w=ramp(t,0.,1.)
    x,y=mix(1190.,512.,w),mix(347.,320.,w)-113*sin(w*pi)
    x-=278.*t*(1.-t)**2
    y+=233.*t*(1.-t)**2
    r=mix(154.,184.,w)
    if 71.53<b<FIRST:
        t=step(b,71.53,FIRST)
        xf,yf=trapped(FIRST)
        x=mix(x,xf,t**2.21)
        y=mix(y,yf,t**1.58)-29.*sin(t*pi)
    if FIRST<=b<=LAST:x,y=trapped(b)
    if b>LAST:
        xi,yi=trapped(LAST)
        age=b-LAST
        p=age/(WIPE-LAST)
        q=1.-p
        r=1./sqrt((q/184.)**2+(1.-q*q)/1290.**2)
        u=ramp(p,.12,1.)
        x=xi-332.*(1.-exp(-6.3*age))+(969.-xi+332.)*u
        y=yi-79.*(1.-exp(-6.5*age))+(548.-yi+79.)*u
    return x,y,r

def volley(g,b):
    c=g.c
    x,y,r=fly(b)
    pose=base(b)
    pose.ball=(x,y,r)
    pose.shade(c)
    g.racquet=pose
    drop=ramp(b,72.54,73.64)
    oval(c,x+54.,y+105.,r*1.48,r*1.18,0x1C2750,.124*ramp(b,70.32,71.23)*(1.-drop),17.)
    ax,ay,az=spin(b)
    hit=force(b)
    age=max(0.,b-LAST)
    relax=.047*sin(21.*age)*exp(-6.5*age)
    g.ball(x,y,r,ax=ax,ay=ay,az=az,up=tuple(pose.rotation()[:,2]),
           lift=1.-.865*pulse(b,MID,.165),squash=1.-.273*hit+relax)

def attach():
    master.volley=volley;master.spin=spin

def face(b,speed):
    n=mat(*spin(b,speed)).T@np.array([0.,0.,1.])
    A,B=.86,.14
    u=n[1]/(2.*sqrt(A*B))
    f=(1.-4.*B)*u+4.*B*B*u*u*u-n[0]**2+n[2]**2
    g=np.array([-2.*n[0],(1.-4.*B+12.*B*B*u*u)/(2*sqrt(A*B)),2*n[2]])
    g=g-n*np.dot(g,n)
    return f/max(.35,np.linalg.norm(g))

def rates():
    for speed in np.arange(93.,237.,.25):
        if abs(face(WIPE,speed))<.007:
            slope=(face(WIPE+.004,speed)-face(WIPE-.004,speed))/.008
            print('speed',round(speed,2),'offset',round(face(WIPE,speed),3),'px/frame',round(slope*1290./(FPS*B),1))
    for f in range(2027,2047):
        b=f/(FPS*B)
        x,y,r=fly(b);p=base(b)
        print(f,round(b,3),*map(round,(x,y,r,p.x,p.y)),np.round(p.rotation()[:,2],2),round(force(b),2))

if __name__=='__main__':
    if len(sys.argv)<2:rates()
    else:
        from edit import frame
        from render import Stage
        attach()
        stage=Stage(640,1,'gl')
        try:
            for beat in map(float,sys.argv[1:]):
                guard.budget(ROOT)
                stage.still(frame,beat,S/('c%g.jpg'%beat))
        finally:stage.close()
