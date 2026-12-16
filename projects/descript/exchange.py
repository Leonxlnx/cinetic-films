"""A cut made of the exact letters reused by the next line.

The 'ow' in 'Now' belongs inside 'down'. The 'in' in 'count-in'
can lead 'into'. Retain the five printed letters of 'count' throughout.
The highlight becomes a moving ribbon with a front and reverse side.
At 977 the d and n have joined the ow, and the complete suffix lands
at 981. The shot has no local clock. The two edges meet the existing
words at their exact shaped coordinates.
"""
from words import *
import demo
from collections import namedtuple

OLD,NEW=demo.OLD,demo.NEW
BASE_A=demo.OLD_COUNT.anchor()[0]
BASE_B=demo.NEW_COUNT.anchor()[0]
Strip=namedtuple('Strip','key side color before after')
ARCS=(Strip('ow',-1,MINT,CANVAS,MINT),Strip('in',+1,MELON,MELON,CANVAS))

SOURCES={k:OLD.select(k) for k in ('N','ow','turn that','-','in')}
TARGETS={k:NEW.select(k) for k in ('in','to a','d','ow','n.')}
CORE=list('count')
HEART=[demo.OLD.select(k,1 if k in ('o','u','n') else 3 if k=='t' else 0) for k in CORE]
for k,v in zip(CORE,HEART):
    assert v.ink[0]>=demo.OLD_COUNT.ink[0]-.01,(k,v.ink)
for arc in ARCS:
    assert max(abs(a-b) for a,b in zip(inkdim(SOURCES[arc.key]),inkdim(TARGETS[arc.key])))<.001

def draw_at(c,v,x,y,col,a=1):
    with posed(c,x,y):draw(c,v.path,col,a)

def cut_type(c,v,x,y,t,hue,sgn,anchor=0):
    """Fold a piece into the cut boundary nearest its destination."""
    if t<.0005:
        draw_at(c,v,x,y,hue)
        return
    if t>=.9999:return
    ax,ay=v.anchor(anchor,.5)
    with save(c):
        c.concat(fold_matrix(x+ax,y+ay-sgn*55*t,48*t,
                         yaw=0,pitch=sgn*85*t,fl=1240))
        c.translate(-ax,-ay)
        draw(c,v.path,blend(hue,PLUM,.6*t),a=1-ease(t,.73,1))

# (frame, value, derivative). The actual transfer clears the baseline
# before moving horizontally. Integral eights fall on 936,954,963 and 972.
def channel(t,poses):
    if t<poses[0][0]:return poses[0][1]
    for (a,l,vl),(b,r,vr) in zip(poses,poses[1:]):
        if t>=b:continue
        p=u(t,a,b)
        return mix(l,r,smooth(p))+(b-a)*p*(1-p)*((1-p)*vl-p*vr)
    return poses[-1][1]

def common(f):
    return CX+mix(BASE_A,BASE_B,ease(f,945,964))

def spread(f):
    return gate(f,950,961,966,976)

def heart(c,f):
    intensity=spread(f)
    for i,v in enumerate(HEART):
        ax,ay=v.anchor()
        z=1+.285*intensity
        cx=common(f)+(ax-BASE_A)*z+(i-2)*19.5*intensity
        y=CY+ay*z
        col=blend(MELON,MINT,ease(f,951+i*3,961+i*3))
        with posed(c,cx,y,z):
            draw_at(c,v,-ax,-ay,col)

def land(f):
    """The rebuilt suffix lands as one word in the space before the next accent."""
    return channel(f,((969,-305,0),(974,-181,19),(977,-113,30),
                       (980,-16,24),(981,0,5),(982,1.8,0),(984,0,0)))

