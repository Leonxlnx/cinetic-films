"""Compare ways to carry ? out of the half-turn without cutting it at lift."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mint
from mint import *
def contact(c,camera,points,p,amt):
    # The source already has a contact shadow. A departing copy casts
    # only as much as has emerged from the stack. Let it meet the paper
    # in the last few frames, at the same offset as a still plate.
    if p<=0. or p>=1.:
        camera.fill(c,points+np.array([-.048,.07,.0]),0x030304,.28,.068*camera.scale)
        return
    contact=1.-ramp(amt,.0,.192) if p>.5 else 0.
    pressure=ramp(amt,.0,.147) if p<.5 else 1.
    dark=shadow(points)
    dark[:,0]-=.048*contact;dark[:,1]+=.07*contact
    w=mix(13.+amt*18.,.068*camera.scale,contact)
    camera.fill(c,dark,PITCH,pressure*mix(.254,.28,contact),w)
    camera.fill(c,dark,PITCH,pressure*.133*(1.-contact),5.+amt*7.7)
    if amt>.0:
        q=ramp(amt,.0,.071)
        if q<1.:layer(c,q)
        prism(c,camera,points,amt)
        if q<1.:c.restore()
def face(c,t,camera,active,which=-1,p=1.):
    place=PLACE if which<0 else rotate(p,which,0)
    moving=which>=0 and 0.<p<1.
    amount=sin(pi*p) if moving else .0
    stacks=[world(place,vertices(POSES[i])) for i,j in active]
    shade=ramp(t,13.917,14.329)
    for roof in stacks:
        if moving:contact(c,camera,roof,p,amount)
        else:
            edge=roof+np.array([-.048,.07,.0])
            camera.fill(c,edge,0x030304,.28*shade,.068*camera.scale)
    camera.enter(c,place)
    opening(c,t)
    for i,j in active:
        phase=1.263*(t-24.)
        slat(c,POSES[i],U,j,phase,max(amount,pulse(t,14.016,.226)),0,i,p)
    c.restore()
def entry(c,t,camera,variant):
    if t>=15.412:return
    camera.enter(c)
    for j,(s,x,y,theta) in enumerate([('3',1.5,7.504,0.),('4',3.551,5.,.0)]):
        a,b,d=((13.929,14.352,.611),(14.042,14.502,.641))[j]
        appear=arrival(t,a,b,3.239)
        depart=ease(t,14.965+j*.03,15.296+j*.05,1.83)
        alpha=appear*(1.-depart)
        if alpha<=.001:continue
        xf(c,x*U,y*U,1.,theta)
        if j==1:
            line0(c,(-.533*U,0.),(.446*U,0.),U*.029,WHITE,alpha)
        if j==0:rectclip(c,-.451*U,-.501*U,.902*U,.998*U)
        elif j==1:rectclip(c,-.548*U,-.441*U,.988*U,.882*U)
        drift=.914*U*(appear-1.+depart)
        if variant>=5:drift=.914*U*(appear-1.-depart)
        if variant==6:drift=.914*U*(appear-1.-ease(t,14.905+j*.03,15.294+j*.05,1.81))
        if variant==7:drift=.914*U*(appear-1.-ease(t,14.995+j*.023,15.417+j*.01,1.81))
        text(c,s,drift if j==1 else 0.,drift if j==0 else .0,d*U,BLACK,'Semibold',-.015,.5,.5)
        c.restore();c.restore()
    c.restore()
def question(c,t,camera,variant):
    if t<14.198 or t>15.608:return
    x,y=1.868,5.276
    a=arrival(t,14.198,14.658,3.239)
    v=variant
    p=advance(t)[0]
    if v==1:
        b=ease(t,14.803,15.089,1.712)
        place=PLACE
    elif v==2 or v>=5:
        b=ease(t,15.058,15.485,1.745)
        place=rotate(p)
    elif v==3:
        b=ease(t,15.198,15.568,1.583)
        place=rotate(p)
    elif v==4:
        b=ease(t,15.124,15.489,1.457)
        place=rotate(p)
    if b>=1.:return
    camera.enter(c,place)
    setclip(c,polygon(vertices(POSES[2],U)))
    xf(c,x*U,y*U,1.,-53.130102)
    rectclip(c,-.451*U,-.442*U,.902*U,.864*U)
    if v==4:
        xf(c,0.,.917*U*(1.-a),1.-b,-74.*b)
        text(c,'?',0.,0.,.702*U,WHITE,'Semibold',-.015,.5,.5)
        c.restore()
    else:text(c,'?',0.,.914*U*((1.-a)-b),.702*U,WHITE,'Semibold',-.015,.5,.5)
    c.restore();c.restore();c.restore();c.restore()
def compare(c,t,variant):
    if variant==0:return mint.pull(c,t)
    c.clear(color(PAPER))
    camera=angle(t)
    a,b=advance(t)
    fabric(c,t,camera)
    if t<FORM[0]:return
    if variant>=5:entry(c,t,camera,variant)
    face(c,t,camera,[(2,2)])
    if variant<5:entry(c,t,camera,variant)
    if a>0.:face(c,t,camera,[(2,0)],0,a)
    question(c,t,camera,variant)
    if b>0.:face(c,t,camera,[(0,1),(2,3)],1,b)
    if t>17.211:
        layer(c,ramp(t,17.211,STOP))
        c.drawRect(rect(0.,0.,1920.,1080.),paint(PAPER))
        camera.enter(c,pitch=PITCH_U)
        register(c,PITCH_U,0.,0.,0.,(t-24.)*1.263,0.,0,0.,0.,1.)
        c.restore();c.restore()
def render(c,val):compare(c,*val)
