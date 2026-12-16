"""Rider, lower-body silhouette and the two articulated contacts.
A 36:21 transmission turns once every two beats. Shoes track the real
pedal axles. Knees and elbows are solved with fixed-length links.
"""
from cycle import *
from dataclasses import dataclass
BOOT=0xebeaca
SOX=0xffeed9
GUM=0xd48860
JEAN=0x262b61
DENIM=0x343a83
SHADOWJEAN=0x161b40
DARKSKIN=0x683040
SKIN=0xca7350
TAN=0xe68c60
CLOVE=0x913e35
BUTTER=0xffdabf
SCARF=0xffa19a
JACKET=0xfc442e
JACKET_D=0xc02634
CUFF=0xf79280
JACKET_L=0xff7963
PURPLE=0x4843d4
HELM=0x2d4bea
SKATE=0xfef1cd
@dataclass(frozen=True)
class Leg:
    hip:tuple
    knee:tuple
    ankle:tuple
    contact:tuple
    tilt:float
@dataclass(frozen=True)
class Arm:
    shoulder:tuple
    elbow:tuple
    wrist:tuple
@dataclass(frozen=True)
class Motion:
    hips:tuple
    shoulders:tuple
    neck:tuple
    head:tuple
    look:float
    legs:tuple
    arms:tuple
def leadnote(t):
    return sum(f*(soft(t,a,b)-soft(t,c,d))for (f,a,b,c,d)in [
        (1.,1663,1746,1778,1838),(-.78,1876,1944,1984,2050),(.88,2069,2121,2170,2223),(-1.,2236,2298,2321,2360)])
def motion(t):
    a=phase(t)
    pitch=leadnote(t)
    # Weight falls toward each descending shoe, then lifts at the bottom bracket.
    hips=(-251+5.4*sin(2*a+.41),-699+3.1*cos(2*a+1.6))
    shoulders=(59+8.1*cos(2*a-.71)+20*pitch,-1014+8.5*sin(2*a-.67)+11*pitch)
    neck=inc(shoulders,(64.,-78.))
    head=inc(shoulders,(141.+8*sin(2*a-1.25),-155.-4*cos(2*a)))
    look=1.6*sin(2*a-1.36)+2.4*pitch-6.*fade(t,1924,1960,1979,2024)-4*fade(t,2226,2270,2302,2360)
    legs=[]
    arms=[]
    for j in (0,1):
        angle=a+j*pi
        foot=radians(7.+11.8*sin(angle-.82)+4.*cos(2*angle+.3))
        contact=axle(t,j)
        ankle=inc(contact,(-88*cos(foot)+83*sin(foot),-88*sin(foot)-83*cos(foot)))
        hip=inc(hips,(-17.*j,3.*j))
        knee=ik(hip,ankle,435.,437.,-1)
        legs.append(Leg(hip,knee,ankle,contact,degrees(foot)))
        shoulder=inc(shoulders,(19.*j,2.*j))
        wrist=(437.-13*j,-579.-3*j)
        elbow=ik(shoulder,wrist,314.,306.,1)
        arms.append(Arm(shoulder,elbow,wrist))
    return Motion(hips,shoulders,neck,head,look,tuple(legs),tuple(arms))
def along(c,p,q,progress,reverse=False):
    a=direction(p,q)
    x,y=blend(p,q,progress)
    loc(c,x,y,1.,degrees(a)+(-90 if not reverse else 90))
def taper_points(p,q,r1,r2,flex=0,bulge=0):
    d=unit(diff(q,p))
    n=normal(d)
    f=lambda k,r:inc(blend(p,q,k),times(n,r))
    return [f(0,-r1),(*f(.29,-r1-bulge+flex),*f(.68,-r2+flex),*f(1,-r2)),
            f(1,r2),(*f(.68,r2+bulge+flex),*f(.29,r1+flex),*f(0,r1))]
