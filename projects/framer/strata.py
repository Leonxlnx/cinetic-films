"""A fore-edge painting. Each signature has its own angled paper profile.
The camera looks straight down at the web page, then descends alongside it.
"""
from editor import *
from contour import Mesa
from current import Current,FLOOD
RELIEF=28.395
WORD_TIME=30.37
STOCK=.9375
def orbit(x,y,z,azimuth,elevation,roll,distance,hfov):
    a,e,r=map(radians,(azimuth,elevation,roll))
    target=V(x,y,z)
    head=V(-cos(e)*sin(a),-sin(e),cos(e)*cos(a))
    side=V(cos(a),0,sin(a));high=np.cross(head,side)
    axis=side*cos(r)+high*sin(r)
    up=high*cos(r)-side*sin(r)
    eye=target-head*distance
    return dict(eye=tuple(eye),axis=tuple(axis),up=tuple(up),head=tuple(head),lens=1/tan(radians(hfov)*.5))
TOPDOWN=degrees(2*atan(1/1.975))
GLASS=[
    (SHELF,   0.,0.,0.,0.,90.,0.,1.975,TOPDOWN),
    (24.47,  -.005,.0,-.002,-.23,89.41,.03,1.955,53.42),
    (24.778, -.012,.0,-.003,-.16,88.43,.19,1.929,53.18),
    (25.01, -.013,0.,.0,0.,87.9,-.35,1.928,54.1),
    (25.39, .041,-.052,-.267,9.,56.,-6.,1.463,61.3),
    (25.681, .116,-.203,-.495,31.,29.,-11.,1.126,71.3),
    (25.952, .112,-.355,-.497,46.,14.,-8.7,1.211,71.25),
    (26.207, .067,-.404,-.496,27.,6.5,-2.,1.384,64.9),
    (26.47, -.025,-.458,-.553,-9.,1.6,2.7,1.655,60.9),
    (26.855,-.044,-.463,-.583,-15.6,.72,3.8,2.031,57.74),
    (27.325,.009,-.472,-.578,-3.,.21,.67,1.967,57.31),
    (27.761,.002,-.471,-.577,3.8,.01,-.44,1.942,57.84),
    (28.215,.037,-.468,-.505,19.,1.15,-2.,2.11,59.31),
    (RELIEF,.042,-.438,-.39,29.,6.21,-4.7,2.191,60.36),
    (28.764,.164,-.296,-.423,38.,18.,-7.9,1.942,61.36),
    (29.09, .014,-.052,-.219,19.,33.,-10.6,1.691,64.3),
    (29.374,.0,.086,-.073,8.52,49.57,-5.1,1.821,60.61),
    (29.796,.0,.106,-.053,2.03,72.44,-.35,1.951,54.65),
    (30.387,.0,.12,-.013,.002,85.661,.0,1.967,53.01),
    (30.833,.0,.129,-.006,.0,88.788,.0,1.922,53.543),
    (31.138,.0,.146,.0,.0,90.,.0,1.865,54.491),
    (31.421,-.009,.147,-.008,.0,90.,-.27,1.821,54.48),
    (31.606,-.057,.183,-.059,.0,90.,-3.1,1.56,53.79),
    (31.746,-.142,.203,-.116,.0,90.,-10.18,.784,47.79),
    (31.93,-.15893,.212,-.12879,.0,90.,-10.976,.272,34.19),
    (32.002,-.15725,.212,-.12834,.0,90.,-10.176,.226,29.24),
]
def shelf_view(t):return orbit(*map(float,trace(GLASS,t)))
def fore_edge(width=1920,face='Roman'):
    img,c=sheet(width)
    c.clear(color(0))
    fit(c,'Long',124,70,1666,935,W,face,-.029)
    return pixels(img)[:,:,0].copy()
