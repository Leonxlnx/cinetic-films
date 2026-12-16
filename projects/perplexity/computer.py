"""Perplexity Computer. A follow-up becomes an inline visual explanation.

The generated illustration is an original design. The selected mode, effort
indicator and preview header follow first-party web examples. The subject
remains at a fixed scale as the preview opens out to the full frame.
"""
from frame import *
import wetprint
import opening

BEGIN=800
SUBMIT=1017
CARD_IN=1028
CUT=1186
FOLLOW='Show me why in 3D.'
LABEL='Soap film'
FOLLOW_S=16.3
FOLLOW_WT=433
WID=520.
HEI=93.
Z=2.86
PX=960.-.5*WID*Z
PY=540.-.5*HEI*Z
FW=width(FOLLOW,FOLLOW_S,FOLLOW_WT)
FW0=letter_x(FOLLOW,'in 3D.',FOLLOW_S,FOLLOW_WT,0.)
PATTERN='Ask a follow-up'
DEFAULT_DEPTH=620.
MAX_DEPTH=680.
MIN_DEPTH=4.
WHITE_BODY='#f8f8f6'
SUBDUED='#bec6c4'
RAIL='#445052'
CARD_W=1460.
CARD_H=866.
CARD_X=960.-CARD_W*.5
CARD_Y=540.-CARD_H*.5
CARD_Z=2.86
CARD_HEAD=34.*CARD_Z
CARD_R=10.*CARD_Z

@dataclass(frozen=True)
class Widget:
    x:float
    y:float
    w:float
    h:float
    r:float
    reveal:float
def panel_shape(f):
    v=wetprint.opening_amount(f)
    h=mix(2.34,HEI*Z,v)
    w=mix(1978.,WID*Z,curve(f,801.,837.,(.44,.004,.16,1.)))
    y=540.-h*.5
    x=960.-w*.5
    r=min(h*.5,16.*Z*v+1.)
    return Widget(x,y,w,h,r,v)
def input_card(c,f,g,focus):
    rev=g.reveal
    x,y,w,h,r=g.x,g.y,g.w,g.h,g.r
    power=rev*focus
    rect(c,x-1.,y+2.*Z,w+2.,h,'#36878a',r,.118*power,b=Z*16)
    rect(c,x,y+2.*Z,w,h,'#52483b',r,.055*rev,b=Z*4.)
    rect(c,x,y,w,h,WHITE,r)
    edge=tint('#e4e3df','#94b5b6',focus)
    rect(c,x,y,w,h,tint('#80adb8',edge,rev),r,1.,mix(1.34,.83*Z,rev))
def words(c,f):
    one=curve(f,852.,885.,(.27,.47,.18,1.))
    two=curve(f,884.,912.,(.22,.62,.18,1.))
    y=28.7
    a=smooth(f,817.,837.)
    if f<868.:
        exit=smooth(f,847.,865.)
        with crop(c,18.,13.,260.,27.):
            txt(c,PATTERN,20.,y-24.*exit,16.3,ui.GHOST,429,a=a*(1.-exit))
    if f>=852.:
        with crop(c,18.,y-13.,297.,26.):
            txt(c,'Show me why',20.,y+18.47*(1.-one),FOLLOW_S,INK,FOLLOW_WT,a=smooth(f,852.,867.))
            txt(c,'in 3D.',20.+FW0,y+18.47*(1.-two),FOLLOW_S,INK,FOLLOW_WT,a=smooth(f,884.,897.))
    caret=watch(f,913.,916.,938.,941.)+watch(f,971.,974.,1008.,1010.)
    if caret>0.:rect(c,20.+FW+.63,y-9.15,.88,18.3,INK,.32,caret)
