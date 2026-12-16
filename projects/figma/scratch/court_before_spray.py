"""Tennis optics, contact dynamics and chalk thrown from a service line."""
from common import *
from poster import *
from controls import Cam,cursor,select

def camera(az,el,roll):
    # center is world xyz in ball radii. Build the camera backwards from its
    # desired framing. The ball remains at the requested print registration.
    a,e,q=map(radians,(az,el,roll))
    toward=np.array((sin(a)*cos(e),sin(e),cos(a)*cos(e)))
    ux=np.array((cos(a),0.,-sin(a)))
    uy=np.cross(toward,ux)
    xx=ux*cos(q)+uy*sin(q)
    yy=uy*cos(q)-ux*sin(q)
    basis=np.column_stack([xx,yy,-toward])
    sun=np.array((-.56,.78,.34));sun/=np.linalg.norm(sun)
    return basis,toward,sun

def view(g,center,az,el,r,point=(960.,540.),lens=1790.,squeeze=1.,net=0.,blue=1.,roll=0.):
    basis,toward,sun=camera(az,el,roll)
    d=sqrt(1+(lens/r)**2)
    eye=np.array(center)+toward*d
    pigment=np.array((.059,.234,.817))*blue+np.array((.942,.302,.13))*(1.-blue)
    g.ground=dict(eye=tuple(eye),basis=tuple(basis.T.ravel()),center=center,
                  squish=(1/sqrt(squeeze),squeeze),sun=tuple(sun),pigment=tuple(pigment),
                  edge=(.08,.459,.63),optic=tuple(point),lens=lens,net=net)
    return d

@lru_cache(1)
def motes():
    rng=np.random.default_rng(540)
    n=214
    return rng.random((10,n))

def chalk(g,b,x,z,power=1.,seed=0.):
    """Project the ballistic flecks through the same tracking shot as the court."""
    if b<0. or b>.76:return
    rise,sweep,offset,scale,tintKey,lag,bright,radial,turn,whirl=motes()
    phi=offset*2.*pi+seed
    dt=np.maximum(0.,b-lag*.046)
    height=(1.45+5.88*rise**1.61)*dt*power-7.9*dt*dt
    drag=(1.-np.exp(-3.44*dt))/3.44
    radius=.37+.29*radial+(1.30+8.91*sweep**1.16)*drag*power
    p=np.column_stack((x+radius*np.cos(phi)+drag*.29,height,z+radius*np.sin(phi)))
    shot=g.ground
    camera=np.asarray(shot['basis']).reshape((3,3))
    eye=np.asarray(shot['eye'])
    screen=(p-eye)@camera.T
    ux,uy=shot['optic']
    depth=screen[:,2]
    ball_depth=(np.asarray(shot['center'])-eye)@camera[2]
    mag=shot['lens']/np.maximum(.5,depth)
    X,Y=ux+mag*screen[:,0],uy-mag*screen[:,1]
    sz=mag*(.00161+.0119*scale**2.79)
    visible=(height>.0)&(depth>.5)&(X>-32.)&(X<1952.)&(Y>-32.)&(Y<1112.)
    for j in np.nonzero(visible)[0]:
        near=depth[j]<ball_depth-.37
        alpha=power*(.35+.53*bright[j])*ramp(height[j],.0,.068)*(1.-ramp(dt[j],.26,.68))
        if alpha<.012:continue
        if not near:g.chalk=True
        c=g.fg if near else g.c
        color1=CHALK if tintKey[j]>.12 else 0x7394E8
        u,v,r=float(X[j]),float(Y[j]),float(sz[j])
        blur=min(1.7,.45*abs(depth[j]-ball_depth))
        if r>2.65 and blur<1.38:
            angle=turn[j]*2.*pi+(whirl[j]-.5)*35.*dt[j]
            dx,dy=cos(angle)*r*.77,sin(angle)*r*.77
            line(c,u-dx,v-dy,u+dx,v+dy,r*.83,color1,alpha*.90)
        else:disk(c,u,v,r,color1,alpha,blur=blur)

def opening(g,b):
    # A spinning macro descends to contact on a painted baseline.
    c=g.c
    fall=min(b,2.)
    expanding=step(b,2.,4.)
    v=step(b,.0,2.)
    p=out(b,.0,1.98)
    m=ramp(b,1.27,2.)
    crush=pulse(b,2.07,.116)
    stretch=pulse(b,2.30,.16)*.06
    squeeze=1.-.235*crush+stretch
    r=zoom(866.,337.,p)
    r=mix(r,352*1.207,ramp(b,2.,3.91))
    x=673+267*p+139*sin(pi*v)+20*ramp(b,2.,3.76)
    # The tracked shutter racks up the ball's path then holds on its apex.
    y=423.-91*sin(pi*v)+v**4*188.
    y+=r*(1-squeeze)
    if b>2:y+=(-71.)*(1.-(1.-expanding)**3)
    lift=(1.-v*v)*3.3+1.16*(1.-(1.-step(b,2.155,4.))**2)
    height=squeeze+lift
    yaw=mix(-34.,-16.,ramp(b,0,2.))
    roll=mix(-17.,-3.,ramp(b,.1,2.))
    center=(mix(-2.2,0.,v)+1.4*expanding,height,-191.+(b-2)*.74)
    d=view(g,center,yaw,35.-9*m-4.1*pulse(b,2.1,.48),r,(x,y),1970,squeeze,roll=roll)
    chalk(g,b-2.,0.,-191.,.82,.38)
    ax=18+63*(1-ramp(b,-.9,3.8))
    ay=39-123*(1-ramp(b,-1.1,3.81))
    az=-9-256*(1-ramp(b,-.77,3.85))
    g.ball(x,y,r,r,ax,ay,az,lift=lift,lens=mix(d,6.,ramp(b,2.74,4.)),studio=ramp(b,3.21,4.))
    if b>2.66:
        x,y=curve_pos(b)
        cursor(g.fg,x,y,1.425,b,[4.])

