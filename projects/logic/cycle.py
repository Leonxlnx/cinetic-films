"""A complete side-elevation city bicycle, with the original bell restored.
All points are measured in the running plane. The front layer crosses the
rear leg and sits under the near leg. The shoe and pedal share an axle.
"""
from sprocket import *
PIPER=0x304dff
RIVET=0x5550c6
NICKEL=0x9ca3c6
DECK=0x393e61
CLEAR=0xe6e9ff
CARBON=0x171728
SKYLINE=0x617aff
SIGNAL=0xff4a34
BICOLOR=0xfc9b93
def edgecolor(negative):return CLEAR if negative else INK
def tint(negative):return SKYLINE if negative else PIPER
def rear_fender(c,t,negative=False):
    a=lift(t,1560,1599,2.1)
    stem=lift(t,1549,1562,2.4)
    if stem<.004:return
    loc(c,*LEFT)
    x0,y0=polar(364,radians(204))
    line(c,0,0,x0*stem,y0*stem,5.4,edgecolor(negative))
    arc(c,0,0,364,204-22*a,138*a,14,edgecolor(negative))
    arc(c,0,0,364,204-22*a,138*a,6.7,RED)
    if a>.7:
        x,y=polar(364,radians(185))
        loc(c,x,y,soft(a,.72,1.),12)
        rr(c,-13,-24,24,51,10,edgecolor(negative))
        rr(c,-12,-21,16,42,6,RED)
        line(c,-7,-13,-7,11,3.8,BLUSH)
        c.restore()
    c.restore()
def tube(c,a,b,width,col=PIPER,edge=INK,k=1.,stripes=False):
    if k<.003:return
    z=blend(a,b,k)
    beam(c,a,z,width+8,edge)
    beam(c,a,z,width,col)
    if width>19:
        perp=normal(unit(diff(z,a)))
        dt=times(perp,-width*.30)
        beam(c,inc(a,dt),inc(z,dt),width*.13,shade(col,IVORY,.33))
        dt=times(perp,width*.35)
        beam(c,inc(a,dt),inc(z,dt),width*.18,shade(col,INK,.29))
        if stripes and k>.6:
            t=soft(k,.6,.87)
            for x0,d,c0 in [(.37,.042,BLUSH),(.424,.025,IVORY),(.461,.013,BLUSH)]:
                p0=blend(a,b,x0)
                p1=blend(a,b,x0+d*t)
                r=times(perp,width*.5)
                path(c,[diff(p0,r),inc(p0,r),inc(p1,r),diff(p1,r)],0,c0)
def tube_end(c,center,rad,edge,main,alpha=1.):
    disc(c,*center,rad+4.,edge,alpha)
    disc(c,*center,rad,main,alpha)
def stay(c,t,negative=False):
    edge=edgecolor(negative)
    clr=tint(negative)
    k=pwr(t,1549,1572,1.52)
    r=pwr(t,1552,1575,1.75)
    tube(c,LEFT,SEAT,17,clr,edge,k)
    tube(c,LEFT,CRANK,22,clr,edge,r,True)
    if k:bolts(c,*LEFT,21*k,.5,IVORY,edge,STEELD)
def forks(c,t,negative=False):
    edge=edgecolor(negative)
    clr=tint(negative)
    k=pwr(t,1550,1576,1.57)
    if not k:return
    # Finely swept blades connect the axle to the fork crown.
    a=RIGHT;b=(401,-97);d=HEADLOW
    points=[]
    for j in range(18):
        p=k*j/17.
        points.append(blend(blend(a,b,p),blend(b,d,p),p))
    path(c,points,36.,edge)
    path(c,points,28.,clr)
    path(c,[(x+6,y-2)for x,y in points],4.7,shade(clr,IVORY,.36))
    bolts(c,*RIGHT,19*k,.4,IVORY,edge,STEELD)
    if k>.5:
        cf=soft(k,.50,1.)
        w=points[-1]
        loc(c,*w,cf,-16)
        rr(c,-22,2,44,55,7,edge)
        rr(c,-17,4,34,48,5,clr)
        rr(c,-17,27,34,12,0,BLUSH)
        rr(c,-17,43,34,4,0,IVORY)
        c.restore()
def crankcase(c,t,negative=False):
    edge=edgecolor(negative)
    clr=tint(negative)
    k=pwr(t,1571,1591,1.71)
    u=pwr(t,1573,1594,1.63)
    v=pwr(t,1570,1596,1.65)
    a=pwr(t,1574,1592,1.7)
    tube(c,SEAT,CRANK,36,clr,edge,k)
    tube(c,CRANK,HEADLOW,48,clr,edge,u)
    tube(c,SEAT,HEADTOP,29,clr,edge,v,True)
    tube(c,HEADLOW,HEADTOP,47,clr,edge,a)
    if u>.73:
        q=soft(u,.73,.92)
        center=blend(CRANK,HEADLOW,.595)
        ang=degrees(direction(CRANK,HEADLOW))
        loc(c,*center,q,ang)
        word(c,-42,-10,.346,IVORY)
        for j in range(3):
            loc(c,95+j*14,0,1,-9)
            rr(c,-4,-22,8,44,0,[BLUSH,RED,BLUSH][j])
            c.restore()
        c.restore()
    if a>.52:
        p=soft(a,.52,1.)
        for center in (HEADLOW,HEADTOP):
            loc(c,*center,p,-16)
            rr(c,-33,-9,66,21,5,edge)
            rr(c,-29,-5,58,14,3,LIGHT if not negative else INDIGO)
            c.restore()
        loc(c,*blend(HEADLOW,HEADTOP,.5),p*.31,-16)
        stamp(c,0,0,1.,BLUSH,clr)
        c.restore()
    if k>.62:
        tube_end(c,CRANK,33,edge,clr,soft(k,.62,1.))