def tapered(c,p,q,r1,r2,col,flex=0,bulge=0,cap=True):
    path(c,taper_points(p,q,r1,r2,flex,bulge),0,col,close=True)
    disc(c,*p,r1,col)
    if cap:disc(c,*q,r2,col)
def band_at(c,p,q,u,z,w,col,sw=0.,r=4):
    along(c,p,q,u)
    rr(c,-w,-z*.5,2*w,z,r,col,sw=sw)
    c.restore()
def toe(c,t,j,leg):
    far=j==1
    face=0xb3bbdd if far else IVORY
    trim=0x313990 if far else PIPER
    panel=0x7584b8 if far else 0xe7dcca
    loc(c,*leg.contact,1.,leg.tilt)
    # Molded trainer. The forefoot sole rests on the actual upper pedal face.
    outer=[(-168,-38),(-173,-62,-167,-105,-153,-117),(-132,-123,-119,-102,-93,-102),
           (-65,-107,-50,-129,-35,-124),(-17,-117,2,-77,28,-67),
           (71,-57,94,-46,97,-29),(97,-17,77,-11,53,-10),
           (-90,-10),(-126,-10,-166,-12,-168,-21)]
    path(c,outer,0,face,close=True)
    path(c,outer,5.,INK,close=True)
    sole=[(-169,-43),(-104,-33,34,-26,97,-36),(101,-19,81,-11,63,-10),(-113,-10),(-142,-10,-167,-13,-168,-23)]
    path(c,sole,0,panel,close=True)
    path(c,sole,4.,INK,close=True)
    line(c,-151,-20,53,-20,3.8,INK,.79)
    for k in range(5):line(c,-60+k*17,-16,-56+k*17,-10,3.,INK)
    path(c,[(-157,-102),(-146,-101,-145,-58,-121,-42),(-164,-45),(-173,-73,-166,-102,-157,-102)],0,trim)
    path(c,[(-109,-62),(-81,-84,-28,-82,-15,-59),(-48,-63,-84,-52,-109,-62)],0,RED if not far else NAVY)
    line(c,-94,-52,-36,-53,4.2,trim)
    line(c,-153,-117,-119,-107,5,trim)
    for i in range(4):
        x=-37+13*i
        y=-109+11*i
        line(c,x,y,x+15,y-4,9.,INK)
        line(c,x,y-1,x+15,y-5,4.,face)
        disc(c,x,y,2.,INK)
    path(c,[(46,-59),(82,-53,93,-40,95,-34),(64,-32),(61,-42,54,-52,46,-59)],0,panel)
    c.restore()
def legwear(c,t,j,s):
    far=j==1
    a,b,d=s.hip,s.knee,s.ankle
    # The sock follows the tibia and disappears under the folded hem.
    k=.715
    cuff=blend(b,d,k)
    inner=blend(b,d,.585)
    base=STEEL if far else SOX
    for extra,col in [(5.,INK),(0.,base)]:
        tapered(c,inner,d,40+extra,33+extra,col,3,2.)
    for progress,clr,width in ((.784,BLUE,11),(.824,RED,13)):
        band_at(c,b,d,progress,width,38,clr)
    toe(c,t,j,s)
    main=SHADOWJEAN if far else JEAN
    hi=0x232658 if far else DENIM
    lo=0x111532 if far else 0x191c4a
    # Ink silhouette first, then the continuous cloth across both bones.
    for extra,col in ((5.,INK),(0.,main)):
        tapered(c,a,b,98+extra,66+extra,col,-8.,12.)
        tapered(c,b,cuff,66+extra,46+extra,col,7,9.,False)
    n=normal(unit(diff(b,a)))
    m=normal(unit(diff(cuff,b)))
    if not far:
        # Panels track the outside of each changing bone angle.
        top=lambda f,k:inc(blend(a,b,f),times(n,k))
        shin=lambda f,k:inc(blend(b,cuff,f),times(m,k))
        path(c,[top(.02,-82),(*top(.38,-99),*top(.93,-62),*top(1,-57)),
                (*top(.785,-50),*top(.463,-63)),top(.32,-60),top(.09,-62)],0,hi,close=True)
        path(c,[top(.13,80),(*top(.71,50),*top(.89,46),*top(1,34)),(*top(.78,67),*top(.32,88),*top(.13,80))],0,lo)
        path(c,[shin(-.05,-33),(*shin(.26,-65),*shin(.57,-43),*shin(.93,-39)),shin(.87,-21),shin(.47,-19)],0,hi)
        path(c,[top(.21,-75),(*top(.59,-82),*top(.89,-53))],3.2,0x5965ad)
        path(c,[shin(.16,-41),(*shin(.47,-51),*shin(.87,-30))],3.1,0x5864aa)
        for k,r in [(.69,16),(.84,7),(.91,9)]:
            p=top(k,48)
            q=top(k+.10,r)
            line(c,*p,*q,5.3,lo)
    along(c,b,cuff,.988)
    rr(c,-54,-21,108,38,9,INK)
    rr(c,-49,-17,98,28,5,hi)
    line(c,-43,-7,44,-7,4.2,lo)
    rr(c,25,-17,12,28,2,RED if not far else NAVY)
    c.restore()
