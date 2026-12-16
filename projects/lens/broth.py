"""Second plate from the same sitting. The lens catches a surface wave."""
from light import *
from scipy.interpolate import PchipInterpolator
import capillary as fluid
import drops,vapour,swirl,thread

@cache
def orbit():
    p=a([
        # time   world center xyz  radius lens  heading pitch roll aperture
        [30.391,-40.86,-42.7,105.,145.,1520.,48.,-4.,-1.,16.],
        [30.437,-40.61,-41.7,88.9,141.,1541.,48.,-3.,-1.,17.],
        [30.537,-39.01,-40.86,49.34,151.,1440.,49.,-1.,.62,18.],
        [30.64,-38.,-39.27,8.52,156.,1428.,53.,2.,2.,16.],
        [30.78,-37.,-38.54,10.3,143.,1510.,57.,7.,3.84,16.],
        [30.921,-36.,-36.5,15.3,156.,1512.,59.,8.,4.7,19.],
        [31.128,-33.,-33.41,8.04,173.,1410.,53.,5.,4.8,17.],
        [31.369,-27.,-18.,2.85,212.,1234.,47.,2.,3.,15.],
        [31.624,-18.,16.,3.14,238.,1214.,39.,-3.,-2.,15.],
        [31.96,-3.,72.,3.62,258.,1473.,27.,-4.,-7.,14.],
        [32.328,7.,103.,2.1,229.,1548.,17.,-3.,-6.,15.],
        [32.815,10.,114.,2.42,202.,1627.,11.,-2.,-3.,19.],
        [33.183,9.,112.,5.42,198.,1639.,8.,.0,1.56,20.],
        [33.58,7.,107.,9.85,219.,1618.,7.,1.,4.9,18.],
        [34.1,-2.,72.,22.,436.,1413.,21.,4.,3.6,19.],
        [34.662,32.,61.,46.,836.,2290.,37.,1.,-.7,29.],
        [35.084,59.,43.,73.,1120.,2867.,47.,1.,-1.,37.],
        [35.641,77.,46.,85.,1289.,3168.,51.,1.,-.36,61.],
        [36.36,83.,51.,93.,1394.,3380.,53.,1.,-.1,71.],
        [37.6,86.,46.,100.,1461.,3482.,54.,.7,.3,73.],
    ])
    return PchipInterpolator(p[:,0],p[:,1:],axis=0)
def pose(t):
    x=orbit()(float(np.clip(t,30.391,37.6))).tolist()
    eye=Eye(tuple(x[:3]),x[3],x[4],tuple(x[5:8]),x[8],-.147*x[3]*step(32.982,34.472,t))
    return thread.follow(eye,t) if t>37.835 else eye
def moving_blobs(s,centers,velocity,radii,weight):
    n=len(centers)
    if n==0:return
    nx,ny=(13,9) if s.fine else (9,7)
    if n==1:nx,ny=(32,23)
    mold,tc,idx=drops.sphere(nx,ny)
    m=len(mold)
    direction=unit(velocity)
    stretch=1.+np.minimum(np.linalg.norm(velocity,axis=1)*.00114,1.23)
    span=np.sum(mold[None]*direction[:,None,:],axis=2,keepdims=True)
    along=span*direction[:,None,:]
    ideal=mold[None,:]+along*(stretch[:,None,None]-1.)
    normal=mold[None,:]+along*(1./stretch[:,None,None]-1.)
    xyz=centers[:,None,:]+ideal*radii[:,None,None]
    index=(idx[None,:]+np.arange(n,dtype='i4')[:,None]*m).ravel()
    s.add(xyz,normal,np.tile(tc,(n,1)),(.93,.51,.21),(13.,weight,1.),index)
def crown(s,t):
    # A thin film lifts. Its rim gathers into an undulating thicker cord.
    age=t-fluid.IMPACT
    if age<0. or age>.308:return
    f=age/.308
    lift=step(0.,.241,f)*(1.-step(.323,.984,f))
    mesh=uv(263,28 if s.fine else 18)
    theta=TAU*mesh[...,0];h=mesh[...,1]
    lobes=.92*np.sin(theta*11.+.71)+.58*np.cos(theta*7.+.26)+.32*np.cos(theta*17.)
    tips=np.sin(theta*4.+1.467)**2
    radial=6.01+age*(139.-58.*f)
    eta=lift*(.62+.141*lobes+.428*tips)
    radius=radial+eta*(2.84*h+7.61*h**3.36+1.79*lobes*h**3.21)
    radius+=h*lift*np.sin(theta*4.-3.55)
    z=-.93+h*eta*(19.5+3.89*lobes)
    z+=h**4*lift*np.sin(theta*17.+f*2.)*2.7
    xyz=np.stack((radius*np.cos(theta),radius*np.sin(theta),z),axis=-1)+fluid.CENTER
    along=np.gradient(xyz,axis=1);up=np.gradient(xyz,axis=0)
    normals=unit(np.cross(along,up))
    s.add(xyz,normals,mesh,(.893,.38,.064),(13.,lift,0.))
    if lift>.075:
        rad=(.81+.47*tips[-1]+.23*lobes[-1])*min(1.,lift*2.1)
        s.tube(xyz[-1],rad,(.812,.34,.06),(13.,.84,1.),sides=18)
