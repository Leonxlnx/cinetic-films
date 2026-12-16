"""A three-dimensional conversation, with articulated lens and independently timed actors."""
from .projection import *

def anchored(when,x,y,depth,k,yaw=0.,pitch=0.,roll=0.):
    """Place one plane in world space from its intended projection at an editorial beat."""
    view=camera(when)
    origin=view.world(x,y,depth)
    basis=view.axes@axes(yaw,pitch,roll)
    return Plane(origin,basis[:,:2]*(depth*k/F))

class Transport:
    """Continuous physical poses, interpolated in world coordinates between focal poses."""
    def __init__(self,*stops):
        self.knots=[]
        for stop in stops:
            p=anchored(*stop)
            self.knots.append([stop[0],*p.origin,*p.basis.ravel()])
        self.motion=Spline(*self.knots)
    @lru_cache(maxsize=256)
    def __call__(self,t):
        pts=self.motion.at(t)
        return Plane(pts[:3],pts[3:].reshape((3,2)))

# Focal pairs retain a separate camera distance as they move toward the answer.
ELI=Transport(
 (739., 485., 386., 2890., .51,-24.,-5.,-7.),
 (759., 293., 232., 1790., .87,-12.,-4.,-4.),
 (775., 254., 195., 1545.,1.05, -7.,-2.,-2.),
 (795., 255., 218., 1485.,1.07, -4.,-1., 1.),
 (818., 313., 242., 1480.,1.01,  3., 1., 3.),
 (844., 426., 293., 1620., .94, 11., 4., 4.),
 (860., 460., 254., 1870., .74, 13., 5., 3.))
MAYA=Transport(
 (736.,1333., 755., 3410., .42, 18., 5., 6.),
 (764.,1126., 559., 2030., .78, 13., 4., 5.),
 (785., 873., 583., 1570.,1.05,  7., 2., 2.),
 (807., 858., 604., 1460.,1.10,  2.,-1.,-2.),
 (826., 905., 582., 1510.,1.06, -4.,-3.,-4.),
 (849., 957., 535., 1720., .96,-12.,-3.,-3.),
 (866.,1019., 562., 1960., .73,-15.,-4.,-2.))

@dataclass(frozen=True)
class Selected:
    msg:Message
    run:object
    suffix:str
    part:str
    anchor:object
    goal:object
    mark:float
    move:float
    arrive:float
    arc:tuple
    def piece(self,t):
        q=soft(t,self.move,self.arrive)
        base=interpolated(self.anchor(t),self.goal,q)
        curve_peak=4.*q*(1.-q)
        return Plane(base.origin+curve_peak*A(self.arc),base.basis)
    def label(self,t):
        # The person's name and context stay together as their quoted words move.
        base=self.anchor(t)
        fly=soft(t,self.move-7.,self.arrive-12.)
        side=-1. if self.msg==DAY else 1.
        return Plane(base.origin+A([side*352.,side*96.,225.])*fly,base.basis)
    def sweep(self,t):
        return smooth(t,self.mark-7.,self.mark+9.)*(1.-smooth(t,self.arrive-13.,self.arrive+7.))
    def hold(self,t):
        return 1.-smooth(t,self.move-5.,self.move+20.)
    def present(self,t):
        return smooth(t,710.,self.mark-7.)

def select(msg,part,suffix,anchor,mark,start,end,arc):
    original=layout(msg).body.select(part)
    final=layout(ANSWER).body.select(part)
    goal=GOAL.shift(final.ink[0]-original.ink[0],final.baseline-original.baseline)
    return Selected(msg,original,suffix,part,anchor,goal,mark,start,end,arc)

DAY_PICK=select(DAY,'Friday','works better.',ELI,765.,815.,878.,(-87.,-33.,-244.))
TIME_PICK=select(HOUR,'10 AM ET','?',MAYA,788.,823.,885.,(93.,29.,-217.))
PICKS=(DAY_PICK,TIME_PICK)

