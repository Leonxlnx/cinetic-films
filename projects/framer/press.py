"""Letterpress prologue. Three metal forms strike a fibrous bed in sequence."""
from quarry import *
from journal import *
PRESS=[
    ('I',mast()[1],150,76,366,924,0),
    ('came',shape('came','Roman',-.017)[0],566,72,1204,332,1),
    ('here',shape('here','Italic',-.017)[0],578,429,1188,570,1),
]
def layout(c,full=True,ink=(RUST,SOOT)):
    if full:c.clear(color(CREAM))
    for _,q,x,y,w,h,tone in PRESS:
        fit(c,q,x,y,w,h,ink[tone])
def fiber_map(scale=1024):
    # A seamless paper furnish, with strands at several scales. The seed
    # is fixed so every point stays attached to the sheet while travelling.
    rng=np.random.default_rng(152736)
    n=scale
    def noise(h,w):
        data=rng.standard_normal((h,w),dtype='f')
        pad=2
        data=np.pad(data,((pad,pad),(pad,pad)),mode='wrap')
        out=cv.resize(data,(round(n*(w+pad*2)/w),round(n*(h+pad*2)/h)),interpolation=cv.INTER_CUBIC)
        y,x=(np.array(out.shape)-n)//2
        return out[y:y+n,x:x+n]
    low=noise(21,19)*.36+noise(60,73)*.29+noise(127,121)*.25+noise(238,207)*.22
    mass=noise(258,408)*.38+noise(617,526)*.47+noise(n,n)*.32
    # Embossed fibres oriented around the machine direction. Store a second
    # frequency band for the brushed type and the edges of the print.
    s=np.full((n,n),128,np.uint8)
    c=rng.uniform(-.0,n,(25500,2))
    angles=rng.normal(0.,2.05,len(c))
    lens=rng.uniform(1.,9.,len(c))
    d=np.column_stack([np.cos(angles),np.sin(angles)])*lens[:,None]
    shades=rng.integers(38,227,len(c))
    for p,q,l in zip(c.astype(int),(c+d).astype(int),shades):
        cv.line(s,tuple(p),tuple(q),int(l),1,cv.LINE_AA)
    threads=(s.astype('f')-128.)/65.
    paper=mass*.57+threads*.43+low*.37
    fine=noise(n,32)*.6+noise(n,118)*.29+threads*.28
    data=np.stack((paper,threads,low,fine),axis=2)
    return np.clip(128+data*81,0,255).astype('uint8')
def pressure_map(w=2304,forms=PRESS):
    h=w*9//16
    layers=[]
    for _,q,x,y,a,b,tone in forms:
        img,c=sheet(w)
        c.clear(color(0))
        fit(c,q,x,y,a,b,W)
        field=pixels(img)[:,:,0]
        mask=(field>124).astype('uint8')
        d=cv.distanceTransform(mask,cv.DIST_L2,5)-cv.distanceTransform(1-mask,cv.DIST_L2,5)
        # Distances measured to a pixel centre contain an extra half
        # pixel on either side. Put the edge at the coverage crossing.
        d+=.5+field.astype('f')/255.-2.*mask.astype('f')
        if w>=2048:
            d=vector_rim(q,(x*w/1920,y*w/1920,a*w/1920,b*w/1920),d,ceil(w*.0092))
            d=cv.GaussianBlur(d,(3,3),.445)
        else:d=cv.GaussianBlur(d,(3,3),.595)
        # Keep 0.18 m around every impression. The 16 bit field also
        # preserves enough precision for tiny bevels at a raking angle.
        layers.append(np.clip(d*(2./w),-.18,.18).astype('float16'))
    return np.ascontiguousarray(np.stack(layers,axis=2))
PRESS_LENS=[
    (-.14, -.437,-.62,-.304,-.634,-.441,-.201,24.,40.),
    (.0,   -.40,-.682,-.386,-.636,-.413,-.144,20.,41.),
    (.20,  -.235,-.798,-.517,-.63,-.408,-.065,8.,37.),
    (.48,  -.378,-1.103,-.691,-.662,-.201,0.,-3.,38.),
    (.683, -.471,-1.24,-.851,-.64,-.046,0.,-7.,42.),
    (.86,  .02,-.987,-1.27,-.206,.037,0.,-3.,52.),
    (1.11, -.13,-.51,-1.672,.012,.042,0.,2.8,56.),
    (1.39, .037,-.085,-1.837,0.,.003,0.,.0,57.5),
    (1.926,.0,.0,-1.839,0.,.0,0.,0.,57.072377),
    (2.60,.0,.0,-1.839,0.,.0,0.,0.,57.072377)
]
def print_view(t):
    x,y,z,a,b,c,rot,fov=trace(PRESS_LENS,t)
    eye=V(x,y,z);aim=V(a,b,c)
    perturb=sum(pulse(t,tap+.013,.018)*v for tap,v in zip(TAP,[.014,.016,.018]))
    eye+=V(.12,.58,1.)*perturb
    focus=np.linalg.norm(eye-aim)
    return dict(**camera(eye,aim,float(fov),float(rot)),focus=float(focus),lens_blur=.72*(1.-ramp(t,.56,1.34)))
