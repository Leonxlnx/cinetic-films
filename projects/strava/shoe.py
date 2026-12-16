"""Road cleat, pedal body, restrained race upper and sock-covered lower leg.
Millimetres in the bicycle rig. Origin at the spindle axis.
"""
from mechanics import *
from scipy.interpolate import PchipInterpolator
LEATHER=21
HEEL=22
SOCK=23
TRIM=24
VAMP=25
GRIP=26
BOOT=4
TIBIA=5
CENTRE_Z=138.
ANCHOR=np.array([-119.,92.])
def rider(angle):
    """The foot follows the axle. A two-link knee solves toward the saddle."""
    def rot(a):
        u,v=cos(a),sin(a)
        return np.array([[u,-v],[v,u]])
    start=front[:2]+rot(-angle*tau)@[-6.,171.]
    pitch=radians(-12.+7.*sin(angle*tau-.34))
    foot=rot(pitch)
    ankle=start+foot@ANCHOR
    target=front[:2]+[-180.,666.]-ankle
    d=np.linalg.norm(target)
    v=target/d
    x=np.array([v[1],-v[0]])
    cos_t=(d*d+417.**2-445.**2)/(2.*d*417.)
    if cos_t>1.:raise ValueError(('Overextended',angle,d))
    Y=v*cos_t+x*sqrt(max(0.,1.-cos_t*cos_t))
    X=np.array([Y[1],-Y[0]])
    return (start,foot),(ankle,np.column_stack([X,Y]))
def spindle(g):
    g.group=2
    end=front+[-6.,171.,0.]
    g.lathe([(0.,68.,CARBON),(13.,68.,CARBON),(13.8,70.,CARBON),(13.8,82.,GRAPHITE),
        (13.,83.,CARBON),(9.1,83.,BLACK),(8.,83.75,STEEL),(7.7,85.,STEEL),
        (7.2,88.,BLACK),(6.1,91.,STEEL),(5.,100.,GRAPHITE),(4.9,134.,STEEL),(0.,134.,0)],48,end)
    g.lathe([(5.,88.,CHROME),(8.2,88.,STEEL),(8.2,94.,CHROME),(7.7,94.3,GRAPHITE),(5.,94.3,0)],6,end)
    g.group=BOOT
    g.lathe([(0.,97.,STEEL),(7.1,97.,STEEL),(7.8,99.,GRAPHITE),(8.1,104.,BLACK),
             (8.5,124.,GRAPHITE),(8.8,147.,BLACK),(8.1,165.,GRAPHITE),(7.7,168.,STEEL),
             (6.2,168.3,BLACK),(4.2,168.3,STEEL),(0.,168.35,0)],32)
    g.bolt((.0,.0,168.36),1.2)
    for z in [111.,166.]:
        g.stamp([(-37.,1.),(-29.,-6.),(-11.,-8.),(17.,-6.),(37.,5.),(36.,9.),(-35.,9.)],z,5.,CARBON)
        g.beam((-35.,7.,z),(28.,7.,z),2.65,3.,GRAPHITE,n=8)
        g.bolt((-30.,2.,z+2.55),.86)
    for x0,x1,y in [(-38.,-23.,6.),(20.,36.,7.)]:
        g.stamp([(x0,y-3.),(x1,y-5.),(x1+2.,y+4.),(x0,y+3.)],138.,51.,CARBON)
        g.beam((x0,y,113.),(x0,y,163.),3.,3.,STEEL,n=12)
    g.stamp([(-38.,10.),(-30.,7.),(27.,7.),(32.,10.),(25.,17.),(-26.,17.)],139.,48.,GRIP)
    g.stamp([(-21.,10.),(26.,10.),(23.,17.),(-25.,17.)],138.,44.,BLACK)
    g.beam((-33.,7.,113.),(-33.,7.,163.),3.,2.7,ORANGE,n=10)
SIZES=np.array([
    [-181.,1.,45.,67.,-1.],
    [-178.,13.,39.,88.,-1.4],
    [-169.,24.,34.,103.,-2.],
    [-149.,32.,28.,108.,-1.],
    [-125.,33.8,26.,93.,0.],
    [-96.,32.4,29.,104.,1.3],
    [-71.,35.,32.,118.,2.2],
    [-53.,37.,26.,97.,3.],
    [-34.,41.,20.,81.,4.],
    [-8.,46.,16.,70.,4.2],
    [13.,48.,16.,66.,3.4],
    [42.,45.,20.,61.,1.8],
    [64.,37.,27.,57.,-3.5],
    [81.,25.,32.,52.,-7.4],
    [93.,9.,39.,48.,-9.],
    [95.,1.,42.,44.,-10.]
])
SHAPE=PchipInterpolator(SIZES[:,0],SIZES[:,1:])
def add_smooth(g,points,material):
    norm=normalize(np.cross(np.gradient(points,axis=1),np.gradient(points,axis=0)))
    g.add(points,norm,grid(*points.shape[:2]),material)
