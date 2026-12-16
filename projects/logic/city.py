"""A boulevard printed from the two-bar score. The three musical attacks
before the drop expose the sky, the skyline and the rolling surface.
"""
from brand import *
from geometry import *
import cycle
import rider
SOFT_SKY=0xb9d9ff
PEACH_SKY=0xffc7b5
OLDROSE=0xea7669
BRICK=0xd94e42
SAND=0xf9e4c9
BREEZE=0x8cbeff
LAKE=0x82a8ff
THERMAL=0x4863e8
MIST=0x7d8adc
BAY=0x3d5ec6
LOW_SKY=0x5965dd
DELFT=0x243b91
LAGOON=0x3e68bd
PETROL=0x115668
SHALE=0x153961
CHALK=0xfdf4de
FIELD=0x6daaae
DUST=0xffdec4
BISQUE=0xf1ad8a
FLOOR=AXLE_Y+BIKE_Z*TIRE
GROUND=1.   # In the wheel plane, one road unit is one unit of tire arc.
PICKUP=(1657,1669,1678)
STARTS=[(fr(bar,b),ch)for bar in [10,12,14,16,18]for b,ch in CHORDS]
def dx(t,z=1.,origin=DROP):
    return BIKE_Z*(road(t)-road(origin))*z
def xwrap(x,period,margin=300.):
    return (x+margin)%period-margin
def wayside(t,z,gap,x0=0.,reach=340.):
    pos=dx(t,z)
    a=floor((pos-x0-reach)/gap)
    b=ceil((pos-x0+1920+reach)/gap)
    return [(k,x0+k*gap-pos)for k in range(a,b+1)]
def window_road(t):
    return dx(t,1.0)
def skyline_shape(c,x,y,width,h,color,typ=0,lit=None,roof=None):
    if x<-width or x>1920+width:return
    loc(c,x,y,width/120,0,h/160)
    if typ%5==0:
        rr(c,-57,-115,114,128,0,color)
        dome(c,0,-111,114,49,color)
        line(c,0,-182,0,-151,3.,color)
        disc(c,0,-182,4,color)
        rr(c,-60,-117,120,7,0,roof or color)
    elif typ%5==1:
        rr(c,-60,-145,120,152,0,color)
        rr(c,-45,-171,20,29,1,roof or color)
        rr(c,15,-149,25,9,0,color)
        line(c,-36,-186,-36,-166,2.4,color)
        line(c,-44,-183,-28,-183,2.4,color)
    elif typ%5==2:
        rr(c,-58,-110,116,118,0,color)
        rr(c,11,-155,18,37,0,color)
        path(c,[(-64,-109),(0,-160),(64,-109)],0,roof or color)
    elif typ%5==3:
        rr(c,-55,-126,110,138,0,color)
        rr(c,-32,-166,64,43,0,color)
        rr(c,-18,-190,36,37,0,color)
        line(c,0,-213,0,-187,3,color)
    else:
        rr(c,-58,-135,116,150,0,color)
        rr(c,-61,-141,122,10,1,roof or color)
    if lit:
        for i in range(3):
            for j in range(2 if (typ+i)%3 else 1):
                y0=-102+j*49
                x0=-35+35*i
                rr(c,x0-6,y0,12,23,1.2,lit,.48)
                if typ%5==0:dome(c,x0,y0,12,8,lit,.48)
    c.restore()
def plume(c,x,y,w,z,col):
    # Low, hand-drawn cumulus with the same cut edge as the bell.
    loc(c,x,y,w/425,0,z/110)
    path(c,[(-211,0),(-209,-25,-165,-30,-135,-26),(-117,-63,-86,-70,-57,-62),
            (-39,-120,53,-122,85,-43),(114,-47,145,-32,145,-16),(169,-22,199,-16,212,0)],0,col,close=True)
    rr(c,-139,14,161,5,2.5,col,.91)
    rr(c,34,14,47,5,2.5,col,.91)
    rr(c,67,27,105,4,2.,col,.66)
    c.restore()
