"""A short pressure release. Paint is ejected at the four feet of 'jump'.

Each front starts from its own wet mark, with higher pressure near the
outside. A few wet loads draw split ligaments behind them. Small droplets
detach and fall under gravity. The slower central load is left on the page.
"""
from stroke import *
import random as ran
from typing import NamedTuple
COLOR={
    'oxide':(0x9b2b08,0xcb3b00,0xef4e00,0xf46200,0xff8426,0xffb358),
    'cinder':(0x751815,0x972107,0xba3405,0xd64404,0xeb5410,0xec7a29),
    'lapis':(0x0e1520,0x18283f,0x243b62,0x375692,0x4c6ba6,0x8da1ce),
    'straw':(0xb65b13,0xc96b13,0xde8e24,0xf1a037,0xf6ba53,0xffde81),
    'night':(0x0d0e09,0x14140e,0x1e1e17,0x25231e,0x37362c,0x4e4b45)
}
HEIGHT=196.
HERO=shape('jump')
SOURCE_Y=608.
def pressure(t):
    return sat(1.-exp(-.108*max(0,t)))
def arc(t,z=0.):return .048*(t-z)**2
def flight(t,k=.038):return (1.-exp(-max(0,t)*k))/k
def launch(t,az,vx,g=1.):
    return cos(az)*vx*flight(t),sin(az)*vx*flight(t)+.112*g*t*t
def bulb_path(i):
    rng=ran.Random(i*799+7)
    a=1.+rng.uniform(-.24,.32)
    b=.57+rng.uniform(-.22,.19)
    path=sk.Path()
    path.moveTo(-a,.14)
    path.cubicTo(-.77,.67,-.23,.57,.11,b)
    path.cubicTo(.63,b+.08,1.08,.41,1.,-.033)
    path.cubicTo(.95,-.51,.64,-.67,.18,-b-.055)
    path.cubicTo(-.51,-b+.08,-a-.04,-.31,-a,.14)
    return path.close()
BULBS=tuple(bulb_path(j) for j in range(13))
SHINE=pathdata('M0 -.39 Q.52 -.51 .71 -.28 Q.44 -.37 .27 -.30 Q.09 -.31 0 -.39 Z')
class Drop(NamedTuple):
    x:float
    y:float
    vx:float
    vy:float
    r:float
    rx:float
    start:float
    k:float
    g:float
    col:int
    tag:int
    shape:int
    spin:float
    life:float
@memo(None)
def solid(col):return pig(col)
def grains(c,drops,t,field=1.):
    for d in drops:
        f=t-d.start
        if not (0<f<d.life):continue
        v=flight(f,d.k)
        x,y=d.x+v*d.vx,d.y+v*d.vy+(.082*f*f*d.g)
        if not (-144.<x<2064. and -154.<y<1234.):continue
        diameter=d.r*field*min(1.,f*.5,sqrt(max(0.,(d.life-f)*.125)))
        if diameter<.29:continue
        if diameter<1.38:
            dot(c,x,y,diameter*.84,d.col,pen=solid(d.col))
            continue
        angle=degrees(atan2(d.vy+.165*f*d.g,d.vx))+f*d.spin
        w=diameter*(d.rx+exp(-.094*f)*1.8)
        h=diameter*1.35
        c.save()
        c.translate(x,y)
        c.rotate(angle)
        c.scale(w,h)
        c.drawPath(BULBS[d.shape],solid(d.col))
        if diameter>5.5:
            c.drawPath(SHINE,pig(PAPER,.47))
        c.restore()
def jet(x,y,a,s,width,reach,tag,rng,n=11,delay=0.,scale=1.):
    # Directions in degrees, s in native pixels per frame before drag.
    drops=[]
    for i in range(n):
        seed=rng.random()
        broad=(i<n*.25)
        b=radians(a+rng.gauss(0,width*(1.15 if not broad else .52)))
        angle=rng.gauss(0.,.04)
        p=s*rng.uniform(reach*.56,reach*1.27)*(1.02 if broad else .85)
        vx,vy=p*cos(b),p*sin(b)
        r=(.85+seed**4*9.5+(rng.random()**3*5.)*(1 if broad else .25))*scale
        hue=rng.choices(range(6),weights=[1,4,8,7,5,2],k=1)[0]
        if i%7==3:hue=1
        color=COLOR[tag][hue]
        drops.append(Drop(x+rng.gauss(0.,5.),y+rng.gauss(0.,1.4),vx,vy,r,rng.uniform(.85,1.99) if broad else rng.uniform(.72,1.58),
                          delay+rng.uniform(.0,4.7),rng.uniform(.02,.047),rng.uniform(.65,1.45),color,hue,rng.randint(0,len(BULBS)-1),angle*7.,rng.uniform(56,112)))
    return tuple(drops)