def print_action(t):
    shifts=[];elevation=[]
    for i,hit in enumerate(TAP):
        lead=[.32,.36,.33][i]
        rel=t-hit
        a=step(rel,-lead,0.)
        b=step(rel,.048,.42 if not i else .29)
        h=1.28*(1.-a**2.8)+(1.34*(b**2))
        if i==0:
            h=.086*(1.-a**2.45)+1.08*(b**2.3)
        h-=.0058*pulse(t,hit+.012,.018)
        dx=(-1. if i!=1 else 1.)*(.46*(1.-a)**2+1.62*b**1.67)
        dy=(.43 if i!=2 else -.54)*((1.-a)**1.95+b**1.25)
        if not i and rel<0.:dx*=.045;dy*=.058
        shifts.append((dx,dy));elevation.append(h)
    return shifts,elevation
class Typebed:
    def __init__(self,ctx,quality):
        self.ctx=ctx
        self.q=quality
        self.surface=program(ctx,'full.vert','paper.frag')
        self.type=program(ctx,'metal.vert','metal.frag')
        self.back=ctx.vertex_array(self.surface,[])
        self.pulp=ctx.texture((1024,1024),4,fiber_map())
        self.pulp.build_mipmaps()
        self.pulp.anisotropy=4 if quality else 2
        data=pressure_map(2880 if quality==2 else 1728)
        self.field=ctx.texture(data.shape[1::-1],3,data,dtype='f2')
        self.field.repeat_x=False;self.field.repeat_y=False
        self.field.build_mipmaps()
        self.forms=[]
        for j,(s,q,x,y,w,h,tone) in enumerate(PRESS):
            height=[.106,.084,.085][j]
            verts=solid(q,w/960,h/960,height)
            arr=ctx.vertex_array(self.type,[(ctx.buffer(verts),'3f 3f','vertex','normal')])
            base=((x+w*.5)/960-1,.5625-(y+h)/960)
            self.forms.append((arr,base,height))
        for p in (self.surface,self.type):
            send(p,dict(pulp=9,field=10,taps=tuple(TAP)))
    def draw(self,fb,t,view=None,offset=(0.,0.)):
        self.pulp.use(9);self.field.use(10)
        cam=dict(print_view(t) if view is None else view,shiftClip=offset)
        shift,alt=print_action(t)
        fb.use();fb.clear(.4,.1,.02,1.)
        self.ctx.enable_only(gl.DEPTH_TEST)
        self.ctx.depth_func='<='
        send(self.surface,dict(**cam,clock=t,shiftx=tuple(x for x,y in shift),shifty=tuple(y for x,y in shift),
                      altitude=tuple(alt),metalDepth=(.106,.084,.085)))
        self.back.render(vertices=3)
        send(self.type,dict(**cam,clock=t))
        for i,(mesh,base,d) in enumerate(self.forms):
            if alt[i]>.99 or abs(shift[i][0])>.92:continue
            dx,dy=shift[i]
            send(self.type,dict(origin=(base[0]+dx,base[1]+dy,-d-alt[i]),offset=shift[i],word=i,deep=d))
            mesh.render()
        self.ctx.enable_only(gl.NOTHING)
        return cam
    def test(self,width,keys,path):
        ctx=self.ctx
        w=width;h=w*9//16
        scene=ctx.texture((w,h),4);scene.repeat_x=scene.repeat_y=False
        z=ctx.depth_texture((w,h));z.compare_func=''
        z.repeat_x=z.repeat_y=False
        fb=ctx.framebuffer([scene],z)
        out=ctx.framebuffer([ctx.texture((w,h),4)])
        develop=program(ctx,'full.vert','emulsion.frag')
        send(develop,dict(pic=0,imageDepth=1,resolution=(w,h),weight=1.,preview=1))
        quad=ctx.vertex_array(develop,[])
        for t in keys:
            guard.budget(PROJECT)
            cam=self.draw(fb,t)
            scene.use(0);z.use(1)
            out.use()
            send(develop,dict(**cam,clock=t))
            quad.render(vertices=3)
            frame=np.frombuffer(out.read(components=3,alignment=1),np.uint8).reshape((h,w,3))[::-1].copy()
            encode(path/f'{t:.3f}.jpg',frame)
if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser()
    p.add_argument('-w',type=int,default=640)
    p.add_argument('-q',type=int,default=0)
    p.add_argument('-t',nargs='+',type=float,required=True)
    p.add_argument('-o',default='ink-a')
    a=p.parse_args()
    ctx=gl.create_standalone_context(require=430)
    bed=Typebed(ctx,a.q)
    folder=S/a.o;folder.mkdir(exist_ok=True)
    bed.test(a.w,a.t,folder)
