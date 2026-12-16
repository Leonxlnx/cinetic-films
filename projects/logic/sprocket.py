"""World-space wheel, drivetrain and machining for the side-elevation bicycle."""
from brand import *
from geometry import *
TIRES=(BLUSH,0x5577ff)
STEEL=0xc4cfe9
LIGHT=0xeaf0ff
STEELD=0x777a96
SHADOW=0x0d1020
RUBBER=0x171727
BONE=0xfef5de
INDIGO=0x263581
SIDEWALL=0x4a4b67
PRESS=0xdf3030
DUSK=0x868ee4
def bolts(c,x,y,rad,angle=0,base=LIGHT,edge=INK,face=STEEL):
    if rad<.9:return
    loc(c,x,y,rad/18,degrees(angle))
    disc(c,0,0,18,edge)
    disc(c,0,0,14.4,base)
    path(c,[polar(11.9,a*tau/6)for a in range(6)],0,face,close=True)
    path(c,[polar(7.5,a*tau/6)for a in range(6)],0,edge,close=True)
    line(c,-1,10,5,8,2.1,IVORY,.8)
    c.restore()
def beam(c,a,b,width,color,progress=1):
    if progress>.0001:line(c,*a,*blend(a,b,progress),width,color)
def ring(c,r,w,clr,v=1,opacity=1,from_angle=-90):
    if v>=1:disc(c,0,0,r,clr,opacity,w)
    elif v>.001:arc(c,0,0,r,from_angle,v*360,w,clr,opacity)
def weighted(c,p,w,col,a=1.):path(c,p,w,col,a)
def layer(c,a):
    c.save() if a>=.998 else opacity(c,a)
def spoke_paths(radius):
    # Hub holes and spoke nipples alternate on opposite flanges.
    for j in range(16):
        phi=tau*(j+.5)/16
        sign=-1. if j%2 else 1.
        yield (polar(23,phi+sign*1.17),polar(radius,phi))
def spokes(c,t,j,night,step,simple=False,motion=True):
    if step<=0:return
    actual=roll(t)
    speed=abs(roll(t+.5)-roll(t-.5))
    theta=actual+.14*j
    spoke_col=0x9ca5e3 if night else INK
    color=0xff7466 if j==0 else BLUSH
    # The rotating spokes describe the actual angular sweep of a short exposure.
    # Tangential pen density decreases at the rim, so thin lines do not strobe.
    if not motion:speed=0.
    n=(3 if speed>.035 else 1) if simple else (7 if speed>.10 else 4 if speed>.05 else 1)
    if n==1:
        loc(c,0,0,1,degrees(theta))
        for inner,outer in spoke_paths(300):
            a=blend(inner,outer,1-step)
            line(c,*a,*outer,3.8,spoke_col,.72*step)
            if step>.82:
                d=blend(inner,outer,.951)
                line(c,*d,*outer,5.0,spoke_col,step)
        c.restore()
    else:
        path0=spoke_cache()
        for k in range(n):
            angle=theta+speed*(k/(n-1)-.5)*.49
            loc(c,0,0,1,degrees(angle))
            c.drawPath(path0,pen(spoke_col,.69/n,3.8))
            c.restore()
    # Each reflector is registered to one spoke, including its non-radial lacing angle.
    v=soft(step,.76,1.)
    if v:
        a,b=list(spoke_paths(300))[14 if not j else 3]
        loc(c,0,0,1,degrees(theta))
        loc(c,*blend(a,b,.669),v,degrees(direction(a,b))+90.)
        rr(c,-13,-50,26,101,12,INK)
        rr(c,-8,-46,16,92,7.8,BLUSH if night else RED)
        line(c,-.5,-35,-.5,-2,3.4,IVORY,.74)
        c.restore();c.restore()
    loc(c,0,0,1,degrees(theta)+23)
    if step>.75:
        line(c,0,-300,0,-262,8,IVORY if night else INK)
        line(c,0,-279,0,-266,3,STEEL)
    c.restore()
@memo(None)
def spoke_cache():
    p=sk.Path()
    for start,end in spoke_paths(300):p.moveTo(*start);p.lineTo(*end)
    return p
def wheel(c,t,j,night=False,start=None,simple=False,motion=True):
    if start is None:start=1544+3*j
    v=lift(t,start,start+35,2.6)
    u=pwr(t,start+1,start+32,1.77)
    loc(c,*[LEFT,RIGHT][j])
    spokes(c,t,j,night,u,simple,motion)
    # The initial two ring diameters exactly match the last sustained-note frame.
    shell=TIRES[j]if night else RUBBER
    if night and t>1544:shell=shade(shell,INK,.18*soft(t,1544,1591))
    ring(c,321.42,37.16,shell)
    rim_col=LIGHT if night else STEEL
    if not night:
        ring(c,333,2.7,SIDEWALL)
        ring(c,311,5.9,BONE)
        ring(c,306,2.9,SIDEWALL)
        if not simple:
            ring(c,320,1.5,SIDEWALL,.15,.65,degrees(roll(t))+102)
            ring(c,321,1.5,SIDEWALL,.21,.65,degrees(roll(t))-27)
    ring(c,297,13,rim_col,v,from_angle=83+j*180)
    ring(c,296,4.7,STEELD if not night else DUSK,v,from_angle=83+j*180)
    ring(c,289,3.4,IVORY if night else INK,v,from_angle=83+j*180)
    if v:
        z=lift(t,start+5,start+30,2.)
        disc(c,0,0,34*z,IVORY if night else INK)
        disc(c,0,0,28*z,RED if not j else BLUE)
        disc(c,0,0,21*z,IVORY)
        bolts(c,0,0,18*z,roll(t))
    c.restore()