@memo(None)
def cloud(mode=0):
    rng=ran.Random(8182+mode*27)
    drops=[]
    for i,(x,theta,v,sigma,w,n,c) in enumerate((
        (795,195,37,5,1.15,33,'oxide'),
        (812,212,27,6,1.,18,'straw'),
        (817,231,32,7,.87,22,'cinder'),
        (813,175,40,5,.95,21,'lapis'),
        (853,249,22,10,.64,13,'lapis'),
        (900,275,19,10,.85,15,'lapis'),
        (1158,323,45,5,1.,38,'oxide'),
        (1158,315,32,7,.62,16,'straw'),
        (1127,292,21,6,.83,19,'lapis'),
        (1106,342,36,4,1.21,24,'oxide'),
        (1110,351,26,4,.86,13,'lapis'),
        (1112,9,38,5,1.01,30,'lapis'),
        (1152,28,30,6,1.,14,'straw'),
        (1128,47,19,8,1.,22,'oxide'),
        (996,67,13,9,.63,9,'cinder'),
        (825,116,17,5,.54,12,'lapis'),
        (817,149,32,7,1.,30,'oxide'),
        (805,160,29,6,.81,19,'straw')
    )):
        if mode==1:c='oxide' if c in ('lapis','straw') else 'lapis'
        drops.extend(jet(x,SOURCE_Y+rng.uniform(-10,6),theta,v,sigma,1.,c,rng,n,rng.uniform(0,2.),w))
    return tuple(drops)
def ripple_ink(c,x,y,r,w,color,theta):
    c.save()
    c.translate(x,y)
    c.rotate(theta)
    c.scale(r,w)
    c.drawPath(BULBS[7],solid(color))
    c.restore()
class Tongue(NamedTuple):
    x0:float
    y0:float
    angle:float
    weight:float
    speed:float
    bend:float
    delay:float
    pigment:str
    seed:int
    lifespan:float
    tension:float
@memo(None)
def tongues(mode=0):
    entries=[]
    rng=ran.Random(24+mode*71)
    for i,(x,a,w,v,b,s,k) in enumerate((
        (811,194,81,35,-22,0,'oxide'),(821,202,45,35,16,1.4,'cinder'),
        (828,237,50,21,34,.5,'oxide'),(830,227,29,30,-12,.8,'straw'),
        (839,214,44,28,-19,1.2,'oxide'),(959,254,36,17,-28,.4,'lapis'),
        (1085,309,39,22,-32,1.,'oxide'),(1151,315,111,33,12,.2,'oxide'),
        (1139,326,64,36,-21,1.,'cinder'),(1149,336,27,38,10,.4,'oxide'),
        (1160,347,34,32,-14,0,'straw'),(1131,356,42,27,24,1.6,'lapis'),
        (1151,9,71,34,15,.3,'lapis'),(1122,19,40,27,-16,.4,'straw'),
        (1141,35,46,21,-24,.6,'oxide'),(1050,54,30,17,-22,2.,'oxide'),
        (926,111,28,12,-23,1.5,'lapis'),(819,142,58,27,32,.7,'oxide'),
        (805,154,88,31,16,1.3,'cinder'),(816,160,31,35,-23,1.5,'straw'),
        (827,181,64,29,19,.3,'lapis'),(799,173,29,39,27,1.7,'lapis'),
    )):
        if mode==1:k='oxide' if k in ('lapis','straw') else 'lapis'
        entries.append(Tongue(x,SOURCE_Y+rng.uniform(-7.,6.),radians(a),w,v,b,s,k,rng.randrange(112),rng.uniform(45.,74.),rng.uniform(.50,1.5)))
    return tuple(entries)
def fill(c,v,col):c.drawPath(v,solid(col))
def tongue(c,q,t,material=True):
    age=t-q.delay
    if age<=0.:return
    amp=pressure(age)
    a=q.angle
    vel=q.speed
    length=vel*flight(age,.046)
    drift=.045*age*age
    recede=smoothed(age,q.lifespan*.6,q.lifespan+25)
    length*=1.-recede*.12
    if length<1.:return
    # The bulk sticks to the plane. Finer threads have a longer ballistic arc.
    y0=q.y0
    x0=q.x0
    sinu,cosu=sin(a),cos(a)
    def frame(s):
        x=length*s
        y=amp*q.bend*sin(s*pi*1.4)+drift*(s*s)*.34
        return x0+x*cosu-y*sinu,y0+x*sinu+y*cosu
    scale=snap(age,0.,4.5)*(1.-.55*recede)
    w=q.weight*scale*.9
    if w<.2:return
    tnorm=sin(q.seed)
    # A thin neck connects the released lobe to the broad wet mark.
    def point(s,z):
        x,y=frame(s)
        offset=w*z
        return x-sinu*offset,y+cosu*offset
    p=sk.Path()
    p.moveTo(*point(0.,-.58))
    p.cubicTo(*point(.36,-.56),*point(.39,-.07),*point(.67,-.183))
    p.cubicTo(*point(.70,-.21),*point(.831,-.045),*point(.92,-.07))
    p.cubicTo(*point(.97,-.113),*point(1.014,-.115),*point(1.,0.))
    p.cubicTo(*point(.975,.16),*point(.95,.051),*point(.86,.06))
    p.cubicTo(*point(.66,.09),*point(.6,.192),*point(.48,.183))
    p.cubicTo(*point(.33,.23),*point(.17,.55),*point(.01,.5))
    p.close()
    palette=COLOR[q.pigment]
    fill(c,p,palette[3 if q.seed%3 else 2])
    if material and q.weight>34:
        c.save()
        c.clipPath(p,doAntiAlias=True)
        tx=tuple((*frame(s),z*w) for s,z in [(0.,1.75),(.29,1.5),(.74,.52),(1.2,.7)])
        swipe(c,q.pigment,tx,roll=q.seed%2==0,steps=14)
        c.restore()
    if w>16.:
        shine=sk.Path()
        shine.moveTo(*point(.43,-.13))
        shine.cubicTo(*point(.56,-.075),*point(.73,-.125),*point(.96,-.02))
        c.drawPath(shine,stroke(palette[5],max(.56,w*.017),.51))
        x,y=point(.963,-.035)
        ripple_ink(c,x,y,w*.036,w*.018,palette[5],degrees(a))