def gull(c,x,y,z,t,i,color):
    v=sin(t*.19+i*2.7)
    loc(c,x,y,z,8*i-6)
    p=[(-24,-5-12*v),(-17,-9-11*v,-7,-4-10*v,0,4),(5,-1-8*v,10,-10-9*v,23,-7-10*v)]
    path(c,p,3.8,color)
    c.restore()
def air(c,t,warm=False):
    bg=PEACH_SKY if warm else SOFT_SKY
    rr(c,-4,-4,1928,1088,0,bg)
    pos=dx(t,.048)
    sx=1570-pos*.44
    disc(c,sx,183,103,CHALK)
    if warm:disc(c,sx,183,84,IVORY)
    cloud=0xffdfca if warm else PAPER
    for i,x,y,w,z in [(0,299,213,472,125),(1,1446,278,363,65),(2,2183,379,446,109),(3,-124,472,391,90)]:
        ox=x-pos*(1+.21*i)
        if -w<ox<1920+w:plume(c,ox,y,w,z,cloud)
    for i in range(3):
        q=365+63*i+pos*.11+1.17*(t-DROP)
        gull(c,q,329+19*i+14*sin(t*.014+i),.63+.19*i,t,i,BAY if not warm else BRICK)
def skyline(c,t,warm=False):
    distance=BREEZE if not warm else 0xff9f86
    far=0x82a9ef if not warm else 0xe97a6e
    for j,x in wayside(t,.11,88,228,124):
        z=[151,133,98,165,216,109,91,123,71,84,94,119][j%12]
        skyline_shape(c,x,687,89+9*(j%3),z,distance,j)
    for j,x in wayside(t,.187,138,198,168):
        z=[151,147,174,90,111,138,185,158,103,132,88,92,98][j%13]
        col=far if j%5 else shade(far,BLUE,.14)
        lit=CHALK if j%4 else None
        skyline_shape(c,x,711,146,z,col,j*3+1,lit)
    rr(c,-3,702,1926,129,0,LAGOON if not warm else DELFT)
    for j,x in wayside(t,.25,134,120,195):
        y=715+7*(j%4)
        line(c,x,y,x+44+13*(j%4),y,3.,IVORY,.83)
def cypress(c,x,y,h,c1=0x2d8193,c2=0x295a87,aspect=1.):
    loc(c,x,y,h/216*aspect,0,h/216)
    line(c,0,0,-2,-117,9.,c2)
    q=path(c,[(-3,-34),(-46,-35,-33,-105,-27,-131),(-19,-183,-10,-216,1,-216),
              (17,-217,26,-158,31,-115),(38,-66,32,-35,-3,-34)],0,c1)
    c.save();c.clipPath(q)
    path(c,[(-16,-28),(29,-93,15,-181,-3,-221),(27,-219,42,-126,44,-27)],0,c2,.48)
    c.restore()
    path(c,[(-1,-33),(-3,-106),(-2,-155)],3.7,c2)
    path(c,[(-2,-80),(16,-125)],3.1,c2)
    path(c,[(-2,-65),(-18,-92)],3.1,c2)
    c.restore()
def port(c,t,warm=False):
    for j,x in wayside(t,.306,1410,224,418):
        if j%2:
            cypress(c,x-85,757,226)
            cypress(c,x,757,337)
            cypress(c,x+74,757,178)
        else:
            cypress(c,x,743,212)
            cypress(c,x+74,743,289)
def set_dx(beat,z):
    if beat>=DROP:return dx(beat,z)
    return (beat-DROP)*BIKE_Z*z*TIRE*GEARS[0]/GEARS[1]*pi/BEAT
