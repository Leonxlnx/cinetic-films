"""A moving ligature joining two actual stem terminals, one contact at a time."""
from premise import *
from dataclasses import dataclass

@dataclass(frozen=True)
class Root:
    position:int
    character:int
    right:bool=False

# Each source and destination has a horizontal stroke end in the direction
# of the handoff. No bar is drawn underneath an unrelated word.
I=Root(2,5)
T=Root(2,6)
L=Root(0,1)
Y=Root(1,3,True)
LOW=Root(3,8)
D=Root(3,11)
R=Root(4,13)

@dataclass(frozen=True)
class Trip:
    start:int
    stop:int
    first:Root
    last:Root
    side:int
    depth:int
    hot:bool

TRIPS=(
    Trip(0,29,I,L,1,147,False),
    Trip(29,43,Y,LOW,-1,154,True),
    Trip(43,58,D,R,1,92,True),
    Trip(58,86,I,L,1,136,False),
    Trip(86,115,L,T,-1,162,True),
)
@lru_cache(maxsize=24)
def terminal(root,side):
    base,_=alphabet(LOOP)
    char=base.parts[root.character].path
    edges=[]
    for verb,v in char:
        if verb!=sk.Path.kLine_Verb:continue
        if abs(v[1].y()-v[0].y())>.001:continue
        x1,x2=sorted([v[0].x(),v[1].x()])
        span=x2-x1
        if 21<span<29:edges.append((v[0].y(),x1,x2))
    assert edges,(root,side)
    _,x1,x2=max(edges,key=lambda k:(side*k[0],k[1] if root.right else -k[1]))
    y=next(v for v,a,b in edges if a==x1 and b==x2 and abs(v-max(z[0]*side for z in edges)*side)<.01)
    return (x1+x2)*.5,y,x2-x1

def root_at(body,root,side):
    x,y,w=terminal(root,side)
    x,y=body.vertex((x,y))
    return x,y-side*.82,w*body.motion.sx

def cubic(z,a,b,c,d):
    t=z[:,None]
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d

def travel(t,trip):
    duration=trip.stop-trip.start
    q=unit(t,0,duration)
    tip=.76*u(q)+.24*q
    tail=u(t,duration-6,duration+7)
    return tail,tip

def rails(trip,t,parts):
    lo,hi=travel(t,trip)
    if hi-lo<.005:return
    side=trip.side
    first=parts[trip.first.position]
    last=parts[trip.last.position]
    x,y,w=root_at(first,trip.first,side)
    u0,v,h=root_at(last,trip.last,side)
    low,high=sorted([trip.first.position,trip.last.position])
    clear=max((g.y+g.h if side==1 else -g.y) for g in parts[low:high+1])
    period=trip.stop-trip.start
    bands=sound_drive((trip.start+t)%N)
    power=bands[1] if trip.hot else bands[0]
    depth=trip.depth*(.82+.18*power)
    rest=1-u(t,period+1,period+7)
    level=side*(clear+depth*(.81+.19*rest))
    center=.49+.058*sin(pi*(t/period-.41))
    mx=lerp(x,u0,center)
    width=abs(u0-x)
    samples=max(62,int(width/3.2))
    z=np.linspace(0,1,samples)
    # Both ends leave the actual glyph vertically. Cross the baseline of
    # every neighboring letter before allowing a change of direction.
    a=cubic(z,np.array([x,y]),np.array([x,lerp(y,level,.82)]),
        np.array([lerp(x,mx,.24),level]),np.array([mx,level]))
    b=cubic(z,np.array([mx,level]),np.array([lerp(u0,mx,.24),level]),
        np.array([u0,lerp(v,level,.82)]),np.array([u0,v]))
    path=np.vstack((a,b[1:]))
    dx=np.gradient(path,axis=0)
    normal=dx[:,[1,0]]*[1,-1]
    normal/=np.maximum(.001,np.linalg.norm(normal,axis=1)[:,None])
    length=np.linalg.norm(np.diff(path,axis=0),axis=1)
    dist=np.r_[0,np.cumsum(length)]
    dist/=dist[-1]
    step=np.linspace(lo,hi,max(5,round(len(dist)*(hi-lo))))
    a0=np.column_stack([np.interp(step,dist,path[:,k])for k in (0,1)])
    unit_norm=np.column_stack([np.interp(step,dist,normal[:,k])for k in (0,1)])
    # A single turn of the surface moves down the strand as it tightens.
    flex=.5+.3*sin(pi*(t/period-.35))
    roll=np.sin(pi*step)**2
    tension=1+roll*(.41-.72*np.exp(-((step-flex)/.088)**2))
    rad=(w+step*(h-w))*.5*tension
    return (a0,unit_norm,rad,step,(x,y),(u0,v),flex,lo,hi)

def pass_one(c,trip,t,parts):
    packet=rails(trip,t,parts)
    if packet is None:return
    pts,ortho,r,step,p0,p1,mid,lo,hi=packet
    a,b=pts-ortho*r[:,None],pts+ortho*r[:,None]
    left,right=tuple(a.T),tuple(b.T)
    tint='ec8b19' if trip.hot else '7a42d8'
    shine='ffca55' if trip.hot else 'aa87ff'
    dark=blend(tint,INK,.23)
    source=parts[trip.first.position].motion.ink
    dest=parts[trip.last.position].motion.ink
    # The highlight is cut out of the silk, never offset from its contour.
    body=strip_shape(left,right,0,1)
    sw=[source,tint,shine,dark,tint,dest]
    stops=[0,.17,.43,.58,.82,1]
    c.drawPath(body,grad(c,p0,p1,sw,stops))
    wobble=.08+.64*np.exp(-((step-mid)/.11)**2)
    maskpath=strip_shape(left,right,wobble,wobble+.10)
    c.drawPath(maskpath,grad(c,p0,p1,[source,shine,blend(shine,SNOW,.6),tint,dest],[0,.16,.52,.86,1]))
    # An advancing end has a rounded bevel. At a join it flattens to
    # the exact width of the corresponding horizontal stroke.
    for index,fraction,col in [(0,lo,tint),(-1,1-hi,shine)]:
        cap=u(fraction,0,.065)
        if cap<.01:continue
        vec=ortho[index];tan=np.array([-vec[1],vec[0]])
        p=pts[index]
        # Use the same gradient as the turning face to hide the joint.
        angle=np.linspace(0,np.pi,19)
        turn=-1 if index==0 else 1
        q=p+np.outer(np.cos(angle)*r[index],vec)
        q+=turn*np.outer(np.sin(angle)*r[index]*cap,tan)
        cover=sk.Path()
        cover.addPoly([tuple(z)for z in q.tolist()],True)
        c.drawPath(cover,grad(c,p0,p1,sw,stops))

def strip_shape(a,b,p,q):
    ax,ay=a;bx,by=b
    p0=np.column_stack((ax+p*(bx-ax),ay+p*(by-ay)))
    p1=np.column_stack((ax+q*(bx-ax),ay+q*(by-ay)))
    path=sk.Path()
    path.addPoly([tuple(z)for z in np.vstack((p0,p1[::-1])).tolist()],True)
    return path

def transfers(c,q,bodies):
    for trip in TRIPS:
        t=(q-trip.start)%N
        if t>=trip.stop-trip.start+7:continue
        pass_one(c,trip,t,bodies)
