"""A printing table with one cut and two turns. Nothing stretches."""
from ledger import *
from rig import *
from squares import PITCH_U
import order
MINT=13.68
FORM=(13.739,14.321)
SPIN_A=(15.089,16.)
SPIN_B=(16.064,17.2)
STOP=17.411
POSES=layout()
def angle(t,design=0):
    x,y,u,rx,ry,rz=hermite(t,[
        (MINT,3.5,3.5,118.,0.,0.,0.),
        (13.811,3.402,3.744,123.,-3.,3.,-1.),
        (14.038,2.684,4.711,151.,-8.,6.,-3.),
        (14.432,1.744,5.373,193.,-1.,1.,-.6),
        (14.699,1.683,5.38,195.,0.,0.,0.),
        (14.951,1.669,5.374,196.,0.,0.,0.),
        (15.198,1.746,5.326,192.,4.7,-3.3,1.8),
        (15.468,2.284,5.014,186.,18.,-12.,7.),
        (15.727,2.543,4.646,162.,15.,-10.,5.8),
        (16.031,2.902,4.14,146.,6.,-6.,3.),
        (16.231,3.119,3.87,138.,-.6,1.,.0),
        (16.554,3.381,3.442,121.,-12.,8.,-5.8),
        (16.893,3.621,3.292,124.,-9.,7.,-3.8),
        (17.252,3.504,3.481,130.,-.4,.27,-.28),
        (STOP,3.5,3.5,130.,0.,0.,0.)])
    if design==1:rx=ry=rz=0.
    return Camera(x,y,u,rx,ry,rz)
def advance(t):
    return ease(t,*SPIN_A,1.64),ease(t,*SPIN_B,1.61)
def rotate(a,spin=0,design=0):
    # The first turn gives the other half of the 3 by 4 rectangle.
    # A second quarter-turn, now about (5,5), prints an adjacent 4 by 3.
    a=clip(a)
    center=(1.5,5.)
    z=sin(pi*a) if design!=1 and a<1. else 0.
    if spin:
        theta=90.*a
        tx=radians(theta)
        destination=(5.-3.5*cos(tx),5.-3.5*sin(tx))
        return pose(-21.*z,9.*z,theta,center,destination,1.49*z)
    return pose(14.*z,16.*z,-180.*a,center,None,1.32*z)
def fabric(c,t,cam):
    # Share the outgoing grid at precisely the same pitch.
    unit=118.
    cam.enter(c,pitch=unit)
    xf(c,3.5*unit,3.5*unit)
    square(c,-3.5*unit,-3.5*unit,7.*unit,tint(PAPER,WHITE,ramp(t,MINT,14.105)))
    order.ruler(c,t,unit,1.-.7*ramp(t,14.01,14.438)*(1.-ramp(t,15.084,15.618)))
    if t<14.084:
        for i,(dx,dy) in enumerate([(-4.079,0.),(0.,-4.079)]):
            dx-=4.098*ease(t,MINT,14.03,1.871) if not i else 0.
            dy-=1.392*ease(t,MINT,13.878,1.609) if i else 0.
            text(c,'7',dx*unit,dy*unit,.704*unit,BLACK,'Text',order.KERN,.5,.5)
    c.restore()
    c.restore()
def prism(c,camera,top,lift):
    bottom=np.array(top,copy=True)
    bottom[:,2]-=min(.113,max(.0,top[:,2].min())*.96)
    if lift<=.00001:return
    for i,base in enumerate((0x38383A,0x151517,0x606064)):
        j=(i+1)%3
        front=np.array([top[i],top[j],bottom[j],bottom[i]])
        camera.fill(c,front,base)
        camera.boundary(c,front,0x111113,.76,.9)
        for k in (.22,.61,.8):
            line0(c,*camera.corners(front[:2]*(1.-k)+front[3:1:-1]*k),.73,WHITE,.146)
def moving_shadow(c,cam,roof,p,amount):
    # The unlifted source already has a contact shadow. Let the moving
    # copy cast only as it clears the stack. On landing match the offset
    # and diffusion of a stationary face, including the final contact.
    contact=1.-ramp(amount,.0,.192) if p>.5 else 0.
    pressure=ramp(amount,.0,.147) if p<.5 else 1.
    dark=shadow(roof)
    dark[:,0]-=.048*contact
    dark[:,1]+=.07*contact
    w=mix(13.+amount*18.,.068*cam.scale,contact)
    cam.fill(c,dark,tint(PITCH,0x030304,contact),pressure*mix(.254,.28,contact),w)
    cam.fill(c,dark,PITCH,pressure*.133*(1.-contact),5.+amount*7.7)
    edge=ramp(amount,0.,.071)
    if edge<1.:layer(c,edge)
    prism(c,cam,roof,amount)
    if edge<1.:c.restore()
