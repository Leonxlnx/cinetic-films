"""One luminous word and its two readings. The seven runs stay continuous."""
from light import *
import drops
from scipy.interpolate import PchipInterpolator

def route(*segments):
    p=a(segments[0]);points=[p]
    for seg in segments[1:]:
        q=a(seg)
        if len(seg)==2:points.append(q);p=q
        elif len(seg)==4:
            b,c=q[:2],q[2:]
            t=np.linspace(0,1,16,dtype='f4')[:,None][1:]
            r=1.-t
            points.extend(r*r*p+2.*r*t*b+t*t*c);p=c
        else:
            b,c,d=q[:2],q[2:4],q[4:]
            t=np.linspace(0,1,26,dtype='f4')[:,None][1:]
            r=1.-t
            points.extend(r**3*p+3.*r*r*t*b+3.*r*t*t*c+t**3*d);p=d
    return a(points)
def uniform(path,n=120):
    u=np.linspace(0.,1.,n,dtype='f4')
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=-1))]
    return np.stack([np.interp(u,arc/arc[-1],q) for q in path.T],-1).astype('f4')

@cache
def lettering(n,draw='normal'):
    A=[
        # ラ
        route((19,98),(254,98),(274,98,271,118),(255,202,165,259,71,275)),
        route((58,19),(233,19)),
        # ー
        route((359,141),(612,141)),
        # メ
        route((902,12),(860,133,772,221,682,274)),
        route((701,66),(760,92,854,157,919,222)),
        # ン
        route((1019,39),(1091,84)),
        route((1017,263),(1133,247,1222,172,1244,44))
    ]
    B=[
        # R, a single ribbon through stem, bowl and leg
        route((19,271),(19,34),(19,13,39,13),(117,13),
              (215,13,216,146,118,146),(63,146),(53,146,66,156),(189,271)),
        # A
        route((326,183),(438,183)),
        route((285,271),(368,26),(382,-6,396,26),(480,271)),
        # M
        route((571,271),(571,24),(571,0,583,22),(666,174),(675,191,684,174),
              (768,22),(780,0,780,24),(780,271)),
        # E
        route((1032,13),(897,13),(872,13,872,38),(872,247),
              (872,271,897,271),(1039,271)),
        route((916,141),(1014,141)),
        # N
        route((1121,271),(1121,26),(1121,1,1134,24),(1288,260),
              (1300,281,1300,258),(1300,13))
    ]
    C=[]
    for src,dst in zip(A,B):
        x=uniform(src,n)-v(632,143)
        y=uniform(dst,n)-v(659,143)
        C.append(np.stack((x,y)))
    return a(C)

@cache
def pattern(n):
    wire=lettering(n)
    u=np.linspace(0.,1.,n,dtype='f4')[None,:]
    return wire[:,0],wire[:,1],u,np.mean(wire[:,0],axis=1),np.mean(wire[:,1],axis=1)

def spring(t):
    x=np.maximum(t,0)
    return 1.-np.exp(-7.*x)*(np.cos(8.*x)+.875*np.sin(8.*x))

def flow(t,n=135,variation=0,limit=True):
    a0,b0,u,l,r=pattern(n)
    j=np.arange(7,dtype='f4')[:,None]
    local=(t-1.42-.101*j)/1.53
    segment=local+.152*np.cos(PI*u)
    w=sm5(np.clip(segment,0.,1.))
    hump=np.maximum(0.,np.sin(np.clip(segment,0.,1.)*PI))**1.62
    # A staggered throw from the sign, out through the rain and back.
    zone=(j-3.)/3.
    d=np.sin(4.5*j+1.6)
    helix=TAU*(u*.81+segment*.56+j*.14)
    base=a0+(b0-a0)*w[...,None]
    x,y=base[...,0],base[...,1]
    thickness=1.
    z0=np.array([19.,20.,18.,52.,14.,21.,20.],dtype='f4')[:,None]
    z1=np.array([26.,18.,22.,24.,16.,17.,20.],dtype='f4')[:,None]
    z=mix(z0,z1,w)+28.
    if variation==0:
        x=x+hump*(-175.*zone+181.*np.cos(helix)+55.*d)
        y=y+hump*(204.*np.sin(helix)+126.*d)
        z=z+hump*(469.+213.*np.cos(helix)+115.*np.sin(u*PI)-85.*zone)
    else:
        phase=u*8.01+.87*j+.71*segment
        x=x+hump*(-.72*x+330.*np.sin(phase*.47)-68.)
        y=y+hump*(225.*np.sin(phase)-.66*y)
        z=z+hump*(558.+194.*np.cos(phase)-76.*zone)
    settling=np.maximum(0.,local-.93)
    z=z-15.*np.sin(settling*21.)*np.exp(-settling*7.5)
    y=y-5.*np.sin(settling*24.)*np.exp(-settling*7.)
    if limit:
        # A soft stop below the electrode. The tip skims the rainwater.
        y=349.-6.*np.logaddexp(0.,(349.-y)/6.)
    return np.stack((x,y,z),axis=-1),hump,w