def curve_pos(b):
    k=ramp(b,2.71,3.85)
    return mix(2125,1046.9,k),mix(876,573.8,k)-103*sin(pi*k)

def launch(g,b):
    g.c.clear(color(CLAY))
    u=step(b,45.,48.)
    # The camera breaks free of the prototype only after its result has held.
    z=1.+.51*u**2
    cam=Cam(960,540,1).mix(Cam(720.,DROP[1],z),ramp(b,45.21,47.51))
    x,y=cam.at(0.,0.)
    x=min(0.,x)
    y=max(1080*(1.-cam.z),min(0.,y))
    mag=1.-.051*pulse(b,45.94,.37)+3.59*step(b,45.94,47.87)**2.87
    tx,ty,r=DROP
    ty+=32*pulse(b,45.94,.33)
    poster(g,1.,x,y,cam.z,body=False,shadow=1.-ramp(b,46.,47.35))
    px,py=cam.at(tx,ty)
    # Cross the physical court gate while completely occluded by the ball.
    # Match the pinhole, key and derivative of the opening flight pose.
    k=ramp(b,46.94,48.)
    s=(b-48.)/4.55
    px=mix(px,944.+192.*sin(pi*1.5*s),k)
    py=mix(py,494.-135.*sin(pi*s)+319.*s**3,k)
    r=mix(r*cam.z*mag,1520.*exp(-5.4*s)+154.,ramp(b,47.67,48.))
    d=mix(6.,sqrt(1.+(1640./r)**2),k)
    basis,_,sun=camera(-22.+43*s,28.+9.*sin(pi*s),18.-21.*s)
    orig=np.array((-.535,-.73,.426))
    target=(basis.T@sun)*np.array((1.,-1.,-1.))*.61+orig*.39
    key=mix(orig,target/np.linalg.norm(target),k)
    # Aim the curved groove at the lens. Its natural white edge carries
    # the cut, instead of holding a featureless yellow screen.
    def arrive(first,last,tangent):
        return mix(first,last,u*u*(3.-2.*u))+tangent*3./4.55*u*u*(u-1.)
    g.ball(px,py,r,ax=arrive(18.,92.,144.),ay=arrive(39.,46.,-264.),
           az=arrive(121.,298.,270.),blue=k,lens=d,key=tuple(key))

def flight(g,b):
    # Frame 1350 straddles the cut. Extrapolate the incoming pose through
    # the first half of its shutter, keeping the groove in continuous motion.
    u=(b-48.)/4.55
    track=b-.28*(b-50.1)*pulse(b,50.1,.36)
    netz=6.8*(50.7-track)+10.8*(50.7-track)**3
    height=31.4-(b-50.7)*3.2-.81*(b-50.7)**2
    center=(-31.+(b-50.7)*7.,height,netz)
    r=1520.*exp(-5.4*u)+154.
    dive=step(u,.728,1.)
    x=944+192*sin(pi*1.5*u)-130.*ramp(dive,0.,1.)+299.*dive*dive*(dive-1.)
    y=494-135*sin(pi*u)+319*u**3+335.*dive**1.66
    # Follow the dive. Keep even the highest corner of the off-axis lens
    # below the horizon so the service lines always have a finite projection.
    d=view(g,center,-22+43*u,28+9*sin(pi*u)+18.5*dive*dive,r,(x,y),1640,net=1.,roll=18-21*u)
    m=1.-ramp(u,0.,.49)
    g.ball(x,y,r,ax=92+144*u,ay=92-264*u-46.*m,az=285+270*u+13.*m,lens=d)
def smash(g,b):
    dt=b-54.
    # An insert at 1/10 speed around the line call.
    k=step(b,52.55,56.)
    f=1.-.26*pulse(b,54.077,.129)+.049*pulse(b,54.36,.157)
    h=max(.0,-dt*2.95)+max(.0,dt-.142)*1.78
    x=976+dt*242.-25.*ramp(dt,1.,2.)
    r=322+39*k-61.*ramp(dt,.52,2.)
    y=662-(max(0.,-dt)*640)-1.4*(dt>0)*dt*195+321*(1-f)
    y-=61.*pulse(b,54.1,.582)
    y+=17*pulse(b,54.12,.062)-12*pulse(b,54.20,.061)
    y+=(-47.+123.*(dt-2.))*ramp(dt,1.3,2.)
    center=(55.-dt*1.39,h+f,-191.-dt*1.58)
    d=view(g,center,-47+18*k,19+7*k-1.6*pulse(b,54.08,.51),r,(x,y),1970,f,roll=-3+7*k)
    chalk(g,dt,55.,-191.,1.,2.15)
    match=ramp(dt,.61,2.)
    g.ball(x,y,r,r,ax=mix(88+58*dt,170.-29.*(dt-2.),match),
           ay=mix(135-62*dt,69.+44.*(dt-2.),match),az=mix(54+113*dt,205.+87.*(dt-2.),match),
           lift=h,lens=mix(d,6.,match),studio=ramp(dt,1.56,2.))
def court(g,b):
    if g.center<4.:opening(g,b)
    elif g.center<48.:launch(g,b)
    elif g.center<52.55:flight(g,b)
    else:smash(g,b)
