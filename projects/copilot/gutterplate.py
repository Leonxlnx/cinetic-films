"""Study a registration from the converging leaves to the real gutter contour."""
import entry,editor,divide,hint,traverse
from stage import *
from unittest.mock import patch
from contextlib import ExitStack
from groove_camera import inject

def substitute(name):
    txt=inject(name)
    if name=='press.vert':
        a=txt.index('        vec2 dir=vec2(1.-2.*y')
        b=txt.index('        vec2 p=mat2',a)
        txt=txt[:a]+source('direction.glsl')+txt[b:]
        txt=txt.replace('1.-k*12.-wall,closeness','.09-k*.6-wall*.02,closeness')
    return txt
def project_arrow(unit=132.*.93/16.,scale=1.087):
    cx,cy=divide.CUE
    return (960.+(cx+.5*unit-960.)/scale,
            540.+(cy+3.*unit-540.)/scale,2.5*unit/scale)
def measure():
    x,y,r=project_arrow()
    u=132.*.93/16.
    a=1.087
    for px,py,target_u,target_v in [(0.,1.,8.501,13.5),(-2.,-1.,3.501,8.5),
                                     (2.,-1.,13.501,8.5),(0.,-3.4,8.501,2.5)]:
        here=np.array([960.+(x+px*r-960.)*a,540.+(y+py*r-540.)*a])
        there=np.array(divide.CUE)+u*np.array([target_u-8.,target_v-8.])
        print('full',here.round(4),'target',there.round(4),'error',(here-there).round(5))

def arrow(st,q):
    # A study of just the window after both leaves have separated from type.
    if q<715.:raise ValueError(q)
    aim=view(960.,540.,1.087,d=2400.)
    st.open()
    if q>735.:
        im=st.ui('landing',top='12',mode='landing',blink=1.)
        st.full(im,opacity=ease(q,735.,758.))
    if q>756.:
        im=st.ui('down',top='12',mode='down',blink=1.)
        st.full(im,opacity=ramp(q,756.,763.))
    land=ease(q,720.,756.,2.02)
    r=ease(q,688.,734.,1.45)
    x,y,radius=project_arrow()
    position=(mix(1095.,x,land),mix(527.,y,land))
    radius=zoom(183.,radius,land)
    opp=1.-ramp(q,760.,768.)
    if opp>.0:
        st.press.draw(q/60.,aim,split=(2.6,0.),splitDelay=.1274,
            spread=(.0,.0),light=.437,slit=0.,curl=0.,
            wind=1.,stamp=1.,converge=(1.2*r,radius,pi*.5*ease(q,698.,739.),opp),at=position)

true_rr=editor.rr

def compact(c,x,y,w,h,*args,**kwargs):
    if x==34 and w==355 and y>800.:
        x=242.;w=148.
    true_rr(c,x,y,w,h,*args,**kwargs)

def menu_camera(q):
    settle=ramp(q,771.,849.)
    drift=ramp(q,827.,1010.)
    z=1.+.014*settle+.117*drift
    x=960.-18.*settle-42.*drift
    y=540.+11.*settle-63.*drift
    return view(x,y,z,0.,0.,0.)

def key(st,q,cam):
    # The editorial rendering begins exactly on the shortcut printed in VS Code.
    contact=q-hint.JUMP
    if q<922. or contact>28.:return
    into=ease(q,922.,961.,2.15)
    bow=pulse(q,957.,9.)
    out=ease(contact,8.,26.)
    pressure=ramp(contact,-5.7,-.1)*(1.-ramp(contact,1.9,10.))
    x0=242.+(369.-32.)*2.17+20.4
    y0=131.6+93.*2.17+10.9
    x=mix(x0,1426.,into)+11.*bow+690.*out
    y=mix(y0,487.,into)-82.*sin(pi*into)-57.*out
    z=.31+.71*into+.065*bow-.019*pressure
    alpha=ramp(q,922.,934.)*(1.-ramp(contact,12.,23.))
    st.key(x,y,z,-19.*sin(pi*into)+2.*bow+12.*out,pressure,alpha,0.,cam)

MENU=(1152.,964.)
def pop(st,name,active):
    with patch.multiple(hint,MENU_AT=(242.,131.6),MENU_SCALE=2.17):
        return st.make(name,MENU,st.res,lambda c:hint.tooltip(c,active))

def menu(st,q):
    shade=ease(q,833.,881.)
    st.open(tuple(mix(31.,n,shade) for n in (8,12,16)))
    cam=menu_camera(q)
    hot=step(q,831.,839.)
    travel=ease(q,784.,834.,1.75)
    scull=ease(q,858.,893.,1.85)
    select=ease(q,891.,916.,1.9)
    x=1102.-787.*travel-74.*sin(pi*travel)+115.*scull+162.*select
    y=491.+489.*travel-124.*sin(pi*travel)-500.*scull-147.*select
    if hot<1.:st.full(st.ui('down',top='12',mode='down'),camera=cam)
    if hot>0.:st.full(st.ui('active',top='12',mode='hover-arrow'),camera=cam,opacity=hot*(1.-.946*shade))
    scale=ramp(q,837.,842.)
    hit=int(y<385.)
    if scale>0.:
        hover=pop(st,'tooltip'+str(hit),bool(hit))
        st.draw(hover,MENU,(0.,14.*(1.-scale),0.),anchor=(0.,0.),camera=cam,opacity=scale)
    hint.arrow(st,x,y,1.08,ramp(q,773.,786.)*(1.-ramp(q,928.,949.)),cam)
    key(st,q,cam)

def present(st,q):
    with ExitStack() as stack:
        stack.enter_context(patch.object(editor,'rr',compact))
        if q<771.:arrow(st,q)
        else:menu(st,q)

def frames(keys,gate=480):
    with patch('press.source',substitute):st=Stage(Device(gate))
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:present(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/f'cue-{k}.png')

if __name__=='__main__':
    measure()
    frames([729,742,754,759,763,780,840,883,913,982])