def saddle(c,t,negative=False):
    edge=edgecolor(negative)
    k=pwr(t,1569,1594,1.67)
    if k<=0.:return
    tube(c,SEAT,SADDLE,27,STEEL,edge,k)
    loc(c,*SEAT,k,-14)
    rr(c,-26,-26,52,49,6,edge)
    rr(c,-21,-21,42,39,4,BLUE)
    rr(c,-21,-12,42,5,0,IVORY)
    disc(c,19,-6,9,edge)
    disc(c,20,-7,5,STEEL)
    c.restore()
    loc(c,*blend(SEAT,SADDLE,k),lift(t,1578,1604,2.4))
    p=[(-80,10),(-46,49,68,31,86,8)]
    path(c,p,11,edge)
    path(c,p,4,STEELD)
    rr(c,-39,18,72,23,9,edge)
    path(c,[(-112,-20),(-112,-48,-69,-38,-35,-27),(20,-8,95,-19,131,-13),
            (152,-7,151,6,123,12),(30,17,-50,29,-91,13),(-107,9,-113,-4,-112,-20)],0,edge)
    path(c,[(-104,-20),(-104,-36,-73,-30,-35,-20),(24,-1,88,-12,130,-7),
            (134,-5,134,-2,118,0),(26,4,-42,17,-82,6),(-97,4,-105,-5,-104,-20)],
            0,INDIGO if negative else DECK)
    path(c,[(-100,-6),(-77,23,-25,0,67,0)],3.7,BLUSH)
    c.restore()
def cable(c,t,negative=False):
    edge=edgecolor(negative)
    k=soft(t,1580,1607)
    if k>.001:
        path(c,[(528,-522),(679,-469,578,-385,404,-375),(388,-374,373,-364,367,-348)],5.7,edge,k)
        path(c,[(425,-538),(474,-463,388,-445,303,-463),(-104,-448,-168,-377,-309,-328)],5.0,edge,k)
        path(c,[(527,-518),(654,-468,577,-394,411,-380)],1.9,STEELD,k)
def brake(c,x,y,negative=False):
    edge=edgecolor(negative)
    loc(c,x,y,1.,-11)
    line(c,-14,-13,-16,21,20,edge)
    line(c,11,-11,-13,20,15,edge)
    line(c,-10,-14,-12,21,6,STEELD)
    bolts(c,-2,3,14,0,STEELD,edge,IVORY)
    c.restore()
def belllet(c,x,y,scale,negative=False):
    if scale<.002:return
    edge=edgecolor(negative)
    loc(c,x,y,scale)
    tube(c,(0,0),(0,30),9.,STEELD,edge)
    rr(c,-38,-4,76,15,7,edge)
    line(c,28,5,47,-9,5,edge)
    line(c,31,8,58,12,7,edge)
    disc(c,49,-13,7.8,edge)
    dome(c,0,0,80,40,edge)
    dome(c,0,-1.3,74,35.,RED)
    path(c,[(-25,-13),(-21,-24,-14,-26,-8,-27)],3.6,BLUSH)
    rr(c,-5.5,-43,11,6,3,edge)
    c.restore()
def steering(c,t,negative=False):
    edge=edgecolor(negative)
    k=pwr(t,1587,1608,1.55)
    if not k:return
    stem=(319.,-561.)
    reach=(430.,-562.)
    tube(c,HEADTOP,stem,29,STEEL,edge,k)
    tube(c,stem,reach,36,STEELD if negative else DECK,edge,soft(k,.4,1))
    u=soft(k,.5,1.)
    if u:
        loc(c,*reach,u)
        path(c,[(-24,0),(61,6,99,36,71,49),(37,64,-6,4,-24,-2)],13,edge)
        tube(c,(-1,-1),(145,36),26,STEEL,edge)
        line(c,5,27,103,34,46,edge)
        line(c,7,27,103,34,36,INDIGO if negative else DECK)
        for j in range(9):line(c,12+9*j,16.,8+9*j,40,3.,STEELD,.61)
        path(c,[(79,53),(78,78,40,90,18,80)],7.1,edge)
        bolts(c,-5.5,0.,20.,.7,LIGHT,edge)
        c.restore()
        brake(c,371,-344,negative)
        brake(c,-308,-322,negative)
    belllet(c,572,-566,lift(t,1595,1617,3.8),negative)
def body(c,t,negative=False,simple=False):
    rear_fender(c,t,negative)
    cable(c,t,negative)
    stay(c,t,negative)
    forks(c,t,negative)
    saddle(c,t,negative)
    crankcase(c,t,negative)
    steering(c,t,negative)
    transmission(c,t,negative,simple)
    crank_arm(c,t,0,negative)
def machine(c,t,negative=False,simple=False,motion=True):
    crank_arm(c,t,1,negative)
    pedal(c,t,1,-4,negative)
    for j in (0,1):wheel(c,t,j,negative,simple=simple,motion=motion)
    body(c,t,negative,simple)
    pedal(c,t,0,6,negative)
def stilllife(c,t):
    negative=t<1657
    bg=INK if negative else PAPER
    c.clear(ink(bg))
    loc(c,960,PAUSE_Y,BIKE_Z)
    machine(c,t,negative)
    c.restore()
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:stilllife(c,f),f'bike-{f}.png')