def opening(c,t):
    # Twenty-four parallels have different opening times but one angle.
    # The outside shape is exact from the first exposed strip.
    if t>=FORM[1]:return
    cover=sk.Path()
    for j in range(24):
        d=(23-j)*.0091
        a=ease(t,FORM[0]+d,FORM[1]-.21+d,1.67)
        if a<=0.:continue
        f=float(j)+.5
        r=(f-.499*a)/24.
        s=(f+.499*a)/24.
        if a>.975:
            r-=.00047
            s+=.00047
            # Do not clip the outer edge a second time once the strip
            # has reached its full length.
            if j==0:r-=.014*ramp(a,.975,1.)
            if j==23:s+=.014*ramp(a,.975,1.)
        # Extend along the cut. Only the ends of the slat, never the
        # shutter, define the final edge of the triangle.
        extension=.046
        def left(k):return (3.-3.*k-.6*extension)*U,(7.+.8*extension)*U
        def right(k):return (3.+.6*extension)*U,(7.-4.*k-.8*extension)*U
        polygon([left(r),left(s),right(s),right(r)],cover)
    c.clipPath(cover,doAntiAlias=True)
def lay(c,t,camera,active,which=-1,p=1.,design=0):
    # Each tuple is a source plate, then its destination identity.
    place=PLACE if which<0 else rotate(p,which,design)
    moving=which>=0 and 0.<p<1.
    amount=sin(pi*p) if moving else .0
    stacks=[world(place,vertices(POSES[i])) for i,j in active]
    shade=ramp(t,13.917,14.329)
    for roof in stacks:
        if moving and design==0:
            moving_shadow(c,camera,roof,p,amount)
        else:
            edge=roof+np.array([-.048,.07,.0])
            camera.fill(c,edge,0x030304,.28*shade,.068*camera.scale)
    # Avoid doubling the antialiasing of the stationary source while
    # the duplicate is still within its first pixel of travel.
    release=ramp(p,.0,.00115)
    if release<1.:layer(c,release)
    camera.enter(c,place)
    opening(c,t)
    for i,j in active:
        phase=1.263*(t-24.)
        slat(c,POSES[i],U,j,phase,max(amount,pulse(t,14.016,.226)),0,i,p)
    c.restore()
    if release<1.:c.restore()
def numbers(c,t,camera):
    if t>=15.412:return
    camera.enter(c)
    for j,(s,x,y,theta) in enumerate([('3',1.5,7.504,0.),('4',3.551,5.,.0)]):
        a,b,d=((13.929,14.352,.611),(14.042,14.502,.641))[j]
        alpha=arrival(t,a,b,3.239)*(1.-ease(t,14.965+j*.03,15.296+j*.05,1.83))
        if alpha<=.001:continue
        xf(c,x*U,y*U,1.,theta)
        if j==1:
            line0(c,(-.533*U,0.),(.446*U,0.),U*.029,WHITE,alpha)
        if j==0:rectclip(c,-.451*U,-.501*U,.902*U,.998*U)
        else:rectclip(c,-.548*U,-.441*U,.988*U,.882*U)
        drift=.914*U*(1.-alpha)
        text(c,s,-drift if j==1 else 0.,-drift if j==0 else 0.,d*U,BLACK,'Semibold',-.015,.5,.5)
        c.restore();c.restore()
    c.restore()
def question(c,t,camera,a,design=0):
    # The still question belongs to the top copy. Ride the moving face
    # and leave normal to its hypotenuse just as it clears the base.
    if t<14.198 or t>=15.485:return
    enter=arrival(t,14.198,14.658,3.239)
    leave=ease(t,15.058,15.485,1.745)
    camera.enter(c,rotate(a,0,design))
    setclip(c,polygon(vertices(POSES[2],U)))
    xf(c,1.868*U,5.276*U,1.,-degrees(atan2(4.,3.)))
    rectclip(c,-.451*U,-.442*U,.902*U,.864*U)
    text(c,'?',0.,.914*U*(1.-enter-leave),.702*U,WHITE,'Semibold',-.015,.5,.5)
    c.restore();c.restore();c.restore();c.restore()
def pull(c,t,design=0):
    c.clear(color(PAPER))
    camera=angle(t,design)
    a,b=advance(t)
    fabric(c,t,camera)
    if t<FORM[0]:return
    numbers(c,t,camera)
    lay(c,t,camera,[(2,2)])
    if a>0.:lay(c,t,camera,[(2,0)],0,a,design)
    question(c,t,camera,a,design)
    if b>0.:lay(c,t,camera,[(0,1),(2,3)],1,b,design)
    if t>17.211:
        # Relight the seam as the planes settle on the ledger.
        layer(c,ramp(t,17.211,STOP))
        c.drawRect(rect(0.,0.,1920.,1080.),paint(PAPER))
        camera.enter(c,pitch=PITCH_U)
        register(c,PITCH_U,0.,0.,0.,(t-24.)*1.263,0.,0,0.,0.,1.)
        c.restore();c.restore()
