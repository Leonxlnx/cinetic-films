"""Shared-screen view after Mae has chosen the application to share.

The hero drawing is a single gesture on the screen. Its tip and pressure
share a measured arc-length parameter, so there is no gap on the fast turn.
"""
from room import *
from duet import CW,CH,FELT,edition
from controls import pencil
from contextlib import contextmanager

FRAME=(111.5,33.,632.,343.)
PORT=(116.5,80.,622.,291.)
SX=PORT[0]+PORT[2]/2
SY=PORT[1]+PORT[3]/2
PW=168.
OFFSET=136.
PBASE=0x1D1C1D
ARROW=(653.7,57.2)
ANNOTATE=(1020,1024)
STROKE=(1086.,1144.)
AMBER=0xFFC146
BOTH=0xF5C658

def speaker_id(t):
    if t<1187:return 0
    return 1 if t<1254 else 0
def participant(c,id,x,y,size,level,t):
    edge=WHITE if level>.01 else None
    avatar(c,id,x,y,size,.165,border=edge,st=.037*level)
    with save(c,x+4.4,y+size-12,.68):
        strength=.61+.34*cos(t*.22+id)**2
        badge(c,id,0.,0.,level>.45,strength*level,level<.45)
def sidebar(c,t):
    p=ease(t,1184.,1189.)-ease(t,1251.,1256.)
    x=13.;d=91.4
    participant(c,0,x,108.,d,1-p,t)
    if t<1400.:participant(c,1,x,208.,d,p,t)

def screenbar(c,t):
    x,y,w,h=FRAME
    box(c,x,y,w,h,PBASE,12.5)
    avatar(c,0,x+10.9,y+8.65,29.,.148)
    ui(c,NAMES[0],x+48,y+16.9,12.8,700,WHITE)
    ui(c,'Screen share',x+48,y+34.0,10.5,400,0xF4F4F4)
    bx=x+80.4;by=y+8.52
    box(c,bx,by,91.6,17.4,WHITE,4.52)
    reddot(c,bx+10.6,by+8.8,5.25)
    ui(c,'AI Notes are on',bx+19.2,by+8.8,9.3,700,DARK)
    row=ARROW[1]
    line(c,(634.8,row-6.1),(634.8,row+6.1),0x6E686D,.74)
    for k,cx in [('minus',581.),('plus',614.),('pen',ARROW[0]),('expand',687.),('close',719.)]:
        col=WHITE
        if k=='pen':
            hit=joinvalue(t,*ANNOTATE)
            hover=ease(t,1001.7,1007.7)
            on=ease(t,1023.,1028.)
            ink=blend(PBASE,0x4F4A4E,hover)
            ink=blend(ink,0x3E3A40,hit)
            ink=blend(ink,0xFEFEFE,on)
            box(c,cx-13.2,row-13.2,26.4,26.4,ink,6.6)
            col=blend(WHITE,DARK,on)
        icon(c,k,cx,row,16.3,col,1.58)

def art_center(id):
    return SX+(2*id-1)*OFFSET,SY
def work(c,bg=FELT):
    box(c,*PORT,bg)
    for id in (0,1):
        with save(c,*art_center(id),PW/CW,origin=(CW*.5,CH*.5)):
            edition(c,id)

# One closed freehand callout. The curved return extends past the opening.
GESTURE=np.array([[493.2,102.8],
        [553.1,79.7],[636.2,97.3],[674.3,147.2],
        [718.8,205.4],[698.5,288.8],[656.2,331.1],
        [612.5,375.6],[493.5,363.2],[447.7,318.2],
        [400.9,272.3],[394.3,193.3],[427.7,143.5],
        [448.2,112.5],[503.9,89.3],[552.2,94.9],
        [562.8,96.2],[573.7,98.6],[580.2,102.2]])