def followup(s):
    f=s.f
    if f<806.:
        wetprint.draw(s)
        c=s.c
    else:
        c=s.start(PAPER)
        if f<=837.:
            x,y,z,vis=wetprint.thin_params(f,wetprint.composition(f))
            txt(c,wetprint.FAR,x,y,wetprint.TYPE*z,INK,wetprint.WT,'c',vis,wetprint.LS)
    g=panel_shape(f)
    focus=smooth(f,822.,851.)
    hit=triangle(f,1007.,1017.,1025.)
    working=smooth(f,1017.,1025.)
    input_card(c,f,g,focus)
    if f<810.:return
    with crop(c,g.x+1.,g.y+1.,g.w-2.,g.h-2.,g.r):
        with local(c,PX,PY,Z):
            q=curve(f,812.,838.,(.26,.64,.2,1.))
            hover=watch(f,846.,869.,887.,896.)
            press=triangle(f,865.,880.,892.)
            mode=curve(f,873.,902.,(.3,.02,.22,1.))
            with alpha(c,smooth(f,812.,828.),(0.,39.,WID,54.)):
                with local(c,0.,HEI-28.6+7.82*(1.-q)):
                    ui.toolbar(c,w=WID,v=mode,hover=hover,press=press,
                               send=1. if f>=862. else 0.,hot=watch(f,993.,1009.,1017.,1023.),hit=hit,working=working)
            words(c,f)

@dataclass(frozen=True)
class Card:
    x:float
    y:float
    w:float
    h:float
    r:float
    head:float
    v:float
    @property
    def top(self):return self.y+self.head
    @property
    def bottom(self):return self.y+self.h
def panel(v=0.,body_y=None,body_h=None):
    """Expand only the crop and title strip. The optical world never scales."""
    x=mix(CARD_X,-25.,v)
    y0=CARD_Y if body_y is None else body_y-CARD_HEAD
    h0=CARD_H if body_h is None else body_h+CARD_HEAD
    y=mix(y0,-CARD_HEAD-25.,v)
    w=mix(CARD_W,1970.,v)
    h=mix(h0,1130.+CARD_HEAD,v)
    r=CARD_R*(1.-v)
    return Card(x,y,w,h,r,CARD_HEAD,v)

def render_panel(c,g,inner,label=LABEL):
    show=1.-g.v
    if g.v>=1.:
        inner()
        return
    rect(c,g.x,g.y,g.w,g.h,WHITE,g.r)
    with crop(c,g.x,g.y,g.w,g.h,g.r):
        with local(c,g.x,g.y,CARD_Z):
            head=g.head/CARD_Z
            ui.icon(c,'panel',15.8,head*.5,MUTE,z=.82)
            txt(c,label,30.,head*.5,13.2,INK,483)
            for i,k in enumerate(['pin','expand','download']):
                ui.icon(c,k,g.w/CARD_Z-80.+31.*i,head*.5,MUTE,z=.84)
        with crop(c,g.x,g.top,g.w,g.h-g.head):
            inner()
    rect(c,g.x,g.y,g.w,g.h,HAIR,g.r,show,.8*CARD_Z)
def slider(c,x,y,d,a=1.,pulse=0.,zoom=1.,f=0.,reading=None):
    # This control belongs to the scientific illustration. Its travels
    # directly change the separation of the reflecting faces in nanometres.
    if a<=0:return
    g=sat((d-MIN_DEPTH)/(MAX_DEPTH-MIN_DEPTH))
    text='Film thickness'
    size=36.
    t=width(text,size,446,-.005)
    r=12.4+3.1*pulse
    bar=373.
    ws=width('680 nm',size,453)
    width0=t+bar+ws+83.
    x0=-width0*.5
    start=x0+t+42.
    with local(c,x,y,zoom):
        txt(c,text,x0,0.,size,SUBDUED,446,a=a,ls=-.005)
        rect(c,start,-2.36,bar,4.72,RAIL,2.4,a)
        rect(c,start,-2.36,bar*g,4.72,WHITE_BODY,2.4,a)
        if pulse>0:disc(c,start+bar*g,0.,r+8.,'#bcd3d3',pulse*.132*a)
        disc(c,start+bar*g,0.,r,WHITE_BODY,a)
        txt(c,'%d nm'%int(round(d if reading is None else reading)),width0*.5,0.,size,WHITE_BODY,453,'r',a)