def pull(c,name,origin,points,t,delay,period=24.,roll=False):
    age=t-delay
    if age<=0.:return
    hit=1.-exp(-age*3.1/period)
    k=1.-exp(-age*5./period)
    x0,y0=origin
    center=lerp(0.,1.,smooth(age,0.,period))
    path=tuple((lerp(x0,x,hit),lerp(y0,y,hit)+arc(age)*.19*smooth(t,15.,60.),w*k) for x,y,w in points)
    swipe(c,name,path,tangent=-.14,roll=roll,steps=36)
def print_stroke(c,t,mode=0,light=False):
    if t<0:return
    shock=1.-exp(-.42*t)
    tag='oxide' if mode==0 else 'lapis'
    under='lapis' if mode==0 else 'oxide'
    for j in tongues(mode):tongue(c,j,t,not light)
    grains(c,cloud(mode),t)
    pull(c,'straw',(825,SOURCE_Y),((883,569,173),(630,383,253),(535,394,117),(345,223,56)),t,1.,26.)
    pull(c,tag,(811,SOURCE_Y),((910,601,234),(722,419,362),(609,333,268),(384,190,92)),t,0.,27.)
    pull(c,tag,(1145,SOURCE_Y),((1014,628,245),(1190,500,481),(1368,455,506),(1650,191,139)),t,.15,28.,True)
    pull(c,'straw',(1135,SOURCE_Y),((1081,671,157),(1259,590,193),(1440,457,67),(1595,406,135)),t,1.3,36.)
    pull(c,tag,(818,SOURCE_Y),((943,586,213),(725,702,422),(605,765,211),(374,898,169)),t,.9,28.,True)
    pull(c,under,(798,SOURCE_Y),((877,573,183),(699,535,203),(597,591,211),(326,512,70)),t,.5,20.)
    pull(c,under,(1145,SOURCE_Y),((1096,572,144),(1320,679,188),(1446,611,315),(1647,777,92)),t,.9,22.)
    center=snap(t,0.,8.)
    pos=(X,Y+64*(1.-center))
    path=peak(*pos,469+435*pressure(t),28+376*center,-4.)
    swipe(c,under,path,pressure=shock,tangent=-.11)
    if t<18:
        line(c,742.,SOURCE_Y+4,1190.,SOURCE_Y+4,COLOR[under][3],5.,(1.-smooth(t,2.,12.))*shock)
def label_jump(c,t,mode=0,size=HEIGHT,angle=0.):
    v=max(0.,t)
    settle=sin(v*.45)*exp(-.183*v)
    sx=1.+.046*settle
    sy=1.-.11*settle
    y=Y+vertical(t+35,'last')*DOM
    org=HERO.locate(size,X,y)
    base=org[1]
    reveal=Y+110.-238.*ease(t,1.9,6.1)
    args=dict(sx=sx,sy=sy,ang=angle,anchor=(HERO.cx,0.))
    HERO.stamp(c,org,size,DARK,**args)
    if t>1.9:
        c.save()
        clip(c,0.,reveal,W,H)
        HERO.stamp(c,org,size,PAPER if mode==0 else INK,**args)
        c.restore()
def sample(c,f,mode=0,show=True):
    t=f-IMPACT
    print_stroke(c,t,mode)
    label_jump(c,t,mode)
    if show:
        x=1141.+min(50.,t)*5.1
        y=622.-min(44.,t)*24+(.54*min(44.,t)**2)
        arrow(c,Spot(x,y,16.*sin(t*.084),1.43))
if __name__=="__main__":
    gated()
    for i,tag in enumerate(['impact-a','impact-b']):
        b=Board(1410)
        sample(b.c,2056,i)
        b.save('proofs/'+tag+'.jpg')
    print(pulse())
