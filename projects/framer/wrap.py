"""One edition at two viewport widths. Its press sheet is lifted from the bed."""
from afterword import *
ROLL_PITCH=63.
def proof_time(t):
    x,y,w,h=LAST_WIDE
    px=x+.5*w
    py=y+.5*h
    curve=[
        (EXPAND,px,py,1920./w,.0),
        (34.934,px-8.,py-5.,3.519,.0),
        (35.235,1019.,624.,1.539,.0),
        (35.533,964.,551.,1.044,.0),
        (35.856,960.,540.,1.008,.0),
        (36.445,960.,540.,1.001,.0),
        (36.811,960.,521.,.963,.0),
        (37.113,960.,507.,.904,.0),
        (37.292,960.,507.,.906,.05),
        (37.561,960.,507.,.916,.263),
        (37.856,960.,507.,.919,.505),
        (38.259,960.,507.,.904,.979),
        (38.389,960.,507.,.913,1.),
        (38.687,960.,507.,.917,.993),
        (38.91,960.,507.,.922,1.),
        (WIND,960.,507.,.927,1.)]
    x,y,s,p=trace(curve,t)
    return float(x),float(y),float(s),float(p)
def phone(c,t,edition=0):
    x,y,z,p=proof_time(t)
    w=spine_size(p)
    c.clear(color(PAGE))
    if z<1.014:
        crop(c,plate('walls','slate',1792),0,0,1920,1080,z=1.074+.15*p,cx=.51,cy=.536-.019*p)
        rr(c,0,0,1920,1080,0,0x210302,.43)
        title(c,-187,143,2294,791,CHALK,.552)
    frame(c,960,540,z,(x+(w-1920.)*.5,y))
    if z<1.014:
        rr(c,-1.,-59.,w+5,1148,17,0x180903,.59,0,16.)
        box(c,0,-61,w,1141,13.)
        address(c,w)
    contents(c,p,edition)
    c.restore()
def signed(c):
    c.clear(color(PAGE))
    mark(c,960,540,242.,'Wordmark','Black')
def coating(w):
    surf,c=sheet(w)
    signed(c)
    return surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
def pass_time(t,pitch):
    a=radians(pitch)
    direction=(cos(a),sin(a))
    limit=abs(cos(a))+.5625*abs(sin(a))
    keys=[
        (WIND,-limit-.001,.044),
        (39.421,-limit+.104,.126),
        (39.695,-limit*.37,.194),
        (40.127,limit*.29,.193),
        (40.628,limit+.094,.148),
        (DONE,limit+.504,.129)]
    sweep,r=trace(keys,t)
    return dict(direction=direction,sweep=float(sweep),radius=float(r),clock=t)
class Colophon:
    def __init__(self,ctx,q,resolution,pitch=ROLL_PITCH):
        self.ctx=ctx
        self.pitch=pitch
        self.q=q
        self.w,self.h=resolution
        self.brand=ctx.texture(resolution,4,coating(self.w))
        self.printed=ctx.texture(resolution,4)
        self.brand.repeat_x=self.brand.repeat_y=False
        self.printed.repeat_x=self.printed.repeat_y=False
        self.empty=a=program(ctx,'full.vert','blanket.frag')
        self.back=ctx.vertex_array(a,[])
        self.cover=b=program(ctx,'reel.vert','reel.frag')
        for p in (a,b):send(p,dict(ed=23,brand=24,pulp=9))
        nx=207 if q==0 else 313
        ny=119 if q==0 else 176
        xy=np.array(np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)),'f').transpose(1,2,0).copy()
        self.page=ctx.vertex_array(b,[(ctx.buffer(xy),'2f','coord')],ctx.buffer(tris(ny,nx)))
        self.last=None
    def draw(self,fb,t,draw_type=None):
        shot=min(WIND,t)
        if self.last!=shot:
            if draw_type is None:
                surf,c=sheet(self.w)
                phone(c,shot)
                pix=surf.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
                self.printed.write(pix)
            else:draw_type(self.printed,phone,shot)
            self.last=shot
        fb.use();fb.clear(.4,.1,.02,1.)
        self.printed.use(23);self.brand.use(24)
        self.ctx.enable_only(gl.NOTHING)
        args=pass_time(t,self.pitch)
        send(self.empty,args)
        self.back.render(vertices=3)
        if WIND<t<DONE:
            self.ctx.enable_only(gl.DEPTH_TEST)
            send(self.cover,args)
            self.page.render()
def check(args):
    w=args.w;h=w*9//16
    ctx=gl.create_standalone_context(require=430)
    fb=ctx.framebuffer([ctx.texture((w,h),4)],ctx.depth_renderbuffer((w,h)))
    pulp=ctx.texture((1024,1024),4,fiber_map())
    pulp.build_mipmaps();pulp.use(9)
    vol=Colophon(ctx,args.q,(w,h),args.pitch)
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
    p.add_argument('-o',default='wrap-a')
    p.add_argument('--pitch',type=float,default=ROLL_PITCH)
    p.add_argument('-t',type=float,nargs='+',required=True)
    check(p.parse_args())
