"""Lift one curl out of the bowl and let it write the last thought."""
from light import *
import pen,swirl
from neon import uniform

def guide(t,track):
    # The guide floats with the lens until the line drops its period.
    return track(min(36.179,t))

PUPIL=v(277.48727,248.25603,171.2102)
DROP_START=38.112
def leave(t):
    fall=max(.0,t-DROP_START)
    return PUPIL+v(17.67*fall,9.5*fall,-13.*fall-358.*fall**2)
def follow(base,t):
    # Track the period as a physical object. It falls freely past the
    # table. Its place at the tail of the e is the first point on this arc.
    h=step(37.835,38.858,t)
    g=step(37.936,38.758,t)
    length=base.distance*(1.-h*.861)
    focal=mix(base.lens,2935.,g)
    angles=(54.+.6*g,.7+7.61*h,.3-8.6*g)
    turn=matrix(*angles)
    start=(PUPIL-a(base.center))@base.rotation.T
    screen=base.project(PUPIL)
    x=(screen[0]-960.)*(1.-g)-47.*math.sin(g*PI)
    y=(screen[1]-540.)*(1.-g)+79.*math.sin(g*PI)
    depth=mix(float(start[2]),.115*base.distance,g)*length/base.distance
    delta=v(x*(length-depth)/focal,y*(length-depth)/focal,depth)
    center=leave(t)-delta@turn
    return Eye(tuple(map(float,center)),length,focal,angles,base.stop,-depth)
def frame(pts,t):
    # First hold the lifted O in the middle of the shot, then leave room
    # for the line to continue. Give the lower row its own small impulse.
    pull=step(33.713,35.265,t)
    room=step(34.575,35.671,t)
    z=1.+.48*(1.-pull)+.065*(1.-room)
    origin=v(283.,311.)
    shoulder=v(953.-684.*pull,491.-165.*pull-34.*room)
    twist=math.radians(-18.*(1.-pull)+2.71*math.sin(3.28*t)*(1.-room)-3.66)
    c=math.cos(twist);s=math.sin(twist)
    transform=v((c,s),(-s,c))
    out=(pts-origin)@transform*z+shoulder
    return out,z

def project(guide,screen,depth):
    gap=(guide.distance-depth)/guide.lens
    pts=np.column_stack(((screen-v(960.,540.))*gap[:,None],depth))
    return a(pts@guide.rotation+np.asarray(guide.center,dtype='f4')),gap

def cable(s,line,width,age,energy,temper,phase,index,turns=True):
    # A flattened, round-edged elastic line. The hand-written variation
    # in thickness survives the turn, and the two ends are capped.
    n=len(line)
    if n<3:return
    if turns:
        tangent=unit(np.diff(line,axis=0))
        split=1+np.flatnonzero(np.sum(tangent[:-1]*tangent[1:],axis=-1)<.27)
        if len(split):
            for first,last in zip([0,*split],[*split,n-1]):
                seg=slice(first,last+1)
                cable(s,line[seg],width[seg],age,energy[seg],temper[seg],phase[seg],index,False)
            return
    steps=20 if s.fine else 14
    u0=unit(np.gradient(line,axis=0))
    left=np.cross(u0,s.cam.rotation[2])
    left=unit(left)
    front=unit(np.cross(left,u0))
    axis=.18*np.sin(age*3.4+phase*TAU*(2.+.1*index)+index*4.4)
    axis+=np.sin(2.51*age+phase*6.)*.37*(1.-temper)
    lat=left*np.cos(axis[:,None])+front*np.sin(axis[:,None])
    deep=front*np.cos(axis[:,None])-left*np.sin(axis[:,None])
    k=v(-.999,-.88,-.55,.0)
    head=np.r_[[0]*3,np.arange(n),[n-1]*3]
    bridge=np.r_[k[:-1],np.zeros(n,dtype='f4'),-k[2::-1]]
    width=np.maximum(.013,width[head])
    centers=line[head]+u0[head]*width[:,None]*bridge[:,None]
    radius=width*np.sqrt(np.maximum(.001,1.-bridge**2))
    texture=uv(steps,len(radius)-1)
    theta=TAU*texture[0,:,0]
    cosine=np.cos(theta)[None,:,None];sine=np.sin(theta)[None,:,None]
    length=cosine*lat[head,None]
    cross=sine*deep[head,None]
    position=centers[:,None]+(length+.722*cross)*radius[:,None,None]
    dome=(length+cross/.722)*np.sqrt(np.maximum(.0,1.-bridge**2))[:,None,None]
    normals=unit(dome+u0[head,None]*bridge[:,None,None])
    live=np.stack((np.full(n,15.,dtype='f4'),energy,temper),axis=-1)
    params=np.broadcast_to(live[head,None,:],position.shape)
    tex=texture.copy()
    tex[...,1]=phase[head,None]
    s.add(position,normals,tex,(1.,.23,.091),params)

