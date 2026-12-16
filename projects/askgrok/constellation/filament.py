"""Tapered reply paths in world space, integrated into the focus and exposure planes."""
from .network import *
from .rays import Ray,draw_rays,glow_point,flare,screen,bloom,interpolate_path

@lru_cache(maxsize=24)
def cubic_basis(count):
    u=np.linspace(0.,1.,count)
    v=1.-u
    return np.stack((v**3,3.*v*v*u,3.*v*u*u,u**3),axis=1)

def cubic(a,b,c,d,count=49):
    return cubic_basis(count)@A([a,b,c,d])

def connect(*arcs):
    return np.vstack([v[:-1] for v in arcs[:-1]]+[arcs[-1]])

def portion(pts,a,b):
    if b<=0. or a>=1. or a>=b:return None
    if a<=0. and b>=1.:return pts
    a=bound(a)*(len(pts)-1)
    b=bound(b)*(len(pts)-1)
    left,right=int(math.floor(a)),int(math.floor(b))
    def spot(i,s):
        return pts[i]+(pts[min(i+1,len(pts)-1)]-pts[i])*(s-i)
    return np.vstack((spot(left,a),pts[left+1:right+1],spot(right,b)))

def trace_path(points):
    q=sk.Path()
    q.moveTo(*points[0,:2])
    for point in points[1:,:2].tolist():q.lineTo(*point)
    return q

@lru_cache(maxsize=128)
def diffused(sigma):
    return sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,sigma,True)

def stroke(pg,path,width,color,alpha,blur=0.,light=False):
    if alpha<.003 or width<.075:return
    if blur>.42 and not light:return soft_ink(pg,path,color,alpha,blur,width)
    brush=inkpaint(color,alpha,width)
    if blur>.42:brush.setMaskFilter(diffused(round(blur,1)))
    if light:brush.setBlendMode(sk.BlendMode.kPlus)
    pg.canvas.drawPath(path,brush)

@dataclass(frozen=True)
class Segment:
    path:object
    z:float
    width:float
    blur:float
    power:float
    hue:int
    light:float
    def draw(self,g):
        blur=self.blur
        width=self.width
        if blur>2.5:
            # At this size the full confusion disk is much wider than the stroke.
            # Fold its covered area into opacity for out-of-focus branches.
            sigma=min(11.,blur*.81)
            body=math.hypot(width,sigma*1.65)
            fade=width/body
            stroke(g,self.path,body,self.hue,self.power*fade,sigma*.72)
            return
        if self.light>.25:
            stroke(g,self.path,width+2.7,0x55BDF4,self.power*.23,1.8+blur)
        stroke(g,self.path,width,self.hue,self.power,blur)
    def glow(self,g):
        if self.light<.005:return
        radius=max(4.,self.width*2.35+self.blur)
        amount=self.light*self.power*min(1.,(self.width+1.)/radius)
        stroke(g,self.path,radius,0x66D9FF,amount*1.9,light=True)

class Tracks:
    def __init__(self,t):
        self.t=t
        self.cam=camera(t)
        self.items=[]
        self.rays=[]
    def segment(self,coords,width,strength,color,glow,sharp):
        if strength<.007 or len(coords)<2:return
        x,y,r,d=bounds(coords)
        if r<-120. or d<-120. or x>2040. or y>1200.:return
        depth=float(np.mean(coords[:,2]))
        if depth<NEAR:return
        dist=self.cam.blur(depth)*sharp
        actual=min(width*F/depth,14.)
        fade=smooth(depth,132.,405.)
        if actual<1.:
            fade*=actual
            actual=1.
        if fade*strength<.005:return
        self.items.append(Segment(trace_path(coords),depth,actual,dist,strength*fade,color,glow))
    def path(self,points,width,strength,color,glow=.0,sharp=.85):
        if strength<.005 or points is None:return
        xy=self.cam.pixels(points)
        ok=xy[:,2]>NEAR
        if not np.any(ok):return
        origin=0
        count=len(points)
        # Split where a path crosses the focal plane or a strong depth transition.
        while origin<count-1:
            if not ok[origin]:
                origin+=1
                continue
            end=origin+1
            base=xy[origin,2]
            while end<count and ok[end]:
                if abs(base-xy[end,2])>max(380.,base*.38):
                    end+=1
                    break
                end+=1
            if end-origin>=2:
                self.segment(xy[origin:end],width,strength,color,glow,sharp)
                origin=end-1
            else:origin=end
    def flow(self,points,a,b,power=1.,width=3.45,mix=1.):
        if power<.005:return
        progress=part(self.t,a,b)
        q=(self.t-a)/(b-a)
        if q<=0.:return
        rich=len(points)>=40
        if rich:
            self.rays.append(Ray(points,q,power,width*(2.03 if self.t>=966. else 1.60),self.t>=966.))
        amount=.23 if self.t>=966. else .47
        self.path(portion(points,0.,progress),width,amount*power*mix,0x86C8DB,.61,.58)
        if rich:return
        for span,mul,level,ink,glow in [
            (.34,1.2,.65,0x50D9FF,.92),
            (.14,1.15,.85,0x80EDFF,1.25),
            (.043,.90,1.,0xE2FCFF,1.45)]:
            self.path(portion(points,q-span,q),width*mul,level*power,ink,glow,.48)