def signature(ctx,p,n):
    # Three exposed sides, an eased lip and short portions of each adjacent
    # page face. Hidden interior faces do not need to be drawn.
    coords=[];indices=[]
    def index(a):
        s=np.array(a,'f')
        indices.append(tris(*s.shape[:2])+len(coords))
        coords.extend(s.reshape((-1,s.shape[-1])))
    profile=[(.034,.12),(.0,.0),(1.,.0),(.947,.12)]
    mesh=[]
    for u in np.linspace(0,1,n):
        mesh.append([((u-.5)*2.,a,-.5625+d,0.,d) for a,d in profile])
    index(mesh)
    for i in [-1,1]:
        mesh=[]
        for v in np.linspace(0,1,16):
            mesh.append([(i*(1.-d),a,(v-.5)*1.125,float(i),d) for a,d in profile])
        index(mesh)
    return ctx.vertex_array(p,[(ctx.buffer(np.asarray(coords,'f')),'3f 2f','vertex','rim')],ctx.buffer(np.concatenate(indices).astype('uint32')))
def paper_top(ctx,p,n):
    coords=[]
    for u in np.linspace(-1,1,n):
        coords.append([(u,0.,v,3.,0.) for v in np.linspace(-.5625,.5625,17)])
    return ctx.vertex_array(p,[(ctx.buffer(np.asarray(coords,'f')),'3f 2f','vertex','rim')],ctx.buffer(tris(n,17)))
class Volume:
    def __init__(self,ctx,q,ink='Roman'):
        self.ctx=ctx
        self.q=q
        self.num=[72,96,124][q]
        self.mesa=None
        self.current=None
        self.edge=p=program(ctx,'stack.vert','stack.frag')
        self.box=program(ctx,'full.vert','floor.frag')
        self.room=ctx.vertex_array(self.box,[])
        send(self.box,dict(stock=STOCK,pulp=9,stone=6))
        send(p,dict(stock=STOCK,pages=4,pulp=9,paintwork=13,stone=6,count=self.num))
        n=[77,119,145][q]
        self.spine=signature(ctx,p,n)
        self.top=paper_top(ctx,p,n)
        image=fore_edge(2400 if q==2 else 1728,ink)
        self.mural=ctx.texture(image.shape[::-1],1,image)
        self.mural.build_mipmaps()
        self.mural.repeat_x=self.mural.repeat_y=False
        self.mural.anisotropy=4 if q else 2
    def draw(self,fb,t,camera=None,offset=(0.,0.)):
        ctx=self.ctx
        cam=dict(shelf_view(t) if camera is None else camera,shiftClip=offset)
        fb.use();fb.clear(.42,.01,.004,1.)
        self.mural.use(13)
        ctx.enable_only(gl.NOTHING)
        state=dict(**cam,clock=t)
        send(self.box,state);self.room.render(vertices=3)
        ctx.enable_only(gl.DEPTH_TEST)
        send(self.edge,state)
        if t<27.881:self.top.render()
        if t>=24.897:self.spine.render(instances=self.num)
        if t>=27.881:
            if self.mesa is None:self.mesa=Mesa(ctx,self.q)
            self.mesa.draw(fb,t,cam)
        if t>=FLOOD:
            if self.current is None:self.current=Current(ctx,self.q,self.mesa.terrain,self.mesa.layers,fb.size)
            self.current.draw(fb,t,cam)
        return cam
def check(args):
    from press import fiber_map
    w=args.w;h=w*9//16
    ctx=gl.create_standalone_context(require=430)
    fb=ctx.framebuffer([ctx.texture((w,h),4)],ctx.depth_renderbuffer((w,h)))
    stone=ctx.texture((1024,1024),4,rock_atlas())
    stone.build_mipmaps();stone.use(6)
    pulp=ctx.texture((1024,1024),4,fiber_map())
    pulp.build_mipmaps();pulp.use(9)
    bw=1152;bh=bw*9//16
    pages=ctx.texture_array((bw,bh,7),3)
    for j in (3,6):pages.write(plate_map(j,bw),viewport=(0,0,j,bw,bh,1))
    pages.build_mipmaps()
    pages.repeat_x=pages.repeat_y=False
    pages.use(4)
    vol=Volume(ctx,args.q,args.face)
    folder=S/args.o;folder.mkdir(exist_ok=True)
    for t in args.t:
        guard.budget(PROJECT)
        vol.draw(fb,t)
        q=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape((h,w,3))[::-1].copy()
        encode(folder/f'{t:.3f}.jpg',q)
if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser()
    p.add_argument('-w',default=512,type=int)
    p.add_argument('-q',default=0,type=int)
    p.add_argument('-o',default='stack-a')
    p.add_argument('--face',default='Roman')
    p.add_argument('-t',type=float,nargs='+',required=True)
    check(p.parse_args())