def surround(c,f):
    if f<955:
        x=common(f)-BASE_A
        q=ease(f,944,951)
        cut_type(c,SOURCES['N'],CX-42*q,CY,q,CANVAS,-1)
        cut_type(c,SOURCES['turn that'],mix(CX,x,.59),CY,ease(f,944,951),CANVAS,-1,1)
        cut_type(c,SOURCES['-'],x,CY,ease(f,945,951),MELON,1)
    if f>971:
        x=CX
        cut_type(c,TARGETS['to a'],x+6*(1-ease(f,975,978)),CY,1-ease(f,973,979),CANVAS,-1,1)
        y=CY+land(f)
        cut_type(c,TARGETS['d'],x,y,1-ease(f,973,977),MINT,1)
        cut_type(c,TARGETS['n.'],x,y,1-ease(f,973,977),MINT,1)

Pose=namedtuple('Pose','x y a b z angle fill dark turn edge aperture')
def pose(arc,f):
    ink=SOURCES[arc.key]; goal=TARGETS[arc.key]
    w,h=inkdim(ink)
    sign=-arc.side
    x0,y0=ink.anchor()
    x1,y1=goal.anchor()
    a=119 if sign>0 else 96
    b=100
    if sign>0:
        X=channel(f,((945,x0,0),(952,-399,8),(963,31,53),
                        (970,310,0),(975,x1,0)))
        Y=channel(f,((945,0,0),(952,-115,-28),(960,-263,-6),
                        (964,-274,0),(970,-232,14),(974,-181,19))) if f<974 else land(f)
        lift=gate(f,945,957,968,975)
        angle=channel(f,((946,0,0),(955,-15,0),(964,0,2.1),
                         (970,14,0),(975,0,0)))
        shade=0xff35735b
        light=0xffdeffe0
        mask=gate(f,925,937,982,991)
    else:
        X=channel(f,((945,-x0,0),(952,-490,13),(963,28,58),
                        (971,413,0),(977,-x1,0)))
        Y=channel(f,((945,0,0),(952,-155,-30),(960,-278,-7),
                        (964,-287,0),(971,-209,22),(976,-35,31),(978,0,0)))
        lift=gate(f,945,957,970,977)
        angle=channel(f,((946,0,0),(955,-14,0),(964,0,2.2),
                         (971,13,0),(976,0,0)))
        shade=0xffb44430
        light=0xffffd6bd
        mask=gate(f,917,929,981,991)
    curl=gate(f,946,958,967,974 if sign>0 else 975)
    return Pose(X,Y,mix(.5*w+1.45,a,lift),
                mix(59,b,lift),1+(.33 if sign>0 else .44)*lift,angle,arc.color,shade,curl,light,mask)

def rim(t):
    x,y,a,b,z,angle=t[:6]
    u0=cos(angle*pi/180);v0=sin(angle*pi/180)
    def corner(i,j):
        return x+i*u0*a-j*v0*b,y+i*v0*a+j*u0*b
    return (corner(-1,-1),corner(1,-1),corner(1,1),corner(-1,1),u0,v0)
def spine(t,ul,ll):
    x0,y0=.5*(ul[0]+ll[0]),.5*(ul[1]+ll[1])
    q=t.turn
    fx=mix(min(ul[0],ll[0]),-592,q)
    reach=x0-fx
    roll=q*ease(-fx,237,538)*ease(reach,3,70)
    # Until the edge is broad enough to turn over, bias the fold lower
    # than the departing piece. Both curves touch the same upright.
    bias=reach*.35*(1-ease(reach,40,120))*ease(q,0,.24)
    fy=y0+max(0,-129-y0)*roll+bias
    return fx,fy,roll,reach