def part(t,b,e):
    return bound((t-b)/(e-b))

def elbow(a,b):
    p=a.world(68.,137.)
    q=b.world(68.,0.)
    return cubic(p,a.world(68.,193.),b.world(68.,-38.),q,12)

@lru_cache(maxsize=1)
def network_segments():
    arcs=[]
    for group in network():
        for a,b in zip(group.poses[:-1],group.poses[1:]):
            arcs.append((elbow(a,b),2.6,.65,0x7094A8,.0))
    # Long replies connect conversations that are part of the same handoff.
    # Their starts and ends always belong to actual senders, never free dots.
    chains=((0,3,7,10,16,24),(1,4,9,14,17,25,27),
            (2,6,12,15,18,23,26),(5,8,11,19,28),(13,20,21,22,29))
    all_groups=network()
    for c,indices in enumerate(chains):
        for j,(a,b) in enumerate(zip(indices,indices[1:])):
            u=all_groups[a].point(-1,68.,136.)
            v=all_groups[b].point(0,68.,0.)
            sign=(-1.)**(j+c)
            side=sign*(240.+(53.*j)%310.)
            reach=(v-u)
            control1=u+.24*reach+A([side,440.+(j*31)%229,245.])
            control2=v-.21*reach+A([-side*.92,-300.-(j*95)%321,-184.])
            arc=cubic(u,control1,control2,v,63)
            arcs.append((arc,2.4+(j%3)*.65,.50+(.13 if c%2 else 0.),0x6C9EBC,.32))
    return arcs

@lru_cache(maxsize=1)
def trunk():
    root=ORIGIN.world(68.,138.)
    branch=camera(714.).world(1005.,802.,2215.)
    join=camera(734.).world(1007.,618.,1840.)
    p1=cubic(root,root+A([0.,368.,28.]),branch+A([-616.,171.,-160.]),branch,74)
    p2=cubic(branch,branch+A([540.,-128.,170.]),join+A([563.,422.,-468.]),join,63)
    return connect(p1,p2)

def incoming(t,piece):
    start=trunk()[-1]
    end=piece.anchor(t).world(68.,2.)
    if piece==DAY_PICK:
        return cubic(start,start+A([-515.,-400.,202.]),end+A([558.,-303.,-217.]),end,87)
    return cubic(start,start+A([312.,-628.,245.]),end+A([326.,-428.,-209.]),end,105)

def final_link(t,piece):
    sender=piece.label(t)
    a=sender.world(68.,136.)
    text=piece.piece(t)
    l,u,r,d=piece.run.ink
    b=text.world(l-19.,BASE+29.)
    c=text.world(r+5.,BASE+29.)
    dest=GOAL.world(68.,68.)
    if piece==DAY_PICK:
        mid=camera(846.).world(1590.,578.,1548.)
        start=A([667.,17.,160.])
        tangent=A([122.,319.,-313.])
        arrival=A([-867.,581.,-550.])
        counts=51,93
    else:
        mid=camera(849.).world(1616.,477.,1421.)
        start=A([433.,4.,301.])
        tangent=A([-119.,-212.,-258.])
        arrival=A([-501.,-273.,-696.])
        counts=58,95
    # Match the first derivative of the cubic at the bend. The lower reply
    # crosses above and the upper crosses below before they rejoin the bot.
    tail=cubic(c,c+start,mid-tangent*(counts[0]-1.)/(counts[1]-1.),mid,counts[0])
    release=cubic(mid,mid+tangent,dest+arrival,dest,counts[1])
    lip=cubic(a,sender.world(68.,186.),text.world(l-51.,BASE+29.),b,24)
    underline=cubic(b,text.world(l+31.,BASE+29.),text.world(r-35.,BASE+29.),c,25)
    return lip,underline,connect(tail,release)

def collect(t):
    traces=Tracks(t)
    amp=visibility(t)*(1.-.33*smooth(t,755.,789.))
    for arc,width,level,tint,glow in network_segments():
        traces.path(arc,width,amp*level,tint,glow)
    traces.flow(trunk(),682.,733.,1.-smooth(t,756.,795.),4.6)
    for i,piece in enumerate(PICKS):
        arc=incoming(t,piece)
        traces.flow(arc,733.,piece.mark,1.-smooth(t,802.,849.),4.25)
        lip,under,out=final_link(t,piece)
        traces.flow(lip,piece.mark-2.,piece.mark+8.,piece.hold(t),3.7)
        traces.flow(under,piece.mark+4.,piece.mark+14.,piece.sweep(t),3.4)
        traces.flow(out,799.+8.*i,893.+7.*i,1.-smooth(t,901.,931.),4.45,
                    1.-smooth(t,835.+4.*i,879.+4.*i))
    return traces

def irradiate(pg,segments):
    lit=[s for s in segments if s.light>.05 and s.power>.02]
    if not lit:return
    low=Page(rate=.25,back=0)
    for e in lit:e.glow(low)
    bloom(pg,low,[(1.9,1.1),(5.7,1.6),(14.,1.4)],.88)