# Each group of messages lives in its own plane and has a slight depth progression.
# The list specifies the intended composition at a set of different times, not
# screen-locked particles. Before and after each time the conversation stays put.
# column order is time, avatar x y, camera distance, projected size, orientation, level.
ARRANGEMENT=(
 (708,1335, 550,2600,.54,-19,  5,  5,.85),
 (715, 545, 710,2210,.54, 17, -7, -5,.90),
 (719,1205, 180,1990,.47,-23, -8,  6,.86),
 (716, 955, 394,3350,.31, 15,  4, -5,.78),
 (728, 175, 338,2280,.55,-24,  9, -6,.88),
 (733, 984, 639,1680,.43, 21,  3,  8,.98),
 (737,1503, 392,1410,.59,-21,  5,  7,.91),
 (737, 650,  67,2080,.42, 13, -7, -3,.95),
 (738, 962, 339,2360,.36,-14, -3,  4,.74),
 (743, 249, 818,1450,.56, 27, -4, -8,.92),
 (748, 102, 241,2120,.39, 20, -8, -8,.80),
 (750,1217, 831,1780,.48,-25,  8,  5,.80),
 (756,1554, 431,1320,.53,-24,  0,  6,.92),
 (757, 864, 113,1650,.42, 17,  1, -3,.83),
 (763, 330, 700,1435,.41,-16,  3,  6,.73),
 (773,1383, 133,1520,.44, 21,  5, -4,.91),
 (778, -72, 507,1220,.38, -7, -8,  7,.91),
 (787, 423, 826,1370,.42, 25, -5, -4,.91),
 (792,1321, 268,1760,.43,-25, -5,  6,.85),
 (802,1583, 797,1470,.29,-12, -8, -8,.85),
 (806, 896,  39,1745,.37, 22, -9,  3,.83),
 (809,  39, 687,1600,.46, 22,  5, -8,.83),
 (817, 557, 902,1930,.41,-23,  1, -5,.89),
 (826,1405, 137,1890,.53,-17,  2,  6,.90),
 (838, 189, 147,1730,.57,-20, -5, -9,.81),
 (831, 143, 764,1660,.50, 20,  8, -4,.94),
 (850,1343, 230,1500,.61,-21, -6,  4,.93),
 (846, 468, 851,1570,.42,-27,  7,  8,.85),
 (848,1656, 574,1790,.59, 21,  4,  6,.84),
 (852, 822,  63,2090,.38, -9,  6, -6,.79),
)

# Offsets checked across 26 independent positions of the camera. They spread
# competing speakers across depth and leave the main answer route clear.
SHIFTS=(
 (87,82),(-84,65),(253,-53),(166,-171),(-190,261),(-29,67),
 (34,17),(270,-112),(219,-137),(376,54),(-101,-70),(-87,0),
 (219,99),(-21,-154),(-296,154),(219,31),(-152,-51),(2,149),
 (152,22),(154,70),(-72,-87),(-101,19),(104,82),(99,-104),
 (-102,102),(-135,-34),(31,-34),(-171,-55),(113,-53),(270,-21))
ARRANGEMENT=tuple((a[0],a[1]+b[0],a[2]+b[1],*a[3:]) for a,b in zip(ARRANGEMENT,SHIFTS))

@dataclass(frozen=True)
class Thread:
    n:int
    messages:tuple
    poses:tuple
    level:float
    def point(self,i=0,x=68.,y=68.):
        return self.poses[i].world(x,y)

@lru_cache(maxsize=1)
def network():
    table=[]
    for i,plan in enumerate(ARRANGEMENT):
        root=anchored(*plan[:-1])
        edge=root.basis
        dz=np.cross(edge[:,0],edge[:,1])
        dz=dz/np.linalg.norm(dz)
        messages=THREADS[i]
        h=0.
        entries=[]
        for j,msg in enumerate(messages):
            # One conversation is chiefly planar, with its later replies farther in.
            offset=(j*15.) if i%3==1 else 0.
            p=root.world(offset,h)+dz*j*(16.+7.*(i%4))
            entries.append(Plane(p,edge))
            h+=297. if msg.reactions else 206.
        table.append(Thread(i,messages,tuple(entries),plan[-1]))
    return tuple(table)

def visibility(t):
    return smooth(t,680.,716.)*(1.-smooth(t,817.,895.))

def background(t):
    level=visibility(t)
    if level<.003:return []
    cam=camera(t)
    darken=1.-.43*smooth(t,749.,773.)
    blur_gain=1.28+.58*smooth(t,706.,732.)*(1.-smooth(t,752.,785.))
    packets=[]
    for group in network():
        a=group.level*level*darken
        for msg,pose in zip(group.messages,group.poses):
            pt=cam.pixels(pose.world(380.,104.))
            z=float(pt[2])
            if z<280.:continue
            sharp=float(cam.blur(z))
            contrast=.32+.56*math.exp(-sharp*.168)
            alpha=a*contrast*smooth(z,292.,743.)
            packet=inspect(t,pose,label_print(msg),alpha,sharp=blur_gain,
                            shutter=.31,max_blur=28.,contact=(165.,77.))
            if packet:packets.append(packet)
    return packets

def ink_alignment():
    for piece in PICKS:
        a=piece.run
        b=layout(ANSWER).body.select(piece.part)
        loc=piece.piece(900.)
        for i,j in [(0,1),(2,3)]:
            p=loc.world(a.ink[i],a.ink[j])
            q=GOAL.world(b.ink[i],b.ink[j])
            assert np.allclose(p,q,atol=.12)
        print('Focus',piece.part,'read',piece.mark,'move',piece.move,'joined',piece.arrive)
    for t in (714.,733.,746.,765.,788.,811.,840.,861.,884.):
        m=[]
        for piece in PICKS:
            b=piece.run.ink
            h=camera(t).lens(piece.piece(t))
            pts=projected(h,corners(b[2]-b[0],b[3]-b[1],b[0],b[1]))
            m.append(np.rint(bounds(pts)).astype(int).tolist())
        packets=background(t)
        crisp=sum(1 for p in packets if p.blur<3.)
        print('%4d'%t,m,'visible',len(packets),'sharp',crisp)
