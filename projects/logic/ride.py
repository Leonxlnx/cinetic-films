"""The score opens onto the street. Locked side, pedal and portrait cameras."""
import city as ct
from brand import *
from geometry import *
import cycle
import rider
from hold import legato
def riderplate(c,t,actor,negative=False,shutter=True):
    loc(c,960,plate_y(t),BIKE_Z)
    if actor:rider.rider(c,t,False,False,shutter)
    else:cycle.machine(c,t,negative,False,shutter)
    c.restore()
def sky_mask(t,alt=False):
    # Three broad key edges. The right edge is the high note, and travels first.
    path0=sk.Path().moveTo(-4,-4).lineTo(-4,-2)
    width=1928/3.
    xx=-4
    for j in range(3):
        q=pwr(t,1653.65,1685,1.50)
        v=sin(q*pi)
        top=1220*q-70
        y=top+v*62*(j-2)
        h=(212+51*j)*v
        path0.lineTo(xx,y)
        path0.cubicTo(xx,y+.552*h,xx+.224*width,y+h,xx+.5*width,y+h)
        xx+=width
        path0.cubicTo(xx-.224*width,y+h,xx,y+.552*h,xx,y)
    path0.lineTo(1924,-4)
    path0.close()
    if not alt:return path0
    return sk.Path().addOval(rect(-655,1080-1951*pwr(t,1657,1684,1.73),3230,2931))
def quarter(c,t,sky=True):
    if sky:ct.air(c,t)
    if t<1669:return
    q=lift(t,1669,1695,2.4)
    rise=(1.-q)*306
    loc(c,0,rise)
    rr(c,-4,705,1928,425,0,ct.LAGOON)
    ct.skyline(c,t)
    ct.port(c,t)
    ct.archrail(c,t)
    c.restore()
    if t>=1678:
        ground=(1.-lift(t,1678,1695,2.3))*197
        loc(c,0,ground)
        ct.track(c,t)
        c.restore()
def overture(c,t,alt=False):
    c.clear(ink(INK))
    actor=alt and t>=1678
    if t<1684:riderplate(c,t,False,True)
    if t>=1657:
        c.save()
        c.clipPath(sky_mask(t,alt),doAntiAlias=True)
        quarter(c,t)
        ct.contact(c,960,AXLE_Y,BIKE_Z,t,soft(t,1685,1695))
        riderplate(c,t,actor)
        c.restore()
def takeoff(c,t,alt=False,shutter=True):
    ct.boulevard(c,t)
    ct.contact(c,960,AXLE_Y,BIKE_Z,t)
    riderplate(c,t,True,False,shutter)
def engine(c,t,shutter=True):
    # Lens is locked to the bottom bracket. Both contact patches retain their world speed.
    z=1.49
    x,y=-129.,57.
    aim(c,960+x*BIKE_Z,AXLE_Y+y*BIKE_Z,z/BIKE_Z)
    ct.boulevard(c,t)
    ct.contact(c,960,AXLE_Y,BIKE_Z,t)
    c.restore()
    aim(c,x,y,z)
    rider.rider(c,t,motion_blur=shutter)
    c.restore()
def profile(c,t):
    # Open space in front of the rider. The high counterpoint comes from below.
    c.clear(ink(ct.SOFT_SKY))
    q=(t-1942)
    disc(c,1550-.42*q,187,115,ct.CHALK)
    ct.plume(c,138-.54*q,407,357,81,PAPER)
    ct.plume(c,1832-.77*q,309,491,96,PAPER)
    for j in range(3):ct.gull(c,1457+j*67+1.23*q,473+19*j,.76+j*.21,t,j,ct.BAY)
    loc(c,0,391,1.09)
    ct.skyline(c,t)
    c.restore()
    x,y,z=81.,-897.,1.074
    aim(c,x,y,z)
    rider.rider(c,t,motion_blur=False)
    c.restore()
def run(c,t):
    if t<1544:legato(c,t)
    elif t<DROP:overture(c,t)
    elif t<when(13):takeoff(c,t)
    elif t<when(13,2.5):engine(c,t)
    else:profile(c,t)
def option(c,t):
    if t>3000:overture(c,t-2000,True)
    else:run(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:option(c,f),f'run-{f}.png')
