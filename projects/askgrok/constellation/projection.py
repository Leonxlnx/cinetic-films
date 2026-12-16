"""Perspective-correct UI drawing. Motion and lens blur are in final display pixels."""
from .space import *
from .exposure import over,soft_ink
from movement import weights

@dataclass
class Print:
    bounds:tuple
    draw:object
    rate:float=1.
    levels:object=None
    def source(self,target):
        """Use true minification levels before the perspective transform."""
        l,u,r,d=self.bounds
        if self.levels is None:
            pg=Page(r-l,d-u,rate=self.rate)
            with pg.group(-l,-u):self.draw(pg)
            self.levels=[pg.ready()]
        tex=self.levels[0]
        level=0
        while tex.shape[0]>28 and target*(r-l)<tex.shape[1]*.54:
            level+=1
            if len(self.levels)<=level:
                h,w=tex.shape[:2]
                self.levels.append(cv2.resize(tex,((w+1)//2,(h+1)//2),interpolation=cv2.INTER_AREA))
            tex=self.levels[level]
        h,w=tex.shape[:2]
        return tex,A([[(r-l)/w,0.,l],[0.,(d-u)/h,u],[0.,0.,1.]])

def expanded(box,edge):
    x,y,r,d=box
    return math.floor(x-edge),math.floor(y-edge),math.ceil(r+edge),math.ceil(d+edge)

@lru_cache(maxsize=160)
def label_print(msg,part='full'):
    design=layout(msg)
    r=design.body
    scale=1.44 if msg in (QUESTION,DAY,HOUR,ANSWER) else .69
    if part=='full':
        box=expanded((0.,-3.,design.width,design.height),9.)
        def draw(g):row(g,msg)
    elif part=='person':
        box=expanded((0.,-3.,max(design.time.ink[2],340.),design.height),9.)
        def draw(g):
            byline(g,msg)
            reactions(g,msg)
    elif part=='avatar':
        box=expanded((0.,0.,136.,136.),6.)
        def draw(g):picture(g,msg.user)
    elif part=='author':
        box=expanded((155.,-7.,design.time.ink[2],65.),6.)
        def draw(g):
            with g.clip(152.,-9.,design.time.ink[2]-146.,89.):byline(g,msg)
    elif part=='body':
        box=expanded(r.ink,19.)
        def draw(g):wording(g,msg)
    else:
        chunk=r.select(part)
        box=expanded(chunk.ink,6.)
        def draw(g):g.text(chunk,BODY)
    return Print(box,draw,scale)

def speed(t,pose,local,shutter=.31):
    if callable(pose):
        def at(u):return camera(u).pixels(pose(u).world(*local))[:2]
    else:
        anchor=pose.world(*local)
        def at(u):return camera(u).pixels(anchor)[:2]
    return np.clip(at(t+.5*shutter)-at(t-.5*shutter),-85.,85.)

@dataclass(frozen=True)
class Projected:
    stamp:Print
    H:object
    quad:object
    z:float
    dx:float
    dy:float
    mag:float
    blur:float
    alpha:float

def inspect(t,pose,stamp,alpha=1.,*,sharp=1.,shutter=.28,max_blur=30.,contact=None):
    if alpha<.003:return None
    sheet=pose(t) if callable(pose) else pose
    view=camera(t)
    h=view.lens(sheet)
    x,y,r,d=stamp.bounds
    q=projected(h,corners(r-x,d-y,x,y))
    z=float(np.mean(q[:,2]))
    if z<NEAR+74. or np.min(q[:,2])<84.:return None
    visible=bounds(q)
    if visible[0]>2048. or visible[1]>1208. or visible[2]<-128. or visible[3]<-128.:return None
    local=contact if contact is not None else (.5*(x+r),.5*(y+d))
    dx,dy=speed(t,pose,local,shutter)
    sigma=min(max_blur,float(view.blur(z))*sharp)
    mag=float(np.linalg.norm(q[1,:2]-q[0,:2]))/(r-x)
    if mag<.032:return None
    return Projected(stamp,h,q,z,float(dx),float(dy),mag,sigma,bound(alpha))

def bounds(q):
    return float(q[:,0].min()),float(q[:,1].min()),float(q[:,0].max()),float(q[:,1].max())

def place(pg,pixels,x,y,w,h,alpha):
    over(pg,pixels,x,y,w,h,alpha)

def raster(pg,p):
    if not p or p.alpha<.003:return
    q=pg.rate
    motion=math.hypot(p.dx,p.dy)
    if p.blur*q<.22 and motion*q<.53 and p.alpha>.999:
        with pg.group():
            pg.canvas.concat(to_skia(p.H))
            p.stamp.draw(pg)
        return
    l,u,r,d=bounds(p.quad)
    width=min(41.,motion)
    halo=4.+p.blur*3.+width*.55
    # The in-focus plane gets output resolution. Outlying planes are explicitly
    # low-pass filtered and can be integrated in proportion to their confusion disk.
    density=min(q,max(.087,1.77/max(.001,p.blur)))
    a=math.floor(max(l-halo,-halo)*density)
    b=math.floor(max(u-halo,-halo)*density)
    w=math.ceil(min(r+halo,1920.+halo)*density)-a
    h=math.ceil(min(d+halo,1080.+halo)*density)-b
    if w<2 or h<2:return
    src,to_world=p.stamp.source(density*p.mag)
    raster_map=A([[density,0.,-a-.5],[0.,density,-b-.5],[0.,0.,1.]])
    out=raster_map@p.H@to_world@A([[1.,0.,.5],[0.,1.,.5],[0.,0.,1.]])
    tile=cv2.warpPerspective(src,out,(w,h),flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT)
    if motion*density>.63:
        kernel=weights(p.dx*density,p.dy*density,limit=41.*density)
        if kernel is not None:
            tile=cv2.filter2D(tile,-1,kernel,borderType=cv2.BORDER_CONSTANT)
    sigma=p.blur*density
    if sigma>.32:
        tile=cv2.GaussianBlur(tile,(0,0),sigma,borderType=cv2.BORDER_CONSTANT)
    place(pg,tile,a/density,b/density,w/density,h/density,p.alpha)

def draw_sheet(pg,t,pose,msg,alpha=1.,part='full',**options):
    source=label_print(msg,part)
    packet=inspect(t,pose,source,alpha,**options)
    raster(pg,packet)
    return packet

def soft_pad(pg,quad,level=.67,blur=61.,expansion=12.):
    """Darken behind a close in-focus line without adding a card or a hard edge."""
    if level<.003:return
    x,y,r,d=bounds(quad)
    if r<0. or d<0. or x>1920. or y>1080.:return
    pad=expansion
    path=sk.Path()
    path.addRoundRect(rectangle(x-pad,y-pad,r-x+2.*pad,d-y+2.*pad),blur*1.35,blur*1.35)
    soft_ink(pg,path,BACK,level,blur)