RIM=(.082,.125,.147)
DARK=(.024,.029,.038)
COPPER=(.51,.224,.065)
RUBBER=(.015,.018,.021)
BRASS=(.25,.148,.061)
WHITE=(1.,.945,.84)
def box(s,c,size,col=RIM,gloss=.66):
    s.cuboid(c,size,col,(1.,gloss,0.))
def rod(s,p,q,r,col=RIM,metal=.6,sides=12):
    s.tube(a([p,q]),r,col,(1.,metal,0.),sides)
def cable(s,p,q,slack=120,r=4,color=RUBBER):
    t=np.linspace(0,1,35,dtype='f4')[:,None]
    path=a(p)*(1.-t)+a(q)*t
    path[:,1]+=slack*4.*t[:,0]*(1.-t[:,0])
    s.tube(path,r,color,(2.,0,0),8)
def around(s,p,q,radius=17):
    # A porcelain nipple at the tip of a glass run.
    along=unit(q-p)
    for start,end,r,col in ((-10.,1.,radius+1.48,DARK),(-2.,2.,radius+1.9,BRASS)):
        rod(s,p+along*start,p+along*end,r,col,.82)
    size=radius*.64
    rod(s,p-along*9.,p-along*9.-v(0,0,7.),size,DARK)
def mount(s,t):
    # Side struts connect to a real bracket. The face is 1.52 m wide.
    # The upper fascia and an upright service column tie the light to the shop.
    for sign in (-1,1):
        y=sign*155.
        box(s,(919,y,-69),(490,43,59),RIM)
        box(s,(904,y-13,-51),(460,4,36),COPPER)
        box(s,(1047,y,-67),(19,105,141),RIM)
        for h in (-29,29):
            rod(s,(1039,y+h,-19),(1027,y+h,-19),9,COPPER,1.,7)
    for x in (-517,515):
        box(s,(x,-415.,-38.),(31,332,24))
        box(s,(x,-255.,-30),(61,75,47),RIM)
        box(s,(x,-282.,-1.),(60,4,16),COPPER)
        for y in (-274.,-330.,-410.):
            box(s,(x,y,-35.),(47,12,39),DARK)
            rod(s,(x,y,-16.),(x,y,-11.),5,COPPER,.9,6)
    box(s,(1082,-1269.,-66),(62,3270,240),DARK)
    for i in range(-16,4):
        box(s,(1179,-53+i*119,-56),(132,117,131),RIM)
    for i,x in enumerate((1067,1101,1140)):
        rod(s,(x,-3410.,94),(x,361.,94),11+3*i,DARK)
        for y in (-332,-116,105,264):
            rod(s,(x,y-9,94),(x,y+9,94),16+3*i,RIM,.56)
    box(s,(0.,-531.,-122),(11980,64,253),DARK)
    box(s,(0.,-570.,-120),(11980,48,339),RIM)
    rod(s,(-6500,-505.,-38.),(6500,-505.,-38.),12.,RIM)
    rod(s,(-6500,-538.,26.),(6500,-538.,26.),6.,COPPER)
    for x in range(-10,11):
        rod(s,(x*216.,-505.,-34.),(x*216.,-505.,41.),5.,BRASS,.74,6)
        box(s,(x*216.,-526.,9.),(12.,64.,25.),RIM)
    for j in range(5):
        cable(s,(-4550,-1620-22*j,-450+40*j),(1067,-308-j*22,-123-32*j),407-j*8,4+j*.21)
    for j in range(4):
        cable(s,(720.,26+j*16,-93-j*8),(1072,87+j*9,-59),189-31*j,5.2-.55*j)
    for i in (-1,1):
        cable(s,(508*i,-226.,-92.),(562*i,-534.,-12.),-132.,4.)
    # Rolled metal perimeter and thin inside bevel.
    box(s,(0,0,-59.),(1550,501,103),DARK)
    for k in (-1,1):
        for w,h,z,y,patina in [(1568,17,-39,254,RIM),(1560,9,1,244,COPPER),(1520,6,8,231,DARK)]:
            box(s,(0,k*y,z),(w,h,76 if z<0 else 16),patina)
        for w,h,z,x,patina in [(17,503,-39,780,RIM),(8,489,1.,768,COPPER),(5,471,8,757,DARK)]:
            box(s,(k*x,0,z),(w,h,76 if z<0 else 16),patina)
    s.panel(0,0,0,1540,489,(.049,.126,.154),(0.,.61,0.))
    # Small electrical conduit, hangers, bolts.
    for k in (-1,1):
        for x in np.linspace(-724,724,11):
            x=float(x);y=k*213
            rod(s,(x,y,1.),(x,y,8.),4.6,RIM,.7,7)
            box(s,(x,y,8.3),(8.,2.,2.),COPPER)
        rod(s,(-717,k*195,11),(717,k*195,11),3.2,COPPER)
        for i in range(-4,5):
            box(s,(i*170,k*195,11),(7,13,17),DARK)
        box(s,(k*690,0,6.),(7.,346,16.),RIM)
        for j in range(-2,3):
            y=69*j
            with s.group(trs(k*723,y,5,rz=-17*k)):
                box(s,(0,0,0),(26.,6.,11.),DARK)
    for j in range(-4,5):
        x=j*149
        rod(s,(x,-174,4),(x,174,4),2,RUBBER)
    # Feed terminals and small brass conduits behind each line.
    for k,path in enumerate(lettering(105)):
        for at in (0,1):
            for end in (0,-1):
                x,y=path[at,end]
                rod(s,(x,y,0),(x,y,12),6.8,RIM)
                y1=-184. if y<0 else 184.
                cable(s,(x,y,10),(x+18,y1,6),-6+3*k,2.,DARK)