def upper_points(xs,angles,scale=1.):
    w,y,top,d=SHAPE(np.asarray(xs)).T
    foot=np.linspace(0.,1.,len(angles))
    z=np.cos(angles)
    h=np.sin(angles)**.78
    P=np.empty((len(xs),len(angles),3))
    P[:,:,0]=np.asarray(xs)[:,None]
    P[:,:,1]=y[:,None]+8.+np.maximum(1.,top-y-8.)[:,None]*h[None,:]*scale
    P[:,:,2]=CENTRE_Z+d[:,None]+w[:,None]*z[None,:]*scale
    return P
def upper(g):
    g.group=BOOT
    xs=np.unique(np.r_[np.linspace(-181.,95.,69),SIZES[:,0]])
    w,y,top,d=SHAPE(xs).T
    # Carbon outsole and sandwiched foam board. Profile narrows underneath.
    for sign in (-1.,1.):
        profile=[(.0,.0,CARBON),(.62,.0,CARBON),(.82,1.,GRAPHITE),(.955,2.4,CARBON),
                 (1.01,4.4,BLACK),(1.01,6.6,TRIM),(1.,7.4,BLACK),(1.,8.15,0)]
        p=[]
        for scale,h,_ in profile:
            p.append(np.column_stack([xs,y+h,CENTRE_Z+d+sign*w*scale]))
        p=np.stack(p)
        for k,r in enumerate(profile[:-1]):add_smooth(g,p[k:k+2],r[2])
    add_smooth(g,upper_points(xs,np.linspace(.0,pi,39)),LEATHER)
    # A heat-bonded heel cup, toe cap and arched instep panel.
    for start,end,theta,material in [(-181.,-133.,.883,HEEL),(56.,95.,.48,HEEL),(-98.,-7.,1.08,VAMP)]:
        x=np.linspace(start,end,24)
        for sign in (0,1):
            t=np.linspace(.0,theta,16)
            add_smooth(g,upper_points(x,pi-t if sign else t,1.012),material)
    for z in (118.,158.):
        g.beam((-155.,29.,z),(-132.,26.,z),3.,5.,GRIP,n=8)
    # Recessed cable closure and two dials. No logos.
    for x in (-65.,-23.):
        P=upper_points([x],[.38],1.008)[0,0]
        g.lathe([(0.,-5.,HEEL),(11.,-4.,HEEL),(11.5,.4,GRAPHITE),(10.,1.7,GRAPHITE),
            (10.,5.3,TRIM),(9.5,6.1,BLACK),(8.7,6.6,HEEL),(0.,6.6,0)],32,P)
        g.lathe([(2.7,6.6,GRAPHITE),(3.3,6.6,0)],24,P)
        for i in range(12):
            q=P+polar(9.8,tau*i/12.,1.7)
            g.beam(q,q+[.0,.0,3.8],.53,.61,BLACK,n=5)
        for side in (-1.,1.):
            a=np.linspace(.35,2.1,15)
            st=np.linspace(x,x+side*23.,15)
            wire=np.array([upper_points([u],[t],1.035)[0,0] for u,t in zip(st,a)])
            for q,v in zip(wire[:-1],wire[1:]):g.beam(q,v,.58,.58,TRIM,n=5)
def shin(g):
    g.group=TIBIA
    size=np.array([
        [-37.,29.,26.,1.],[-21.,37.,32.,.0],[.0,41.,31.,.0],[32.,37.,30.,-1.],
        [57.,36.,30.,-3.],[98.,39.,32.,-4.],[141.,42.,37.,-5.],[175.,48.,40.,-8.],
        [203.,53.,43.,-9.],[247.,58.,49.,-11.],[317.,58.,49.,-6.],[401.,53.,44.,.0]])
    interp=PchipInterpolator(size[:,0],size[:,1:])
    for lo,hi,scale,mat in [(-37.,169.,1.,SOCK),(169.,171.,1.011,TRIM),(171.,183.,1.012,SOCK),(183.,401.,1.,VAMP)]:
        y=np.linspace(lo,hi,max(2,round((hi-lo)/10+1)))
        x,z,d=interp(y).T
        a=np.linspace(0,tau,28)
        P=np.empty((len(y),len(a),3))
        P[:,:,0]=d[:,None]+x[:,None]*scale*np.cos(a)[None,:]
        P[:,:,1]=y[:,None]
        P[:,:,2]=CENTRE_Z+z[:,None]*scale*np.sin(a)[None,:]
        add_smooth(g,P,mat)
def equipment(full=True):
    g=Geometry()
    spindle(g)
    if full:
        upper(g)
        shin(g)
    return g.mesh()
if __name__=='__main__':
    budget(ROOT)
    v,f=equipment()
    print(v.shape,f.shape)
    for a in np.linspace(0.,1.,37):
        R=rider(a)