@cache
def spatter():
    g=np.random.default_rng(42)
    n=123
    u=g.uniform(0.,1.,n)
    arm=np.round(u*23.)
    theta=(arm+g.normal(0.,.222,n))*TAU/23.
    lobes=.92*np.sin(theta*11.+.71)+.58*np.cos(theta*7.+.26)+.32*np.cos(theta*17.)
    tips=np.sin(theta*4.+1.467)**2
    birth=g.uniform(.038,.106,n)
    f=birth/.308
    lift=sm(np.clip(f/.241,.0,1.))
    eta=lift*(.62+.141*lobes+.428*tips)
    rr=6.01+birth*(139.-58.*f)+eta*(10.45+1.79*lobes)
    z=eta*(19.5+3.89*lobes)
    xyz=np.stack((rr*np.cos(theta),rr*np.sin(theta),z),axis=-1)+fluid.CENTER
    radial=g.uniform(31.,167.,n)
    vz=eta*(76.+132.*g.power(1.11,n))
    velocity=np.stack((np.cos(theta)*radial,np.sin(theta)*radial,vz),axis=-1)
    radius=g.uniform(.196,1.216,n)
    radius[g.random(n)<.121]*=1.417
    return a(birth),a(xyz),a(velocity),a(radius)
def splash(s,t):
    age=t-fluid.IMPACT
    if age<.034 or age>.766:return
    birth,xyz,velocity,radius=spatter()
    age=age-birth
    g=v(.0,.0,-1467.)
    pos=xyz+velocity*age[:,None]+.5*g*age[:,None]**2
    vel=velocity+age[:,None]*g
    keep=(age>.0)&(pos[:,2]>.039)
    radii=radius*sm(np.clip(age/.009,.0,1.))*sm(np.clip(pos[:,2]/1.58,.0,1.))
    moving_blobs(s,pos[keep],vel[keep],radii[keep],.81)
def jet(s,t):
    # The cavity collapses towards the axis, ejecting a thin jet. Its top
    # pinches off as a separate airborne bead with the tip's upward velocity.
    age=t-fluid.IMPACT
    if age<.113 or age>.569:return
    born=.229
    spring=step(.113,born+.036,age)
    fade=1.-step(.26,.401,age)
    z=25.3*spring*fade
    if z>.05:
        local=uv(81,50)
        v0=local[...,1];u=local[...,0]*TAU
        neck=1.-.831*step(.179,.247,age)*np.exp(-((v0-.942)/.175)**2)
        r=(2.84+9.94*(1.-v0)**3)*neck
        r*=1.+.128*np.sin(u*5.+v0*2.5)+.043*np.cos(u*11.)
        h=v0*z-1.6
        xx=r*np.cos(u)-v0*1.41*spring
        yy=r*np.sin(u)+v0*2.16*spring
        points=np.stack((xx,yy,h),-1)+fluid.CENTER
        normals=unit(np.cross(np.gradient(points,axis=1),np.gradient(points,axis=0)))
        s.add(points,normals,local,(.79,.31,.05),(13.,.871,1.))
    if age>.154:
        w=age-born
        if age<born:
            xyz=v(-1.41*spring,2.16*spring,z-.44)
            vel=v(.0,.0,99.)
        else:
            xyz=v(-1.32-7.3*w,2.03+18.4*w,20.891+131.*w-912.*w*w)
            vel=v(-7.3,18.4,131.-1824.*w)
        r=3.82*step(.154,.226,age)*(1.-step(.418,.471,age))
        if xyz[2]>-r:moving_blobs(s,(fluid.CENTER+xyz)[None,:],vel[None,:],a([r]),1.)
def expose(s,t,jitter=(0.,0.)):
    cam=pose(t);shot=Shot(t,exposure=.881,glare=.602,rain=0.,grain=.84)
    s.start(cam,shot,jitter)
    writing=thread.compose(s,t,pose)
    if writing is None:s.mipmap(s.flux.color_attachments[0])
    photo=s.photo('broth','noodles8.jpg',4104 if s.fine else 3312)
    s.screen(s.hdr,'table.glsl',dict(plate=photo,plume=vapour.texture(s),wave=fluid.texture(s),impression=s.flux.color_attachments[0]),
           actor=swirl.motion(t),
           pulse=(float(fluid.CENTER[0]),float(fluid.CENTER[1]),fluid.IMPACT,t-fluid.IMPACT))
    if t<fluid.IMPACT+.034:
        s.ctx.copy_framebuffer(s.bloom,s.hdr)
        wet=s.bloom.color_attachments[0]
        s.mipmap(wet)
        pos=fluid.path(t)
        x,y=cam.project(pos)
        r=float(np.linalg.norm(cam.project(pos+v(7.37,.0,.0))-v(x,y)))
        s.screen(s.hdr,'brothdrop.glsl',dict(inside=wet),closing=.0,landing=.0,
            drop=(float(x),float(y),r,t-29.953),
            anchor=(float(x),float(y-5.*r),0.,step(fluid.IMPACT,fluid.IMPACT+.031,t)))
    if fluid.IMPACT<=t<fluid.IMPACT+.774:
        s.ctx.copy_framebuffer(s.bloom,s.hdr)
        wet=s.bloom.color_attachments[0]
        s.mipmap(wet)
        crown(s,t);splash(s,t);jet(s,t)
        s.draw(textures=dict(art=wet),event=(.0,.0,.0,.0))
    if t>=30.98:swirl.draw(s,t)
    if writing is not None:
        s.background_focus()
        s.replay(writing)
    if t>=36.593:thread.period(s,t,pose)
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='consomme')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [30.45,30.5,30.629,30.7,30.833,31.,31.32,31.76,32.36,33.]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