def sign(s,t,variation=0):
    if not hasattr(s,'fixture'):
        mount(s,0.)
        s.fixture=np.concatenate(s.vertices),np.concatenate(s.indices)
    else:
        p,index=s.fixture
        s.vertices.append(p);s.indices.append(index)
        s.n=len(p);s.m=len(index)
    paths,hump,w=flow(t,131 if s.fine else 92,variation)
    for j,path in enumerate(paths):
        for idx,d in ((0,1),(-1,-1)):
            around(s,path[idx],path[idx+d],14.45)
    start=s.m
    sides=18 if s.fine else 12
    u=np.linspace(0.,1.,paths.shape[1],dtype='f4')
    for j,path in enumerate(paths):
        change=float(w[j].mean())
        # Voltage collapses behind the leading foot and returns through
        # the opposite electrode. Each tube has one unbroken stroke index.
        local=t-j*.101
        drop=local-1.238-u*.29
        catch=local-2.64-(1.-u)*.36
        ds=sm(np.clip(drop/.076,0.,1.))
        cs=sm(np.clip(catch/.11,0.,1.))
        spark=np.exp(-((drop+.025)/.056)**2)*.61+np.exp(-((catch-.082)/.062)**2)
        drift=(local-1.31)/1.28
        spark+=.53*np.exp(-((u-drift)/.094)**2)
        if j==0 and variation==0:
            spark+=np.exp(-((t-2.39)/.092)**2)*np.exp(-((u-.994)/.086)**2)
        current=.94-.715*ds+.63*cs
        current+=.24*np.exp(-((drop-.28)/.17)**2)
        current+=.16*np.exp(-((catch-.14)/.23)**2)
        hot=mix(v(1.,.044,.011),v(1.,.108,.014),change)
        p=np.stack((np.full_like(u,3.),current,spark),axis=-1)
        style=np.broadcast_to(p[:,None],(len(u),sides+1,3))
        s.tube(path,14.4,hot,style,sides)
    return [(start,s.m-start)]

@cache
def orbit():
    poses=a([
        # time    x    y    z     distance   focal   rx    ry   rz stop
        [0.,   -253.,20.,17., 465.,1210.,  7.,-51.,-13., 27.],
        [.75,  -127.,-22.,23.,1437.,1220.,  6.,-25.,-7., 12.],
        [1.32,  -61.,-4.,19.,1450.,1275.,  9.,-13.,-4., 12.],
        [1.73,  -45.,0.,28.,1415.,1200., 12.,-8.,-2., 14.],
        [2.4,    46.,0.,391.,1310.,1004., 11.,10.,4., 11.],
        [2.95,   29.,-6.,178.,1352.,1051.,  1.,25.,8., 14.],
        [3.51,   15.,-4.,25.,1260.,1190., -7.,21.,5., 14.],
        [3.98,    5.,1.,22.,1411.,1422., -9.,14.,1., 13.],
        [4.67,    0.,6.,22.,1451.,1491., -5.,7.,-3., 13.],
        [5.47,  118.,-39.,24.,1312.,1441., -3.,-4.,-5., 18.],
        [6.,    428.,0.,36.,432.,1330., -1.,-37.,-5., 21.]
    ])
    return PchipInterpolator(poses[:,0],poses[:,1:],axis=0)