def bent(c,t):
    """The upper and lower edges pass around the same vertical tangent."""
    ul,ur,lr,ll,dx,dy=rim(t)
    x0,y0=.5*(ul[0]+ll[0]),.5*(ul[1]+ll[1])
    q=t.turn
    fx,fy,roll,reach=spine(t,ul,ll)
    if reach<.045 or q<=0:
        draw(c,poly((ul,ur,lr,ll)),t.fill)
        return
    # Stay well clear of the common word as the paper rolls itself closed.
    fh=mix(t.b*dx,86,q)
    left=(fx,fy-fh); right=(fx,fy+fh)
    rx=fx+282*roll
    ry=fy+128*roll
    rb=fh*(1-.18*roll)
    a=abs(fy-y0)
    turn=min(48*q+a*.88,reach*.83)*ease(reach,0,48)
    length=min(260.,(min(ul[0],ll[0])-fx)*.51)
    shadow=sk.Path()
    shadow.moveTo(*left)
    if roll>.008:
        shadow.cubicTo(fx,left[1]+108*roll,rx-167*roll,ry-rb,rx,ry-rb)
        shadow.lineTo(rx,ry+rb)
        shadow.cubicTo(rx-167*roll,ry+rb,fx,right[1]+108*roll,*right)
        shadow.close()
        shade=linear(fx,0,rx,0,
               [blend(t.dark,t.fill,.67),t.dark,blend(t.dark,t.fill,.23),blend(t.dark,t.fill,.41)],
               [0,.16,.65,1])
        draw(c,shadow,WHITE,shader=shade)
    path=sk.Path()
    path.moveTo(*left)
    path.cubicTo(fx,left[1]-turn,ul[0]-length*dx,ul[1]-length*dy,*ul)
    path.lineTo(*ur);path.lineTo(*lr);path.lineTo(*ll)
    path.cubicTo(ll[0]-length*dx,ll[1]-length*dy,fx,right[1]-turn,*right)
    path.close()
    h=min(212,reach*.88)
    if h<.7:draw(c,path,t.fill)
    else:
        ink=linear(fx,0,fx+h,0,
             [blend(t.fill,t.dark,.58*roll),blend(t.fill,t.edge,.84*roll),t.fill],
             [0,.42,1])
        draw(c,path,WHITE,shader=ink)

def strip(c,f,arc):
    before=SOURCES[arc.key]
    after=TARGETS[arc.key]
    t=pose(arc,f)
    s=-arc.side
    if t.aperture==0:
        if f<960:draw_at(c,before,CX,CY,arc.before)
        else:draw_at(c,after,CX,CY,arc.after)
        return
    with posed(c,CX,CY,s,s):
        x,y,a,b,z,angle=t[:6]
        ax,ay=before.anchor()
        offset=ay*(1-u(b,59,100))
        def mark(color):
            with posed(c,x,y,z*s,rot=angle):
                draw_at(c,before,-ax,-ay+offset,color)
        if t.aperture<1:
            mark(arc.before if f<963 else arc.after)
            with clipped(c,rect(x-a-1,y-b-1,(a*2+2)*t.aperture,b*2+2)):
                bent(c,t)
                mark(PLUM)
        else:
            bent(c,t)
            mark(PLUM)

def ink(c,f):
    surround(c,f)
    for arc in ARCS:strip(c,f,arc)
    heart(c,f)

def evaluate(f):
    for arc in ARCS:
        t=pose(arc,f)
        ul,ur,lr,ll,dx,dy=rim(t)
        yield from [ul,ur,lr,ll]
        yield (t.x-t.a+(2*t.a+2)*t.aperture,t.y)
        fx,fy,roll,reach=spine(t,ul,ll)
        yield (fx,fy)
        yield (fx+282*roll,fy+128*roll)
    yield (common(f),0)
    yield (0,land(f))

def speed(f):
    rate=max(hypot(a-c,b-d) for (a,b),(c,d) in zip(evaluate(f-.5),evaluate(f+.5)))
    if 944<=f<=953: rate=max(rate,31)
    if 971<=f<=979: rate=max(rate,39)
    return rate*1.15

def paint_turn(c,f,curved=True):
    assert 918<=f<1001
    if f>=991:return demo.retitle(c,1001,curved)
    fill(c,PLUM)
    spread=gate(f,944,958,969,983)
    region=center(CX,CY,1360,235+680*spread)
    sample_change(c,f,region,ink,speed(f),shutter=.22,max_samples=54)
