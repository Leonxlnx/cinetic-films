"""The return press. The first impression is made on dry paper, the last three
in flowing water over another sheet. A reflected pass is visible on the flood.
"""
from strata import *
from current import Current
from spray import Spray
STAMP_FORM=[
    ('I',mast()[1],150,76,366,924,0),
    ('did',shape('did','Italic',-.016)[0],587,145,1018,852,1),
    ('.',shape('.','Roman',-.017)[0],1647,850,142,147,0)
]
STAMP_LENS=[
    (31.991,-.653,.484,-.118,0.,90.,.0,.38,54.2),
    (32.032,-.653,.481,-.127,.0,88.,-.8,.397,55.6),
    (32.151,-.646,.458,-.187,4.7,71.,-4.1,.569,55.7),
    (32.334,-.648,.223,-.267,17.1,52.,-11.2,.815,66.4),
    (32.482,-.637,.092,-.356,18.,43.,-9.9,.934,66.3),
    (32.668,-.578,.076,-.286,11.27,43.89,-4.78,1.195,65.2),
    (32.951,-.099,.159,-.146,-9.6,58.,4.9,1.482,64.),
    (33.108,.039,.096,-.071,-12.1,61.,6.1,1.552,63.3),
    (33.315,.239,.083,-.113,-14.,55.,5.72,1.591,64.4),
    (33.625,.478,.049,-.292,-18.,49.,3.31,1.149,62.2),
    (33.793,.381,.049,-.235,-14.5,53.,1.7,1.291,61.6),
    (34.13,.027,.014,-.023,-3.19,77.,-.57,1.81,56.9),
    (34.456,.0,.0,.0,.0,88.,-.44,1.986,53.725),
    (34.797,.0,.0,.0,.0,90.,.0,1.975,TOPDOWN)
]
def here_again(c,inks=(TEXT_INK,INK)):
    c.clear(color(PAGE))
    for _,q,x,y,w,h,tone in STAMP_FORM:fit(c,q,x,y,w,h,inks[tone])
def strike_view(t):
    x,y,z,a,e,r,d,l=trace(STAMP_LENS,t)
    pressure=sum(pulse(t,tap+.011,.017)*step for tap,step in zip(STAMP_KEYS,(.021,.021,.014)))
    return orbit(float(x+.1*pressure),float(y),float(z-.16*pressure),float(a),float(e),float(r),float(d+pressure),float(l))
def press_coordinates(cam,mirror=False):
    out={}
    for key in ('eye','axis','up','head'):
        x,y,z=cam[key]
        if mirror:y=(.106 if key=='eye' else 0.)-y
        out[key]=(x,z,-y)
    out['lens']=cam['lens']
    out['shiftClip']=cam.get('shiftClip',(0.,0.))
    return out
def press_shift(t):
    offset=[];height=[]
    for j,k in enumerate(STAMP_KEYS):
        rel=t-k
        a=step(rel,[-.5,-.445,-.391][j],0.)
        b=step(rel,.075,[.509,.414,.409][j])
        h=[.36,.651,.58][j]*(1.-a**2.93)+1.104*b**1.84
        h-=.0058*pulse(rel,.012,.018)
        dx=[.0,.415,.331][j]*(1.-a)**1.697+[-1.42,.285,1.26][j]*b**1.557
        dy=[.0,1.046,.39][j]*(1.-a)**1.241+[.26,1.127,-.559][j]*b**1.75
        offset.append((dx,dy));height.append(h)
    return offset,height
