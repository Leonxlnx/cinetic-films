"""Ink portrait and wind-driven silk on the cyclist's collar."""
from rider import *
def cloth(c,t,p,depth,alt):
    # A pinned edge and two retarded waves. The free ends carry different loads.
    angle=phase(t)
    speed=u(t,1653,1708)
    width=74 if not depth else 51
    length=(612 if not depth else 402)*(1-.18*(1-speed))
    base=14*sin(t*.097)
    wave=1.38+depth*.23
    def sample(f,v):
        x=-length*f+9*sin(2*angle)*f*f
        d=t/60.
        g=sin(tau*wave*f-d*9.2+depth*.91)
        h=sin(tau*.68*f-d*6.6-1.6*depth)
        k=sin(tau*2.7*f-d*12.1+depth*.21)
        wobble=(g*31.+h*22.+k*5.)*sqrt(f)*(.57+.43*speed)
        y=wobble+base*f*f+(-118+depth*54)*f+f*f*84*(1-speed)+depth*10
        thick=width*(.72+.35*f+.10*g)
        return x+v*6*f,y+v*.5*thick
    points=[sample(k/36.,-1)for k in range(37)]
    points+=[sample(.943,-.06)]
    points+=[sample(k/36.,1)for k in range(36,-1,-1)]
    main=(0xd26365,SCARF)if not alt else (INDIGO,PIPER)
    q=path(c,points,0,main[1-depth],close=True)
    c.save();c.clipPath(q)
    path(c,[sample(k/36.,.89)for k in range(37)],12.,0x9b3346 if not alt else INDIGO,.69)
    path(c,[sample(k/36.,-.86)for k in range(37)],6.2,IVORY,.67)
    for k,color,breadth in [(.12,IVORY,.023),(.70,JACKET if not alt else BLUE,.083),
                            (.82,IVORY,.018),(.865,IVORY,.011)]:
        path(c,[sample(k,-1.16),sample(k+breadth,-1.16),sample(k+breadth,1.16),sample(k,1.16)],0,color)
    c.restore()
    path(c,points,4.7,INK,close=True)
def tail(c,t,p,alt=False):
    loc(c,*p.neck)
    cloth(c,t,p,1,alt)
    cloth(c,t,p,0,alt)
    c.restore()
def scarf(c,t,p,alt=False):
    loc(c,*p.neck,1.,p.look*.5)
    main=SCARF if not alt else PIPER
    shadow=0xb24152 if not alt else INDIGO
    # The collar wraps behind the jaw at the exact pinned end of the cloth.
    fabric=[(-82,-45),(-25,-65,104,19,130,67),(133,85,110,110,91,105),
            (85,87,28,44,-59,47),(-94,42,-101,-31,-82,-45)]
    path(c,fabric,0,main,close=True)
    path(c,fabric,4.8,INK,close=True)
    path(c,[(-72,18),(11,-1,88,48,119,90),(102,111,94,105,90,98),(33,49,-2,50,-73,39)],0,shadow)
    path(c,[(-29,-25),(26,-15,93,26,118,63)],5.4,IVORY,.85)
    path(c,[(-64,16),(-20,25,57,15,88,52)],3.8,shadow)
    knot=[(-22,-33),(-55,-27,-83,-15,-90,26),(-85,45,-49,48,-27,34),(-12,10,-7,-13,-22,-33)]
    path(c,knot,0,main,close=True)
    path(c,knot,4.6,INK,close=True)
    line(c,-68,11,-48,19,5.4,IVORY)
    c.restore()
def helmet(c,t,p,alt):
    shell=PIPER if not alt else IVORY
    shade0=0x2036b9 if not alt else 0xc3b7a8
    sheen=0x7493ff if not alt else BONE
    edge=INK
    # A short, fixed sun visor projects over the rider's eyes.
    path(c,[(60,-83),(141,-80,158,-50,134,-49),(99,-45,72,-42,55,-41)],0,INK)
    path(c,[(60,-83),(135,-79,153,-58,134,-56),(100,-57,72,-54,55,-49)],0,SKYLINE if not alt else RED)
    shellform=[(-144,-23),(-147,-98,-95,-157,-20,-158),(36,-163,88,-131,118,-75),
               (123,-64,118,-57,108,-56),(24,-53,-33,-20,-80,6),
               (-117,24,-142,4,-144,-23)]
    q=path(c,shellform,0,shell,close=True)
    c.save();c.clipPath(q)
    path(c,[(-145,-86),(-144,-38,-116,-35,-42,-59),(41,-85,80,-82,124,-68),(124,-22,69,15,-97,33),(-174,42)],0,shade0)
    # Contrasting stripe follows the crown's curvature.
    path(c,[(-77,-178),(-13,-161,22,-127,42,-50),(87,-45),(56,-133,-4,-179,-45,-183)],0,BLUSH if not alt else RED)
    path(c,[(-50,-170),(1,-157,48,-112,61,-54)],5.3,IVORY)
    path(c,[(-127,-62),(-107,-125,-61,-146,-31,-146)],6.3,sheen)
    path(c,[(-144,-16),(-95,3,-60,-46,101,-59)],12,INK)
    for x,y,z in [(-104,-80,-29),(-72,-102,-18),(-34,-119,-7)]:
        loc(c,x,y,1.,z)
        rr(c,-15,-6,32,12,6,INK)
        line(c,-10,0,4,0,2.1,shade0)
        c.restore()
    c.restore()
    path(c,shellform,5.,edge,close=True)
    bolts(c,-77,-32,10.8,.4,STEEL,INK,SKYLINE)
    loc(c,-16,-72,.48,-15)
    stamp(c,0,0,1.09,IVORY if not alt else BLUE,shell)
    c.restore()