def gear_ring(c,x,y,n,angle,night=False,step=1):
    if step<.001:return
    r=12.7*n/tau
    # Chain pitch, rear freewheel and feet all use the same phase.
    edge=LIGHT if night else INK
    loc(c,x,y,step,degrees(angle))
    for j in range(n):
        pos=polar(r,j*tau/n+TOOTH_PHASE[n])
        line(c,*times(pos,.99),*times(pos,1.02),7.2,edge)
    ring(c,r-7,13,edge)
    ring(c,r-7,5.6,STEELD)
    holes=5 if n>21 else 4
    for j in range(holes):
        phi=j*tau/holes
        beam(c,(0,0),polar(r-13,phi),18,edge)
        beam(c,(0,0),polar(r-19,phi),8,STEEL)
        disc(c,*polar(r-17,phi),4.3,edge)
    disc(c,0,0,21,edge)
    disc(c,0,0,14,STEEL)
    c.restore()
REAR_R=GEARS[1]*PITCH/tau
FRONT_R=GEARS[0]*PITCH/tau
# The two straight chain runs share external tangents. The arcs close exactly.
DIRECTION=direction(LEFT,CRANK)
DIF=acos((REAR_R-FRONT_R)/dist(LEFT,CRANK))
A0=DIRECTION-DIF
A1=DIRECTION+DIF
P0=offset(LEFT,REAR_R,A0)
P1=offset(CRANK,FRONT_R,A0)
P2=offset(CRANK,FRONT_R,A1)
P3=offset(LEFT,REAR_R,A1)
L1=dist(P0,P1)
L2=2*DIF*FRONT_R
L3=dist(P2,P3)
L4=(tau-2*DIF)*REAR_R
LENGTH=L1+L2+L3+L4
LINK_N=round(LENGTH/PITCH)
assert LINK_N==LINKS and abs(LENGTH-LINKS*PITCH)<1.e-8
TOOTH_PHASE={
    GEARS[0]:A0-L1/FRONT_R-pi/GEARS[0],
    GEARS[1]:A1+(PHASE0*FRONT_R-L1-L2-L3)/REAR_R-pi/GEARS[1]
}
def chainpoint(d):
    x=d%LENGTH
    if x<L1:return blend(P0,P1,x/L1)
    if x<L1+L2:return offset(CRANK,FRONT_R,A0+(x-L1)/FRONT_R)
    if x<L1+L2+L3:return blend(P2,P3,(x-L1-L2)/L3)
    return offset(LEFT,REAR_R,A1+(x-L1-L2-L3)/REAR_R)
def transmission(c,t,night=False,simple=False):
    k=pwr(t,1550,1586,1.72)
    if not k:return
    edge=LIGHT if night else INK
    gear_ring(c,*LEFT,GEARS[1],roll(t),night,lift(t,1551,1579))
    gear_ring(c,*CRANK,GEARS[0],phase(t),night,pwr(t,1574,1595))
    points=[chainpoint(k*j*LENGTH/118)for j in range(119)]
    path(c,points,max(1.,10*k),edge)
    path(c,points,max(1.,3.8*k),STEELD)
    if not simple:
        d=phase(t)*FRONT_R
        for j in range(LINK_N):
            p=(j*LENGTH/LINK_N+d)%LENGTH
            if p>LENGTH*k:continue
            disc(c,*chainpoint(p),1.85,IVORY if night else STEEL)
def crank_arm(c,t,j,night=False):
    k=pwr(t,1572+4*j,1596+j*2)
    if k<.001:return
    a=phase(t)+pi*j
    x,y=axle(t,j)
    p=blend(CRANK,(x,y),k)
    col=STEEL if j==0 else STEELD
    edge=LIGHT if night else INK
    beam(c,CRANK,p,33,edge)
    beam(c,CRANK,p,24,col)
    beam(c,blend(CRANK,p,.16),blend(CRANK,p,.87),9,edge)
    bolts(c,*CRANK,18*k,a)
    bolts(c,*p,16*k,a)
def pedal(c,t,j,angle=0,night=False):
    k=lift(t,1582,1609,3.6)
    if not k:return
    edge=LIGHT if night else INK
    loc(c,*axle(t,j),k,angle)
    rr(c,-39,-12,78,24,7,edge)
    rr(c,-31,-6,62,12,3,STEELD)
    for x in (-19.,19.):rr(c,x-7,-3.5,14,7,2,RED)
    disc(c,0,0,5,edge)
    c.restore()
if __name__=='__main__':
    print('pitch / count',LENGTH/LINK_N,LINK_N)
    print('peak angular velocity',degrees(roll(1751)-roll(1750)))
