"""Water kicked up by the lowest contact. Coordinates are in millimetres."""
from light import *
@cache
def sphere(nx,ny):
    tc=uv(nx,ny)
    u=tc[...,0]*TAU
    v=tc[...,1]*PI
    p=np.stack((np.sin(v)*np.cos(u),np.cos(v),np.sin(v)*np.sin(u)),axis=-1)
    return p.reshape(-1,3),tc.reshape(-1,2),ix(nx,ny)
def spray(s,p,vel,radius,tint,hot=1.):
    if not len(p):return
    nx,ny=(7,5) if s.fine else (5,4)
    mold,tc,idx=sphere(nx,ny)
    n=len(p);m=len(mold)
    direction=unit(vel)
    stretch=1.+np.minimum(np.linalg.norm(vel,axis=1)*.00073,2.)
    span=np.sum(mold[None]*direction[:,None,:],axis=2,keepdims=True)
    along=span*direction[:,None,:]
    ideal=mold[None,:]+along*(stretch[:,None,None]-1.)
    normal=mold[None,:]+along*(1./stretch[:,None,None]-1.)
    xyz=p[:,None,:]+ideal*radius[:,None,None]
    index=(idx[None,:]+np.arange(n,dtype='i4')[:,None]*m).ravel()
    s.add(xyz,normal,np.tile(tc,(n,1)),tint,(7.,hot,0.),index)
@cache
def waterprofile(count=390):
    from neon import flow
    g=np.random.default_rng(16)
    u=g.uniform(0.,1.,count).astype('f4')
    # A pulse up at first contact, then a smaller moving wake.
    born=2.353+u**2*.372
    q=np.linspace(2.35,2.75,41)
    anchors=np.stack([flow(t,45,0)[0][0,-1] for t in q])
    p=np.stack([np.interp(born,q,channel) for channel in anchors.T],-1).astype('f4')
    p[:,1]=363.
    theta=g.uniform(-PI,PI,count)
    r=g.uniform(-21.,21.,count)
    p[:,0]+=r*np.cos(theta)
    p[:,2]+=r*np.sin(theta)-5.
    speed=(.38+g.power(1.51,count))*g.uniform(186.,684.,count)
    amount=(1.-u*.54)
    radius=g.uniform(1.,4.7,count)**.91
    k=g.random(count)
    radius[k<.13]*=1.92
    radius[k>.55]*=.55
    speed=amount*speed
    vy=-(.55+g.power(1.56,count))*(546.+np.cos(theta)*247.)*amount
    v0=np.stack((np.cos(theta)*speed-u*373.,vy,np.sin(theta)*speed-u*713.),axis=-1)
    return born,p,a(v0),a(radius)
def skim(s,t):
    if t<2.35 or t>3.1:return
    born,p,vel,r=waterprofile()
    u=t-born
    acc=v(0.,5890.,0.)
    xyz=p+u[:,None]*vel+.5*u[:,None]**2*acc
    good=(u>0)&(xyz[:,1]<365.)&(xyz[:,1]>115.)
    tangent=vel+acc*u[:,None]
    spray(s,xyz[good],tangent[good],r[good],(.96,.54,.39),.72)
def arc(s,t):
    if not 2.339<t<2.61:return
    f=sat((t-2.339)/.271)
    smooth=step(0.,.26,f)*(1.-step(.32,1.,f))
    tc=uv(188,12)
    theta=TAU*tc[...,0];level=tc[...,1]
    slope=np.sin(theta*23.+1.)+np.sin(theta*12.+.8)+np.cos(theta*31.)
    loud=.68+.12*slope+.26*np.sin(theta*4.-3.)**2
    lift=level*smooth*loud
    r=11.+184.*f+lift**1.7*(26.+slope*5.)
    x=-135.+r*np.cos(theta)
    z=781.+r*np.sin(theta)
    y=366.-lift*(40.*smooth+12.)-level**4*np.sin(theta*9.+f*6.)*smooth*9.
    xyz=np.stack((x,y,z),axis=-1)
    dx=np.gradient(xyz,axis=0);dy=np.gradient(xyz,axis=1)
    norm=unit(np.cross(dx,dy))
    s.add(xyz,norm,tc,(1.,.32,.08),(7.,.98,1.))
def wake(t,variant):
    size=0. if variant else step(2.334,2.398,t)*(1.-step(2.71,2.91,t))
    if size<.001:return (0.,0.,0.,0.)
    from neon import flow
    x,y,z=flow(t,45)[0][0,-1]
    return (float(x),float(z),size,t-2.34)

