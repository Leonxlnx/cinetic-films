"""Paper, interlaced pigment and a moving cylindrical refractor."""
from tabletop import *
from dataclasses import dataclass

RIB=.29
# A crest at x0 is half a pitch beyond the middle of a cylinder. The same
# physical position is lit on the card in the following shot.
ORIGIN=np.array((8.265,6.56,CT*.5-RIB*1.557))

def imprint_matrix(t):
    """Inverse pinhole. Screen coordinates map to flat pigment at z = .016."""
    p=press_motion(t)
    m=p.mat().T
    rays=m@np.diag([1.,1.,-p.focal])
    camera=np.asarray(p.a)+m[:,2]*p.focal/p.s
    hom=np.outer(camera,rays[2])+(.016-camera[2])*rays
    hom[2]=rays[2]
    return hom/hom[2,2]

def optical_plate():
    # Coordinates are in units of 0.29 mm. Each rib is an asphere focused on
    # the pigment plane. The optical path n*sqrt(u*u+h*h)-h is constant.
    g=Mesh()
    n=1.618
    f=1.557
    # Fine longitudinal sampling inside the travelling nip, longer quads in
    # the outer area which is revealed only after the nip has passed.
    stations=np.r_[[-58.,-50.,-42.,-36.],np.linspace(-31.,31.,87),[36.,42.,50.,58.]]
    u,v=np.meshgrid(np.linspace(-.5,.5,20),stations,indexing='ij')
    a=(n-1.)*f
    d=np.sqrt(a*a-(n*n-1.)*(u*u))
    h=(a+n*d)/(n*n-1.)
    a0=h.max()-h.min()
    slope=-n*u/d
    normal=normalize(vec(-slope,.0,1.))
    for k in range(-66,67):
        vtx=vec(u+k,v,h)
        g.grid(vtx,vec(u,v,k),1,0.,n=normal)
    return g.assemble()

class Binding:
    def __init__(self,c,target,flat,r,b,archive):
        self.c=c;self.src=target;self.flat=flat;self.r=r;self.b=b;self.archive=archive
        kwargs=dict(size=PRINT_SIZE,k=3,weight=PRINT_WEIGHT,space=PRINT_KERN)
        self.printWord=line_map(c,'Print',width=272,height=126,**kwargs)
        self.one=line_map(c,'One print.',width=500,height=146,**kwargs)
        self.paper=Pass(c,(D/'paper.frag').read_text(encoding='ascii'))
        self.press=program(c,'plate')
        self.obj=Batch(c,optical_plate(),self.press)
        self.alt=False
        self.polish=True
    def release(self):
        for x in [self.paper,self.printWord,self.one,self.press,self.obj]:x.release()
    def sample(self,t):
        if t<1095.:
            self.flat.use()
            self.printWord.use(0);self.one.use(1)
            self.paper.draw(pressWord=0,phrase=1,pressCenter=ALIGN,gap=GAP,frame=t,alternate=float(self.alt),polish=float(self.polish),
                            printMap=imprint_matrix(t),shutterPart=float(STRATUM[0]))
            return self.flat.resolve()
        if t<1350.:
            self.src.use((.021,.096,.441,1.))
            self.c.enable(gl.DEPTH_TEST)
            pose=press_motion(t)
            pose.write(self.press)
            self.archive.bind(self.press,0)
            setval(self.press,frame=t,ribMm=RIB,datum=ORIGIN,polish=float(self.polish))
            self.obj.render()
            return self.src.resolve()
        pose,act=reading(t)
        self.r.draw(self.src,pose,act,machine=False,stock=True)
        return self.src.resolve()

def press_motion(t):
    if t<1182.:
        u=power(1085.,1196.,t,1.83)
        return Pose(a=(.34+2.15*u,-1.84*u,.34),s=113.+26.*u,
                    yaw=-.6-24.*u,pitch=2.3+24.*u,roll=-21.8-7.*u,
                    focal=7424.,lamp=-.38+.96*u)
    if t<1265.:
        u=soft(1170.,1287.,t)
        return Pose(a=(1.87-3.1*u,2.4-5.46*u,.73),s=184.46-17.*u,
                    yaw=-13.6+21.*u,pitch=49.3+13.*u,roll=-17.33+8.9*u,
                    focal=5514.,lamp=.59-1.17*u)
    u=soft(1252.,1355.,t)
    close=Pose(a=(.46+1.01*u,.9-1.21*u,1.41),s=99.45-21.*u,
               yaw=7.1-20.7*u,pitch=31.37-18.2*u,roll=-8.2-7.64*u,
               focal=8208.,lamp=.27+.18*u)
    paper,_=reading(t)
    aligned=replace(paper,a=tuple((np.asarray(paper.a)-ORIGIN)/RIB),s=paper.s*RIB)
    slip=soft(1281.,1350.,t)
    pose=pose_mix(close,aligned,slip)
    pose.s=float(np.exp(mix(np.log(close.s),np.log(aligned.s),slip)))
    return pose

def reading(t):
    # The leading edge is still off screen. At an oblique angle the same
    # physical print reveals a different part of a single wing stroke.
    if t<1427.:
        u=soft(1343.,1438.,t)
        pose=Pose(a=(8.25+1.84*u,6.56+2.1*u,.22),xy=(985.,567.),
                  s=76.85-4.01*u,yaw=-14.53-5.34*u,pitch=17.2-5.01*u,
                  roll=-15.82+13.8*u,focal=9307.,lamp=.13+.33*u)
        return pose,Active(bg=2.,cardOffset=(0.,0.,0.))
    u=soft(1415.,1518.,t)
    pose=Pose(a=(8.75,19.86+3.99*u,0.),s=41.37+3.42*u,
              yaw=-19.5+6.46*u,pitch=25.7+24.47*u,roll=-4.15+11.55*u,
              focal=5563.,lamp=.56-.46*u)
    return pose,Active(bg=2.,cardOffset=(0.,0.,0.))