def archrail(c,t,warm=False,quiet=False):
    # Apertures follow the player's 1½, 1, 1½ ... beat spacing. The bell on
    # each pier lifts exactly when the corresponding chord is heard.
    z=.52
    edge=0x6b62aa if warm else 0x879bd5
    main=SAND if not warm else 0xffd5bd
    deck=CHALK
    rr(c,-4,767,1928,107,0,main)
    rr(c,-4,822,1928,27,0,edge)
    rr(c,-4,736,1928,18,2,deck)
    rr(c,-4,751,1928,9,0,edge)
    rr(c,-4,755,1928,22,0,main)
    if quiet:return
    for k in range(len(STARTS)-1):
        (beat,ch),(nxt,_) = STARTS[k:k+2]
        x=1561+set_dx(beat,z)-dx(t,z)
        if x<-932 or x>2070:continue
        interval=set_dx(nxt,z)-set_dx(beat,z)
        if interval<120:continue
        n=max(1,round(interval/180))
        for i in range(n):
            gap=interval/n
            xx=x+gap*(i+.5)
            if xx<-130 or xx>2050:continue
            dome(c,xx,822,gap*.78,54,edge)
            dome(c,xx+5,822,gap*.69,48,LAGOON if not warm else DELFT)
        q=t-round(beat)
        hit=flash(t,[round(beat)],9)
        rr(c,x-16,665,32,151,1.4,edge)
        rr(c,x-15,665,23,151,1.4,deck)
        rr(c,x-27,673,54,15,3.1,main)
        rr(c,x-26,675,51,3.7,1.,IVORY)
        lift=41*hit+26*sin(pi*sat(q/22.))
        line(c,x,687,x,647-lift,8.5,edge)
        line(c,x-2,687,x-2,647-lift,3.8,CHALK)
        dome(c,x,667-lift,103,53,[RED,0x4a62fc,0xfd7568][ch])
        disc(c,x,691+7*hit-lift,10.5,IVORY if hit>.31 else INK)
        if hit>.08:
            for j in (-1,0,1):
                loc(c,x,645-lift,1.,35*j)
                line(c,0,-48,0,-48-15*hit,4,IVORY,hit)
                c.restore()
def track(c,t,warm=False):
    rr(c,-5,843,1930,248,0,CHALK if not warm else SAND)
    rr(c,-5,842,1930,18,0,0xe68870 if warm else 0xc3bde0)
    rr(c,-5,860,1930,7,0,IVORY)
    rr(c,-5,875,1930,132,0,0xffddb4 if warm else 0xffc6b0)
    rr(c,-5,882,1930,119,0,PAPER)
    for j,x in wayside(t,GROUND,578,207,600):
        line(c,x,872,x+42,1006,2.,0xe9c9b9)
        path(c,[(x+90,974),(x+270,974),(x+276,983),(x+95,983)],0,0xffb4a1)
    rr(c,-5,1021,1930,87,0,0xf5a08a if warm else 0x7688dc)
    rr(c,-5,1023,1930,11,0,IVORY)
    for j,x in wayside(t,1.16,228,89,249):
        v=x-960
        line(c,x,1035,x+v*.083,1094,2.6,DELFT if not warm else BRICK,.50)
def contact(c,x,y,z,t,alpha=1.,col=INK):
    # Both contact patches and the cast shadow follow the axle position.
    loc(c,x,y,z)
    oval(c,-39,TIRE+5.,975,19,col,.21*alpha)
    for j in (-1,1):
        oval(c,HUB*j,TIRE,156,10,col,.73*alpha)
        oval(c,HUB*j,TIRE-1.,76,5,col,.97*alpha)
    c.restore()
def boulevard(c,t,warm=False,quiet=False):
    air(c,t,warm)
    skyline(c,t,warm)
    port(c,t,warm)
    archrail(c,t,warm,quiet)
    track(c,t,warm)
def trial(c,t):
    alt=int(t//2000)
    if alt:t-=2000*alt
    boulevard(c,t,alt==1,alt==2)
    contact(c,960,AXLE_Y,BIKE_Z,t)
    loc(c,960,AXLE_Y,BIKE_Z)
    rider.rider(c,t)
    c.restore()
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:trial(c,f),f'city-{f}.png')
