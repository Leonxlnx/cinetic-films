"""The contact list and artwork assemble in one studio. Units are pixels on the film gate."""
from staging import *
from desktop import sample,label
from graphics import profile_draw,ROSTER

# The names and guest counts are fictional. No addresses or personal data.
contacts=[('Mia Wells','MW',0x397AEA),('Theo Cruz','TC',0x188A7C),
          ('Nora Kim','NK',0x8155EC),('Izzy Baker','IB',0xD15276),
          ('Jack Riley','JR',0x0F93CF),('Jules Tan','JT',0xBD6D2E),
          ('Ana Rao','AR',0x457ABE),('Eli Reed','ER',0x318767)]
left=[0,1,2,2,3,4]
parts=16
# A column spans 700 px and resolves into an invitation of 600 × 360.
def masks():
    def draw(c):
        for i,(name,abbrev,tint) in enumerate(contacts):
            y=(i+.5)*64
            label(c,name,86,y,37,469,0xFFFFFF,k=-.013)
            label(c,abbrev,32,y,21,547,0xFFFFFF,.5,k=-.018)
        # Decorative mail glyph. No actions are represented.
        c.drawRoundRect(rect(470,32,31,23),5.5,5.5,ink(0xFFFFFF,1,2.4))
        p=sk.Path().moveTo(455,24.5).lineTo(467,33.2).quadTo(470,35.6,473,33.2).lineTo(485,24.5)
        c.drawPath(p,ink(0xFFFFFF,1,2.4))
        label(c,'Demo Day',256,566,73,520,0xFFFFFF,.5,-.029)
        label(c,'Friday, 10 AM ET',256,637,30,466,0xFFFFFF,.5,-.012)
    texture('jobs',sample(draw,512,672,3)[:,:,3:])
    print('contacts',[(row[0],round(place(row[0],0,0,37,469,-.013).ink[2]*2)) for row in contacts])
def halfstep(f):return curve(643.,684.,f,2.16)
def camera(f,point,axis):
    # A single eye for the two work surfaces. It banks towards the duplicate contact.
    seek=halfstep(f)
    tilt=ss(638.,668.,f)*ss(697.,671.,f)
    roll=-.083*tilt+.031*ss(661.,683.,f)*ss(724.,700.,f)
    rot=rz(roll)@ry(.228*tilt)@rx(-.085*tilt)
    target=np.array([-456*seek-238*ss(697,726,f),62.*seek-2*ss(697.,725.,f),.0])
    distance=F*(1.-1./(1.+.705*seek+.11*ss(680,716,f)))
    r=rot@(np.asarray(point)-target)+[0.,0.,distance]
    return r,rot@axis
def contact(f,j):
    t=f-4.1*j
    begin=561.+2.*cos(j*1.6)
    d=ss(begin,begin+14.,t)
    # First the underside of the top card, followed by a rise along a shallow arc.
    entry=curve(begin,601.,t,1.66)
    arrive=1.-entry
    hover=bell(t,601.,7.1)
    away=halfstep(f)
    pair=(j in (2,3))
    sign=-1. if j<3 else 1.
    inspect=ss(628.,660.,f-2.*abs(j-2.5))
    match=ss(649.,666.,f)
    meet=curve(681.,705.,f,1.96)
    drop=ss(683.,708.,f)
    melt=ss(704.,721.,f)
    bury=ss(706.,723.,f-(j-3.)*.8)
    y=(j-2.5)*93.+62.-9.*hover
    x=-453.-(j-2.5)*3.
    z=-7.*(j-2.5)
    x+=-437.*arrive-42*entry*arrive-213.*ss(560.,580.,f)*ss(614.,592.,f)
    y+=448.*arrive
    z+=-468.*arrive+93.*sin(entry*pi)
    yaw=-.082+.032*(j-2.5)-.643*arrive
    pitch=-.035+.035*(j-2.5)-.22*arrive
    roll=-.017-.52*arrive**1.4
    if pair:
        x+=sign*29.*inspect*(1.-meet)
        x=mix(x,-456.,meet)
        z+=70.*inspect
        z=mix(z,38.,meet)
        y=mix(y,62.+sign*(46.5+17*inspect),inspect)
        y=mix(y,62.,meet)
        yaw*=1.-meet
        pitch*=1.-meet
        roll+=.035*match*sign*(1.-meet)
        roll*=1.-meet
    else:
        z-=205.*match+448.*bury
        y+=sign*(38.*inspect+30.*match+44.*away+251.*bury)
    m,rot=camera(f,(x,y,z),rz(roll)@ry(yaw)@rx(pitch))
    alpha=d*(1.-(.0 if pair else .58)*inspect)
    alpha*=1.-ss(697.,706.,f) if j==3 else 1.-bury
    if pair and j==2:alpha=1.-ss(720.,731.,f)
    alpha*=d
    haze=.1+arrive*4.8+2.2*bell(t,577,7)+(.0 if pair else inspect*4.8+7.*bury)
    if pair:haze*=1.-inspect
    return card(*m,rot,542.,79.,opacity=alpha,blur=haze,stamp=left[j],
                light=inspect if pair else -inspect,online=j,corner=entry,tag=0)
def artwork(f,k):
    stripe=k-(parts-1)/2.
    # Each strip moves from its own depth. All four seams coincide after lock.
    u=(k+.5)/parts
    spread=1.-ss(566.,620.,f-5.*(u-.5))
    j=(1.-u)*7.+.7*(1.-cos(1.43*k))
    t=f-2.14*j
    appear=ss(565.,586.,t)
    entry=curve(563.,605.,t,1.71)
    w=642.
    h=385.2
    arc=1.-entry
    spin=sin((1.-u)*pi)
    lift=sin(1.49*k)
    c=np.array([454.,68.,.0])
    twirl=ss(639.,673.,f)
    c[0]+=828.*twirl+186.*ss(555.,587.,f)*ss(616.,592.,f)
    c[1]+=102.*twirl
    c[2]-=185.*twirl
    base=rz(.019+.002*cos((f-590)*.071)+.08*twirl)@ry(.193+.041*cos((f-589)*.041)+.427*twirl)@rx(-.066-.1*twirl)
    # The different columns of an actual layout detach and close up on one common plane.
    px=w/parts
    x=stripe*px*(1.+.57*arc)+163.*arc+118.*arc*arc
    y=arc*(502.+136.*lift+142.*spin)-19.*bell(t,597.,4.7)*ss(609.,600.,t)
    z=-(731.+143.*lift)*arc
    axis=base@rz(-.37*arc)@ry((.82+.24*lift)*arc)@rx(.49*arc)
    mid,angle=camera(f,c+base@np.array([x,y,z]),axis)
    return card(*mid,angle,px,h,opacity=appear*ss(672.,649.,f),blur=3.*arc+.4*twirl+2.9*twirl*twirl,
                stamp=0,light=0,online=u,corner=entry,tag=1.)
def work(f):
    return [contact(f,j) for j in range(len(left))]+[artwork(f,k) for k in range(parts)]
if __name__=='__main__':
    if len(sys.argv)<2 or 'mask' in sys.argv:masks()
    if len(sys.argv)<2 or 'move' in sys.argv:book('tasks',work,parts+len(left),548,740)