# Preserve a few points of hand-drawn clearance around all four trim corners.
GESTURE=(GESTURE-[551.5,225.5])*[1.083,1.027]+[551.5,225.5]
GESTURE[7:11,0]-=5.8
GESTURE[:,0]+=12.
@lru_cache(maxsize=1)
def samples():
    # Flatten at a spacing well under 0.1 px error at the closest camera point.
    p=[]
    for j in range((len(GESTURE)-1)//3):
        curve=GESTURE[j*3:j*3+4]
        for k in range(84):
            p.append(cubic(*curve,k/84.))
    p.append(tuple(GESTURE[-1]))
    p=np.asarray(p,dtype=float)
    dur=np.hypot(*np.diff(p,axis=0).T)
    dist=np.r_[0,np.cumsum(dur)]
    dist/=dist[-1]
    return p,dist

def stroke_position(t):
    start,end=STROKE
    u0=u(t,start,end)
    # A gentle breathing acceleration allows one longer curved return.
    q=swing(u0,0.,1.,.51,1.264,1.3)
    q+=.011*sin(2*tau*q)*sin(pi*q)
    return sat(q)

def sample_at(f):
    pts,d=samples()
    i=max(0,min(len(pts)-2,int(np.searchsorted(d,f))-1))
    v=u(f,d[i],d[i+1])
    tip=vblend(pts[i],pts[i+1],v)
    return i,tip

def draw(c,t):
    q=stroke_position(t)
    if q<=0.:return
    p,d=samples()
    end,tip=sample_at(q)
    path=sk.Path()
    path.moveTo(*p[0])
    for xy in p[1:end+1]:path.lineTo(*xy)
    path.lineTo(*tip)
    mark(c,path,AMBER,5.52,.984)

def aim(t):
    if t<=1025:
        q=swing(t,980.,1007.,.42,1.63,2.4)
        return cubic((423.,147.),(485.,93.),(633.,103.),(ARROW[0]+3.,ARROW[1]+2.9),q)
    if t<1086.:
        # The pencil appears under the icon as the pointer crosses onto the screen.
        q=swing(t,1025.,1086.,.32,1.63,2.46)
        # At the boundary the new pencil slides out along the axis of the
        # pencil icon, clear of the adjacent full-screen control. A shallow
        # lateral wind-up keeps the point on its arc as the camera withdraws.
        x,y=cubic((ARROW[0]+3.,ARROW[1]+2.9),(563.,154.),(560.,86.7),GESTURE[0],q)
        return x-30.*sin(pi*u(t,1037.,1086.))**2,y
    if t<=STROKE[1]:
        return sample_at(stroke_position(t))[1]
    q=swing(t,1145.,1175.,.4,1.9,2.7)
    return cubic(GESTURE[-1],(624.,107.),(690.,151.),(702.,145.),q)

def pointer_hot(c,t):
    if t<=980. or t>1199:return
    # Retire the last fleck before the screen cuts through to the paper.
    visible=out(t,980.,989.)*(1-ease(t,1176.,1194.3))
    if visible<.001:return
    down=joinvalue(t,*ANNOTATE)
    p=aim(t)
    # The nib becomes active at the shared image boundary. The control
    # itself takes an arrow, as does the approach from within the artwork.
    if t<ANNOTATE[1] or p[1]<PORT[1]:
        px=18.0
        arrow(c,*p,px*visible,down)
        return
    step=out(t,1032.2,1037.,2.8)
    press=ease(t,1078.,1087.)-ease(t,1144.,1153.)
    angle=-1.52*press
    size=(21.4+5.9*step-2.8*press)*visible
    pencil(c,*p,size,angle)

def viewport(c,t,mouse=True,static=False):
    screenbar(c,t)
    with save(c):
        crop(c,*PORT,9.5)
        work(c)
        if not static:draw(c,t)
    if mouse:pointer_hot(c,t)

def active(c,t,selected=None,mouse=True):
    frame_bg(c)
    sidebar(c,t)
    controls(c,selected or {})
    viewport(c,t,mouse=mouse)

def test():
    moments=(987.,1016.,1106.,1162.)
    s,c=page(RW*2+30,RH*2+30,.873,PULP)
    for i,t in enumerate(moments):
        with save(c,10+(RW+10)*(i%2),10+(RH+10)*(i//2)):
            active(c,t)
    export(s,D/'cache'/'screen-A.png')
    pts,d=samples()
    delta=np.array([np.linalg.norm(np.subtract(aim(t),aim(t-1))) for t in range(1087,1145)])
    print('panel',PORT,'starts',aim(1086),'ends',aim(1144),'bounds',pts.min(axis=0),pts.max(axis=0),'velocity',delta.min(),delta.max())
if __name__=='__main__':test()