def hair(c,t,p,alt):
    base=INK
    # A short cloud of curls held above the scarf.
    for i,(x,y,r) in enumerate([(-101,27,42),(-146,8,47),(-176,16,39),(-203,1,30),(-171,-23,41),
                                (-119,-9,73),(-125,34,41),(-96,69,34),(-67,66,34)]):
        dy=4.5*sin(t*.127+i)*u(-x,93,175)
        disc(c,x,y+dy,r,base)
        if i in (0,1,2,4):arc(c,x,y+dy,r*.83,151,82,3.8,0x394369)
    for x,y,r in [(-135,10,37),(-208,2,35),(-171,25,36)]:
        arc(c,x,y,r,13+t*.14,164,5.6,base)
    path(c,[(-190,4),(-224,2,-226,-37,-202,-40),(-184,-44,-183,-25,-197,-24)],4.6,INK)
def blink(t):
    return max((1.-smooth_lid(abs(t-f)) for f in (1722,1938,2168,2271,2380)),default=0.)
def smooth_lid(dt):return soft(dt,1.,5.2)
def gaze(t,p):
    # The head lifts into the horn. The eye independently reacquires the
    # road in front of the bicycle as the arcade comes into view.
    look=fade(t,1974,2001,2150,2185)
    aim=1.5+1.6*soft(t,2072,2126)
    turn=between(atan2(-.4,8.),radians(aim+5.-p.look),look)
    return polar(8.01,turn)
def face(c,t,p,alt=False):
    loc(c,*p.head,1.,p.look)
    hair(c,t,p,alt)
    throat=[(-79,39),(-5,49),(9,84),(-39,135),(-52,175),(-160,113),(-118,85)]
    path(c,throat,0,SKIN,close=True)
    path(c,throat,4.8,INK,close=True)
    path(c,[(-97,60),(-32,26),(8,76),(-65,125,-85,109,-97,60)],0,CLOVE)
    # Profile, brow ridge, lips and ear are drawn independently of the helmet.
    outside=[(-79,-75),(-10,-142,82,-106,90,-55),(92,-32,79,-25,93,-5),
             (104,10,122,16,113,25),(108,31,96,32,88,37),
             (96,46,99,51,87,56),(93,61,89,67,81,69),
             (82,84,71,99,55,99),(12,99,-18,80,-36,62),
             (-71,41,-88,-36,-79,-75)]
    path(c,outside,0,SKIN,close=True)
    path(c,outside,4.7,INK,close=True)
    path(c,[(-75,-72),(49,-122,85,-86,88,-51),(-36,-21),(-29,11),(-48,11)],0,CLOVE)
    path(c,[(85,-25),(90,-3,100,6,109,17),(108,24,94,26,86,26)],0,TAN)
    line(c,91,30,82,33,3.,CLOVE)
    cheek=[(2,27),(20,13,39,12,53,25),(49,57,13,59,2,27)]
    path(c,cheek,0,0xe06b4a)
    for x,y in [(15,27),(24,31),(31,25)]:disc(c,x,y,2.5,DARKSKIN,.87)
    # A tiny expression change on the long horn note.
    joy=fade(t,1890,1952,2081,2133)+fade(t,2181,2221,2294,2326)
    smile=[(48,38-6*joy),(60,46-2*joy,75,47,91,47),(86,65,58,66,48,38-6*joy)]
    path(c,smile,0,INK)
    path(c,[(53,43-6*joy),(64,49,77,50,87,49),(82,55,64,59,53,43-6*joy)],0,IVORY)
    line(c,68,67,78,67,3.3,DARKSKIN)
    # Near eye, looking toward the road.
    path(c,[(34,-27-8*joy),(50,-36-9*joy,66,-37,74,-32)],6.4,INK)
    shut=blink(t)
    loc(c,58,-6,1.,-5.,max(.046,1.-shut))
    lid=path(c,[(-18,1),(-7,-12,5,-12,17,-4),(18,9,-3,13,-18,1)],0,IVORY)
    ix,iy=gaze(t,p)
    c.save();c.clipPath(lid,doAntiAlias=True)
    disc(c,ix,iy,8.35,INK)
    disc(c,ix+1.,iy-3.6,2.75,IVORY)
    c.restore();c.restore()
    path(c,[(39,-5),(48,-20+19*shut,65,-20+18*shut,77,-11+6*shut)],4.8,INK)
    # A secure chin strap follows the jaw to the rear buckle.
    path(c,[(-90,-15),(-39,19),(11,83),(31,88)],12,INK)
    path(c,[(-112,3),(-78,47),(-18,59)],10,INK)
    loc(c,-13,55,.8,49)
    rr(c,-15,-10,30,20,5,INK)
    rr(c,-10,-6,20,12,3,IVORY)
    c.restore()
    oval(c,-49,15,26,29,INK)
    oval(c,-47,16,24,26,SKIN)
    path(c,[(-60,14),(-56,0,-36,1,-37,18),(-46,14,-53,18,-47,28)],4.,CLOVE)
    disc(c,-47,39,11,INK)
    disc(c,-47,39,7.8,IVORY)
    helmet(c,t,p,alt)
    c.restore()
