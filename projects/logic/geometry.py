"""Bicycle in millimetres. All travelling shots share this skeleton and axle phase."""
from clockwork import *
TIRE=340.
HUB=525.
BIKE_Z=.538
AXLE_Y=782.
PAUSE_Y=627.
LEFT=(-HUB,0.)
RIGHT=(HUB,0.)
GEARS=(36,21)
PITCH=12.7
LINKS=94
PHASE0=radians(-53.)
def fit_chain(drop=65.):
    # Solve the two tangent runs and both wrap arcs for an even link count.
    # This keeps the roller pitch exact on both sprockets, including the join.
    front,rear=(n*PITCH/tau for n in GEARS)
    lo,hi=300.,600.
    for _ in range(52):
        d=(lo+hi)*.5
        a=acos((rear-front)/d)
        length=2.*sqrt(d*d-(front-rear)**2)+2.*a*front+(tau-2.*a)*rear
        if length>LINKS*PITCH:hi=d
        else:lo=d
    return (sqrt(d*d-drop*drop)-HUB,drop)
CRANK=fit_chain()
PEDAL=170.
SADDLE=(-276.,-609.)
GRIP=(488.,-530.)
SEAT=(-224.,-421.)
HEADTOP=(337.,-495.)
HEADLOW=(375.,-366.)
def center(j):
    return 960+HUB*(2*j-1)*BIKE_Z,PAUSE_Y
def plate_y(t):
    q=max(0.,min(1.,(t-1657)/38.))
    return PAUSE_Y+(AXLE_Y-PAUSE_Y)*q*q*(3.-2*q)
def inc(pt,v):return pt[0]+v[0],pt[1]+v[1]
def diff(pt,v):return pt[0]-v[0],pt[1]-v[1]
def times(u,f):return u[0]*f,u[1]*f
def direction(a,b):return atan2(b[1]-a[1],b[0]-a[0])
def polar(r,a):return r*cos(a),r*sin(a)
def offset(p,r,a):return inc(p,polar(r,a))
def unit(u):
    r=hypot(*u)
    return (u[0]/r,u[1]/r)if r else (0.,0.)
def normal(u):return -u[1],u[0]
def circ_linear(t,lo,hi):
    # Integral of smoothstep velocity over frame positions.
    d=hi-lo
    if t<lo:return 0.
    if t>hi:return t-lo-.5*d
    q=(t-lo)/d
    return d*(q**3-.5*q**4)
def propulsion(t):
    # The cyclist takes the high bridge more slowly. Both reductions are
    # integrated in time, so neither the wheels nor the pedals jump phase.
    return (circ_linear(t,1648,DROP+8)
            -.50*circ_linear(t,2117,2192)
            -.13*circ_linear(t,2264,2342))
def phase(t):
    return PHASE0+pi*propulsion(t)/BEAT
def roll(t):
    return (phase(t)-PHASE0)*GEARS[0]/GEARS[1]
def road(t):return TIRE*roll(t)
def axle(t,j=0):
    return offset(CRANK,PEDAL,phase(t)+pi*j)
def ik(a,b,L,S,sign=-1):
    r=min(L+S,max(abs(L-S)+.0001,dist(a,b)))
    ang=acos(min(1.,max(-1.,(r*r+L*L-S*S)/(2*L*r))))
    return offset(a,L,direction(a,b)+sign*ang)