def palm(c,t,j,s):
    far=j==1
    x,y=s.wrist
    loc(c,x,y)
    flesh=CLOVE if far else SKIN
    outer=[(-11,24),(-41,8,-11,-29,18,-22),(44,-13,70,-8,83,4),
           (97,17,100,26,95,38),(91,61,73,71,57,62),(42,71,30,61,20,50),(5,47,0,31,-11,24)]
    path(c,outer,0,flesh,close=True)
    path(c,outer,4.7,INK,close=True)
    if not far:
        # Thumb and curled fingertips at the grip.
        path(c,[(27,17),(42,2,59,1,71,11),(82,21,75,29,60,24),(49,20,44,31,34,32)],0,TAN)
        path(c,[(22,32),(34,46,54,23,63,26),(81,32,89,16,75,9)],3.7,CLOVE)
        for j in range(3):
            loc(c,48+j*13,48-j,1.,-17)
            path(c,[(-3,4),(-4,-2,-1,-10,3,-13)],3.2,DARKSKIN)
            c.restore()
        path(c,[(29,52),(51,69,87,61,95,36),(92,58,74,73,58,62),(44,71,36,64,29,52)],0,CLOVE)
    c.restore()
def sleeve(c,t,j,s,alt=False):
    far=j==1
    p,b,w=s.shoulder,s.elbow,s.wrist
    cuff=blend(b,w,.835)
    main=0xad2334 if far else JACKET
    low=0x852335 if far else JACKET_D
    bloom=JACKET if far else JACKET_L
    for extra,col in ((4.8,INK),(0.,main)):
        tapered(c,p,b,88.+extra,71.+extra,col,6.,17)
        tapered(c,b,cuff,71.+extra,50.+extra,col,3.,10,False)
    n=normal(unit(diff(b,p)))
    m=normal(unit(diff(w,b)))
    a0=lambda v,k:inc(blend(p,b,v),times(n,k))
    a1=lambda v,k:inc(blend(b,w,v),times(m,k))
    # A two-colour sleeve with an inlaid reflective band.
    path(c,[a0(.07,70),(*a0(.35,92),*a0(.72,82),*a0(1,59)),
            a1(.17,64),(*a1(.44,63),*a1(.87,47)),a1(.5,28),a1(.26,26),a0(.78,36),a0(.46,40)],0,low)
    if not far:
        path(c,[a0(.12,-72),(*a0(.41,-87),*a0(.63,-72),*a0(.9,-64)),a0(.74,-48),a0(.31,-48)],0,bloom)
        path(c,[a1(.13,-56),(*a1(.59,-61),*a1(.81,-45)),a1(.44,-23)],0,bloom)
        path(c,[a0(.67,-53),a0(.75,-31),a0(.74,-56)],0,JACKET_D)
        path(c,[a1(.14,-48),a1(.21,-19),a1(.24,-50)],0,JACKET_D)
        band_at(c,p,b,.464,23,82,BLUSH)
        band_at(c,p,b,.55,10,81,IVORY)
        along(c,p,b,.245)
        stamp(c,0,0,.62,IVORY,main)
        c.restore()
    palm(c,t,j,s)
    along(c,b,w,.853)
    rr(c,-55,-22,110,51,10,INK)
    rr(c,-50,-17,100,41,7,low)
    for k in range(4):line(c,-32+k*20,-8,-32+k*20,13,4,main)
    c.restore()