@cache
def splash_cam():
    p=a([
        [2.216,-193.,226.,723.,641.,946., -11.,-12., 3., 37.],
        [2.332,-146.,275.,777.,343.,1051.,-8., -3., 1., 29.],
        [2.453,-140.,306.,764.,332.,1116.,-5., 8., -4., 23.],
        [2.60,-180.,306.,673.,348.,1110.,-3.,29.,-6., 21.],
        [2.732,-223.,291.,561.,394.,1127.,-4.,41.,-4., 28.],
        [2.904,-291.,241.,438.,614.,1116.,-8.,57.,2., 31.],
    ])
    return PchipInterpolator(p[:,0],p[:,1:],axis=0)
@cache
def dive():
    p=a([
        [2.775,48.,-9.,168.,1069.,915.,4.,39.,9.,23.],
        [3.092,29.,-21.,81.,1254.,1048.,-2.,28.,5.,13.],
        [3.51,15.,-4.,25.,1260.,1190.,-7.,21.,5.,14.],
        [3.98,5.,1.,22.,1411.,1422.,-9.,14.,1.,13.],
        [4.57,0.,6.,22.,1448.,1494.,-5.,7.,-3.,13.],
        [4.92,36.,12.,31.,1231.,1371.,-3.,4.,-5.,15.],
        [5.14,327.,4.,40.,664.,1140.,-1.,-16.,-8.,16.],
        [5.32,457.,1.,48.,291.,1202.,0.,-25.,-9.,10.],
        [5.48,462.,1.,48.,144.,1260.,0.,-18.,-7.,6.],
        [5.62,462.,0.,48.,83.,1320.,-1.,-15.,-5.,3.]
    ])
    return PchipInterpolator(p[:,0],p[:,1:],axis=0)
def pose(t,variation=0):
    p=orbit()(np.clip(t,0.,6.)).tolist()
    if variation>=2:
        if t>=2.825:p=dive()(min(t,5.62)).tolist()
        elif t>=2.242:p=splash_cam()(t).tolist()
    return Eye(tuple(p[:3]),p[3],p[4],tuple(p[5:8]),p[8])
def expose(s,t,variation=0,jitter=(0.,0.)):
    if variation>=2:
        t=max(t,0.)
    cam=pose(t,variation)
    variation=1 if variation==1 else 0
    s.start(cam,Shot(t+20.,exposure=.95,glare=1.,rain=.94),jitter)
    bg=s.photo('city','city2.jpg',2200)
    def ground():
        s.screen(s.hdr,'street.glsl',dict(plate=bg,flux=s.flux.color_attachments[0],silver=s.mirror.color_attachments[0]),street=(.993,.0,.003,7.85),wave=drops.wake(t,variation))
    live=sign(s,t,variation)
    s.draw(textures=dict(art=bg),emission=live,background=ground,event=(1.,0.,0.,0.))
    if 2.339<t<3.12 and variation==0:
        s.ctx.copy_framebuffer(s.bloom,s.hdr)
        drops.skim(s,t)
        drops.arc(s,t)
        s.draw(textures=dict(art=s.bloom.color_attachments[0]))

if __name__=='__main__':
    import argparse,time
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=880)
    p.add_argument('--fine',action='store_true')
    p.add_argument('--variant',type=int,default=0)
    p.add_argument('--name',default='tubes')
    p.add_argument('times',nargs='*',type=float)
    args=p.parse_args()
    t0=time.monotonic()
    stage=Stage(args.width,args.fine)
    for t in (args.times or [1.3,1.8,2.51,3.21,4.2]):
        guard.budget(D)
        stage.frame()
        expose(stage,t,args.variant)
        stage.resolve(1.)
        im=stage.read()
        print(t,round(time.monotonic()-t0,2),flush=True)
        Image.fromarray(im).save(D/'prev'/f'{args.name}-{t:g}.png')