class LastPress:
    def __init__(self,ctx,q,resolution):
        self.ctx=ctx
        self.q=q
        self.size=resolution
        data=pressure_map([1536,1984,2816][q],STAMP_FORM)
        self.spray=Spray(ctx,data,STAMP_KEYS,q,resolution)
        self.field=ctx.texture(data.shape[1::-1],3,data,dtype='f2')
        self.field.repeat_x=False;self.field.repeat_y=False
        self.field.build_mipmaps()
        self.current=Current(ctx,q,None,None,resolution,data,STAMP_KEYS)
        self.substrate=a=program(ctx,'full.vert','damp.frag')
        self.page=ctx.vertex_array(a,[])
        send(a,dict(field=10,pulp=9,taps=STAMP_KEYS))
        self.stamp=p=program(ctx,'metal.vert','metal.frag')
        send(p,dict(field=10,pulp=9))
        self.items=[]
        self.gauges=(.124,.116,.103)
        for j,(s,shape,x,y,w,h,ink) in enumerate(STAMP_FORM):
            mesh=solid(shape,w/960,h/960,self.gauges[j])
            plane=ctx.vertex_array(p,[(ctx.buffer(mesh),'3f 3f','vertex','normal')])
            base=((x+w*.5)/960-1,.5625-(y+h)/960)
            self.items.append((plane,base))
        size=tuple(i//2 for i in resolution)
        self.echo=ctx.texture(size,4)
        self.echo.repeat_x=self.echo.repeat_y=False
        self.glow=ctx.framebuffer([self.echo],ctx.depth_renderbuffer(size))
    def copper(self,cam,t,offset,height,mirror):
        if mirror:self.glow.use();self.glow.clear(.0,.0,.0,.0)
        send(self.stamp,dict(**press_coordinates(cam,mirror),clock=t-WET+.03))
        for j,(mesh,(x,z)) in enumerate(self.items):
            u,v=offset[j]
            deep=self.gauges[j]
            lift=height[j]
            if lift>.825 or abs(u)>1. or abs(v)>.946:continue
            send(self.stamp,dict(origin=(x+u,z+v,-deep-lift),offset=(u,v),word=j,deep=deep))
            mesh.render()
    def draw(self,fb,t,camera=None,offset=(0.,0.)):
        cam=dict(strike_view(t) if camera is None else camera,shiftClip=offset)
        ctx=self.ctx
        self.field.use(10)
        offset,height=press_shift(t)
        ctx.enable_only(gl.DEPTH_TEST)
        self.copper(cam,t,offset,height,True)
        fb.use();fb.clear(.04,.0,.0,1.)
        send(self.substrate,dict(**cam,clock=t,shiftx=tuple(x for x,y in offset),shifty=tuple(y for x,y in offset),
                                altitude=tuple(height),metalDepth=self.gauges))
        self.page.render(vertices=3)
        self.copper(cam,t,offset,height,False)
        if t<34.428:
            self.echo.use(21)
            self.current.draw(fb,t,cam)
            if any(-.036<t-s<.334 for s in STAMP_KEYS):
                self.spray.draw(t,cam,fb,self.current.dry,self.current.picture)
        return cam
def check(args):
    w=args.w;h=w*9//16
    ctx=gl.create_standalone_context(require=430)
    fb=ctx.framebuffer([ctx.texture((w,h),4)],ctx.depth_renderbuffer((w,h)))
    stone=ctx.texture((1024,1024),4,rock_atlas())
    stone.build_mipmaps();stone.use(6)
    pulp=ctx.texture((1024,1024),4,fiber_map())
    pulp.build_mipmaps();pulp.use(9)
    bw=1152;bh=bw*9//16
    pages=ctx.texture_array((bw,bh,7),3)
    pages.write(plate_map(6,bw),viewport=(0,0,6,bw,bh,1))
    pages.build_mipmaps();pages.repeat_x=pages.repeat_y=False;pages.use(4)
    vol=LastPress(ctx,args.q,(w,h))
    folder=S/args.o;folder.mkdir(exist_ok=True)
    for t in args.t:
        guard.budget(PROJECT)
        vol.draw(fb,t)
        q=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape((h,w,3))[::-1].copy()
        encode(folder/f'{t:.3f}.jpg',q)
    vol.current.flow.state()
if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser()
    p.add_argument('-w',default=512,type=int)
    p.add_argument('-q',default=0,type=int)
    p.add_argument('-o',default='stamp-a')
    p.add_argument('-t',type=float,nargs='+',required=True)
    check(p.parse_args())