def jacket(c,t,p):
    x,y=p.hips
    angle=degrees(direction(p.hips,p.shoulders)-atan2(-315,310))
    z=dist(p.hips,p.shoulders)/hypot(310,315)
    loc(c,x,y,z,angle)
    # A full wind shell. The rear vents and lower seam open a little in the wind.
    wind=10*sin(phase(t)+t*.11)
    outline=[(-123,-19),(-151+wind,-66,-128,-138,-60,-199),
             (39,-290,190,-382,271,-397),(316,-403,342,-375,384,-344),
             (425,-313,434,-265,400,-194),(361,-137,250,-61,138,-9),
             (62,24,-19,48,-90,26),(-115,18,-122,9,-123,-19)]
    path(c,outline,0,JACKET,close=True)
    path(c,outline,5.4,INK,close=True)
    path(c,[(-114,-49),(-107,-166,50,-266,166,-334),(77,-271,-41,-190,-114,-49)],0,JACKET_L)
    path(c,[(-118,-22),(-11,-9,171,-79,282,-214),(327,-168,367,-171,399,-202),
            (327,-95,70,62,-88,23),(-106,17,-116,1,-118,-22)],0,JACKET_D)
    path(c,[(-30,-176),(40,-215,122,-243,177,-243),(143,-224,-13,-178,-30,-176)],0,JACKET_D)
    path(c,[(-90,-113),(-51,-134,91,-165,125,-168)],6.8,JACKET_D)
    path(c,[(-99,-16),(89,-2,255,-134,332,-172)],4.4,0xa22331)
    path(c,[(-65,-154),(4,-209,126,-201,156,-122),(178,-95)],4.3,0xff8677)
    line(c,-34,-102,72,-124,8.7,INK)
    line(c,-28,-105,69,-125,3.,BLUSH)
    line(c,54,-116,44,-98,7,IVORY)
    # Riveted seam and a short reflective gusset across the back.
    path(c,[(-86,-162),(-15,-242,96,-302,170,-341),(175,-324),(-22,-200,-86,-162)],0,IVORY)
    rr(c,-94,8,66,21,5,INK)
    line(c,-79,17,-43,17,5,BLUSH)
    c.restore()
def rider(c,t,alt=False,simple=False,motion_blur=True):
    from portrait import face,tail,scarf
    p=motion(t)
    # Anatomy and hardware are painted in their actual occlusion order.
    loc(c,0,0)
    legwear(c,t,1,p.legs[1])
    crank_arm(c,t,1)
    pedal(c,t,1,p.legs[1].tilt)
    for j in (0,1):wheel(c,t,j,simple=simple,motion=motion_blur)
    sleeve(c,t,1,p.arms[1])
    body(c,t,False,simple)
    legwear(c,t,0,p.legs[0])
    pedal(c,t,0,p.legs[0].tilt)
    tail(c,t,p,alt)
    jacket(c,t,p)
    face(c,t,p,alt)
    scarf(c,t,p,alt)
    sleeve(c,t,0,p.arms[0],alt)
    c.restore()
def fashion(c,t):
    alt=t>=3000
    if alt:t-=2000
    c.clear(ink(PAPER))
    loc(c,960,AXLE_Y,BIKE_Z)
    rider(c,t,alt)
    c.restore()
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:fashion(c,f),f'rider-{f}.png')