def steady(pts,w,u,t,ref,index):
    name,on,off,_,_=pen.WRITING[index]
    xy,z=frame(pts,t)
    age=t-mix(on,off,u)
    free=1.-step(36.875,37.433,t)
    # A small travelling recoil links the live tip to the resting curve.
    recoil=np.exp(-np.maximum(age,.0)*6.67)
    xy[:,0]+=np.sin(u*TAU-4.1*t)*recoil*9.34*free
    xy[:,1]+=np.cos(u*TAU+2.33*t)*recoil*6.96*free
    xy[:,1]+=math.sin(1.34*t+index*.412)*2.1+np.sin(pts[:,0]*.004-.433*t)*4.39
    relief=ref.distance*.147+8.8*np.sin(4.09*u+index*1.494-.77*t)
    relief+=6.*np.cos(u*11.93+.53*index+1.6*t)
    relief+=19.1*recoil
    relief+=6.17*np.sin(pts[:,1]*.03+index)*free
    line,width=project(ref,xy,relief)
    width*=.5*z*w
    return line,width

def active_segment(t,index,fine):
    pts,w,u,total=pen.path(index,'fine' if fine else 'normal')
    name,begin,end,_,_=pen.WRITING[index]
    age=t-begin
    if not index:
        release=swirl.released(t)
        k0=max(0.,1.-release)
        return pts,w,u,float(release)
    if t>=end:return pts,w,u,1.
    k=sat(age/(end-begin))
    gain=.68*k+.32*sm(k)
    j=max(1,int((len(u)-1)*gain))
    partial=u[j]
    return pts[:j+1],w[:j+1],u[:j+1],gain

def compose(s,t,track):
    if t<32.779:return None
    ref=guide(t,track)
    for index,(name,on,off,_,_) in enumerate(pen.WRITING):
        if t<on:continue
        p,w,u,gain=active_segment(t,index,s.fine)
        if len(p)<3:continue
        target,radius=steady(p,w,u,t,ref,index)
        if index==0:
            # Traverse the real curl backwards. The outer loose end is
            # first to join the O. The original slice's ink vanishes at
            # the moving contact and never reappears underneath the line.
            f=u
            j=swirl.released(t)-f
            if j[0]<0.:continue
            k=min(len(p),int(np.sum(j>=.0))+1)
            u=u[:k]
            j=j[:k]
            origin=swirl.locate(t,1.-u)
            amount=sm5(np.clip(j/.494,.0,1.))
            high=np.sin(PI*amount)
            line=origin+(target[:k]-origin)*amount[:,None]
            line[:,0]+=high*12.*np.cos(8.13*u+2.1*t)
            line[:,1]-=high*(6.+10.3*np.sin(u*TAU+2.38*t))
            line[:,2]+=high*(28.+8.41*np.sin(8.761*u-5.*t))
            startR=.71+3.99*sm(np.minimum(1.,u*2.7))
            radius=mix(startR,radius[:k],amount)
            radius*=np.clip(j*27.+.23,.091,1.)
            colour=sm(np.clip((j-.135)/.568,.0,1.))*step(33.634,34.129,t)
            live=np.exp(-np.square((j-.11)*12.41))*.17+.049*high
        else:
            line=target
            age=t-mix(on,off,u)
            colour=sm(np.clip((age+.119)/.222,.0,1.))
            live=np.exp(-np.square((age-.018)*18.7))
            radius*=.23+.77*sm(np.clip((age+.007)/.027,.0,1.))
        cable(s,line,radius,t,live,colour,u,index)
    return s.cast()
def period(s,t,track):
    # A suspended bead briefly replaces the period. Its release into the
    # last shot is driven by the same gravitational roll as the first drop.
    cam=guide(t,track)
    progress=step(36.597,36.932,t)
    xy,_=frame(a([pen.DOT]),t)
    a0=1.-progress
    xy[0,0]+=96.*a0
    xy[0,1]-=156.*a0+43.*math.sin(progress*PI)
    r=31.64*step(36.613,36.774,t)
    landing=max(.0,t-36.932)
    xy[0,1]-=27.*math.sin(19.*landing)*math.exp(-8.1*landing)
    world,sizes=project(cam,xy,a([.147*cam.distance]))
    x,y=s.cam.project(world[0])
    if t>37.835:
        pos=leave(t)
        x,y=s.cam.project(pos)
        edge=pos+s.cam.rotation[0]*11.421
        r=float(s.cam.project(edge)[0]-x)
    under=s.bloom.color_attachments[0]
    s.ctx.copy_framebuffer(s.bloom,s.hdr)
    s.mipmap(under)
    street=s.photo('nakamise','city0.jpg',3800 if s.fine else 2240)
    s.screen(s.hdr,'brothdrop.glsl',dict(inside=under,memories=street),closing=step(38.102,38.789,t),landing=.0,
             drop=(float(x),float(y),max(1.,r),.611+landing),
             anchor=(float(x),float(y-6.*r),.0,.0))