def sphere_pose(f):
    """Move a mathematical cutting plane through the actual sphere.

    In normalized world space the plane is z = cut. Theta advances in
    polar angle so the projected radius, sin(theta), has a finite onset.
    The camera's elevation produces the opening ellipse.
    """
    t=(f-CARD_IN)/60.
    plane=curve(f,1062.,1129.,(.37,.0,.22,1.))
    alpha=pose=.225+.488*curve(f,1062.,1179.,(.33,.0,.29,1.))
    roll=.108*sin(pi*plane)
    cut=cos(plane*pi*.5)+.011*(1.-plane)**4
    h=curve(f,1118.,1188.,(.43,.0,.66,1.))
    r=mix(252.,389.,h)
    cy=535.+266.*h
    anchorX=960.+r*cos(alpha)*sin(roll)
    anchorY=cy-r*cos(alpha)*cos(roll)
    gap=.17+.22*curve(f,1103.,1185.,(.31,.02,.56,1.))
    return dict(center=(anchorX,anchorY),radius=r,
                pose=pose,squeeze=roll,time=.84+t*.87,
                light=-.31+.46*curve(f,1021.,1173.,(.23,.48,.44,.89)),
                style=1,shift=0.,seed=1,azimuth=0.,quality=2,
                control=(DEFAULT_DEPTH,gap,-1.,0.),
                extra=(1.,.96,.81,cut))
def split(f,base):
    # The front hemisphere falls toward the lens and exits while the still
    # illuminated back shell retains the circle of the original specimen.
    v=norm(f,1093.,1165.)
    t=v**1.59
    r=base['radius']*(1.+.20*t)
    pose=min(1.288,base['pose']+.63*curve(f,1097.,1149.,(.28,.11,.24,1.)))
    roll=base['squeeze']-.087*t
    x0,y0=base['center']
    xp=x0-base['radius']*cos(base['pose'])*sin(base['squeeze'])
    yp=y0+base['radius']*cos(base['pose'])*cos(base['squeeze'])
    xp+=35.*t
    yp+=954.*t
    return {**base,'style':3,'backdrop':0.,'radius':r,'pose':pose,'squeeze':roll,
            'center':(xp+r*cos(pose)*sin(roll),yp-r*cos(pose)*cos(roll))}

def cut(s):
    f=s.f
    expand=curve(f,1103.,1152.,(.47,.0,.21,1.))
    g=panel(expand)
    cfg=sphere_pose(f)
    c=s.take('study',**cfg)
    if 1063.<=f<1168.:s.lay('study',**split(f,cfg))
    visible=smooth(f,1094.,1076.)
    slider(c,960.,875.,DEFAULT_DEPTH,visible,0.,1.,f)
    if g.v>=1.:return
    shape=sk.Path()
    h=g.h-g.head
    shape.addRRect(rr(g.x,g.top,g.w,h,g.r))
    shape.addRect(xywh(g.x,g.top,g.w,h-g.r))
    c.save()
    c.clipPath(shape,sk.ClipOp.kDifference,True)
    rect(c,-2.,-2.,1924.,1084.,PAPER)
    render_panel(c,g,lambda:None)
    c.restore()
    # The lower inside half of the 1 px rule sits above the illustration.
    with stencil(c,shape):
        rect(c,g.x,g.y,g.w,g.h,HAIR,g.r,1.-g.v,.8*CARD_Z)
def draw(s):
    if s.f<CARD_IN:followup(s)
    else:cut(s)
if __name__=="__main__":
    proof('computer-a',[(t,draw) for t in (812,848,879,964,1037,1107,1136,1184)],render_width=1280,width=596)
