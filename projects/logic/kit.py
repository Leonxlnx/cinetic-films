"""Three percussion modules. The barrel, skins, fasteners, sticks and stand
are independent components projected about the mounting axis.
"""
from instrument import *
SCARLET=0xff4d38
ICE=0xc6d4ff
def sidewall(c,cx,cy,r,k,h,i,outline=0.,shadow=None):
    # A conic section connects the two end caps. Draw the visible half only.
    h=max(.02,h);ry=r*k
    vals=[(cx-r,cy),(cx-r,cy+h),(cx-r,cy+h+.552*ry,cx-.552*r,cy+h+ry,cx,cy+h+ry),(cx+.552*r,cy+h+ry,cx+r,cy+h+.552*ry,cx+r,cy+h),(cx+r,cy)]
    q=path(c,vals,0,i)
    if shadow:
        c.save();c.clipPath(q)
        rr(c,cx+.49*r,cy-5,r,ry+h+7,0,shadow,.65)
        rr(c,cx-.78*r,cy-5,.12*r,ry+h+7,0,IVORY,.26)
        rr(c,cx-.63*r,cy-5,.03*r,ry+h+7,0,IVORY,.4)
        c.restore()
    if outline:path(c,vals,outline,INK)
    oval(c,cx,cy,r,ry,i)
    if outline:oval(c,cx,cy,r,ry,INK,1.,outline)
def rim(c,r,k,cy,h,tint=ICE):
    sidewall(c,0,cy,r,k,h,tint,3.8,INK)
    p=[(-r,cy+4),(-r,cy+4+.552*r*k,-r*.552,cy+4+r*k,0,cy+4+r*k),
       (r*.552,cy+4+r*k,r,cy+4+.552*r*k,r,cy+4)]
    path(c,p,1.8,IVORY,.75)
def barrel(c,r=154,k=.51,h=94,body=SCARLET,rimcol=ICE):
    rim(c,r+7,k,h,14,rimcol)
    sidewall(c,0,5,r,k,h-3,body,3.5,shade(body,INK,.48))
    # Tension hardware follows the changing visible ellipse.
    for j in range(6):
        a=(j+.5)*pi/6
        x=cos(a)*(r+2);y=sin(a)*k*r
        w=8+14*sin(a)
        rr(c,x-w/2-4,y+11,w+8,h-12,5,INK,.27)
        rr(c,x-w/2,y+5,w,h-6,5,INK)
        rr(c,x-w/2+3.1,y+7,w-7.4,h-10,2.1,rimcol)
        line(c,x-w*.1,y+9,x-w*.1,y+h-5,2.2,IVORY)
        rr(c,x-w*.6,y+h*.33,w*1.14,h*.43,3,INK)
        rr(c,x-w*.6+3,y+h*.33+3,w*.92,h*.43-7,1.6,rimcol)
        line(c,x+w*.16,y+h*.36,x+w*.16,y+h*.68,w*.23,shade(rimcol,INK,.44))
        # Apertures between the lugs.
        if j in (1,3):
            px=cos((j+1)*pi/6)*(r-.2);py=sin((j+1)*pi/6)*k*r+h*.54
            disc(c,px,py,6.9,INK)
            disc(c,px,py,3.8,rimcol)
            disc(c,px,py,2.4,INK)
    rim(c,r+7,k,0,14,rimcol)
    oval(c,0,.4,r-7,(r-7)*k,INK)
    oval(c,0,-.8,r-11,(r-11)*k,IVORY)
    for j in range(12):
        a=(j+.5)*pi/6
        x=cos(a)*r;y=sin(a)*k*r
        oval(c,x,y,4.7,5*k,INK)
        line(c,x-1.6,y-1,x+1.6,y+1,1.3,IVORY)
def tension(c,x,y,sz,impact,fg=RED):
    for k in range(2):
        at=impact-k*2.7
        if at<0 or at>=15:continue
        p=lift(at,0,15,2.7)
        rad=(.22+.61*p)*sz
        disc(c,x,y,rad,fg,(1.-p)**.68,3.2)
def strike_marks(c,x,y,times,r,col=IVORY):
    for theta,d in times:
        if not 0<=d<12:continue
        f=lift(d,0,12,2.6)
        k=r*(1.+.38*f)
        v=r*.22*(1.-f)
        loc(c,x,y,1.,theta)
        line(c,k,0,k+v+1,0,5.5,col,1.-f)
        c.restore()
def kick(c,t,hit,wear=1.,inkcol=INK,screen=False):
    dt=t-hit
    v=exp(-max(0.,dt)*.175)*sin(max(0.,dt)*.95) if dt>=0 else 0.
    k=.945
    loc(c,0,0)
    # Anchored feet contact the lower plane. The shell moves only about this joint.
    for sign in (-1,1):
        loc(c,119*sign,81,sign,zy=1.)
        line(c,0,0,27,73,14,INK)
        line(c,0,0,27,73,7,LILAC)
        rr(c,11,63,38,19,6,INK)
        rr(c,15,65,21,4,2,COOL)
        c.restore()
    loc(c,-16,-6+v*1.7,1.+v*.024,-84+v*.9)
    barrel(c,153,k,51,BLUE,RED)
    loc(c,0,0,1,0,k)
    disc(c,0,0,128.8,INK,1,2.8)
    disc(c,0,0,121,RED,1,1.6)
    if wear>0:
        disc(c,0,0,97,BLUSH,.46*wear)
        for j in range(8):
            a=tau*j/8
            loc(c,114*cos(a),114*sin(a),1,45*j)
            line(c,-1,0,4.1,0,3.6,INK)
            c.restore()
        loc(c,0,0,.93,84)
        stamp(c,0,-48,1.,BLUE,shade(IVORY,BLUSH,.46))
        c.restore()
    tension(c,0,5,137,dt,RED)
    c.restore();c.restore()
    # Foreshortened pedal with an off-axis spring.
    d=abs(t-hit)
    flight=1.-sat(d/(7 if t<hit else 12))
    travel=1-(1.-flight)**1.45 if t>=hit else flight**2.7
    a=1.-travel
    bx=-18-59*a
    by=4+64*a
    shadow=(1-.6*travel)*.26+.2
    line(c,-4,150,bx+19*a,by-4,9,INK,shadow)
    disc(c,bx+31*a,by+9,24,INK,shadow)
    line(c,-9,151,bx,by,11,INK)
    line(c,-9,150,bx,by,4.9,ICE)
    disc(c,bx,by,23.5,INK)
    disc(c,bx+2,by-1,18,0x353544)
    arc(c,bx+2,by-1,15,200,67,3.8,IVORY,.71)
    rr(c,-28,133,41,26,4,INK)
    rr(c,-23,136,30,17,4,LILAC)
    disc(c,-9,144,6.5,INK)
    path(c,[(-28,151),(11,151),(30,176),(-54,176)],0,INK,1,True)
    path(c,[(-23,155),(5,155),(17,171),(-43,171)],0,LILAC,1,True)
    line(c,-16,160,1,160,2.7,INK)
    line(c,-22,166,6,166,2.7,INK)
    if abs(dt)<13: strike_marks(c,0,0,[(i,dt-1+j%2)for j,i in enumerate((201,212,220,302,312))],179,IVORY if screen else RED)
    c.restore()
def stick(c,x,y,deg,dist=152.,col=BLUSH,a=1.):
    loc(c,x,y,1.,deg)
    path(c,[(1,-2),(17,-2.8),(dist*.47,-7.2),(dist,-8),(dist+8,-7,dist+8,7,dist,8),(dist*.47,7.2),(17,2.8),(1,2)],0,col,a,True)
    path(c,[(1,-2),(17,-2.8),(dist*.47,-7.2),(dist,-8),(dist+8,-7,dist+8,7,dist,8),(dist*.47,7.2),(17,2.8),(1,2)],3.3,INK,a,True)
    line(c,dist*.6,-3.3,dist-2.7,-3.5,1.9,IVORY,.84*a)
    oval(c,3,0,10,5.3,col,a)
    oval(c,3,0,10,5.3,INK,a,3)
    c.restore()
def snare(c,t,hit,wear=1.,inkcol=INK,screen=False):
    dt=t-hit
    v=exp(-max(0.,dt)*.23)*sin(max(0.,dt)*1.1)if dt>=0 else 0.
    loc(c,4,-42+v*6,1,-7+v*2.)
    k=.50+v*.023
    barrel(c,153,k,94,RED,LILAC)
    loc(c,0,0,1,0,k)
    disc(c,0,0,133,INK,1.,1.4)
    disc(c,0,0,127.5,RED,.84,1.9)
    tension(c,-6,9,144,dt,BLUE)
    for ang in (60,120,240,300):
        loc(c,0,0,1,ang)
        line(c,118,-11,118,11,2,INK)
        c.restore()
    c.restore()
    release=u(dt,0,13)
    for j,d in enumerate((-1,1)):
        k=abs(t-hit-(0 if j==0 else .7))
        z=sat(k/(7.25 if t<hit else 15.))
        if dt>=0:z=lift(z,0,1,3.4)
        main=j==0 or (int(hit)%3==0)
        if not main:z=.68+.28*z
        tipx=20*d+z*24*d
        tipy=6-z*(67.+21*j)
        c.save();c.clipPath(sk.Path().addOval(rect(-139,-70,278,139)))
        line(c,tipx,8,186*d,-13,9,INK,.13+.14*(1.-z))
        c.restore()
        loc(c,tipx,tipy,d,0,1)
        stick(c,0,0,-49+31*z,173,RED if j==0 else BLUSH)
        c.restore()
    strike_marks(c,-25,0,[(a,dt)for a in (-105,-92,-77)],39,BLUE)
    c.restore()
def hat_top(c,cx,cy,angle,top=True):
    loc(c,cx,cy,1,angle,1 if top else -1)
    oval(c,0,0,167,42,INK)
    oval(c,0,-4,167,42,BLUSH)
    oval(c,0,-4,167,42,INK,1,3.7)
    path(c,[(-167,-4),(-163,-18,-86,-20,-54,-35),(-19,-77,23,-77,54,-35),(106,-18,156,-18,167,-4),(141,38,-141,38,-167,-4)],0,0xff998c)
    path(c,[(-167,-4),(-163,-18,-86,-20,-54,-35),(-19,-77,23,-77,54,-35),(106,-18,156,-18,167,-4)],3.5,INK)
    for j in range(6):
        r=58+j*18
        y=-25+j*4
        path(c,[(-r,y),(-r,y+r*.25,r,y+r*.25,r,y)],1.25,INK,.72)
    path(c,[(-110,25),(-76,-19),(-24,-47),(-45,34)],0,IVORY,.66)
    path(c,[(46,-31),(124,20),(90,30)],0,INK,.34)
    c.restore()
def hats(c,t,hit,wear=1.,inkcol=INK,screen=False):
    dt=t-hit
    v=exp(-max(0.,dt)*.19)*sin(max(0.,dt)*1.26)if dt>=0 else 0.
    close=1.-sat(abs(dt)/(7. if dt<0 else 11.))
    close=close**1.5
    k=1.-close
    line(c,0,-148,0,139,14,INK)
    line(c,0,-149,0,132,7,ICE)
    rr(c,-14,76,28,57,6,INK)
    rr(c,-9,85,16,30,2,BLUE)
    path(c,[(-18,137),(-68,162),(68,162),(18,137)],0,INK)
    for x in [-15,15]:line(c,0,117,x*4,160,6,INK)
    hat_top(c,0,29,6-v*2,False)
    hat_top(c,0,18-78*k,6+5*k+v*4.,True)
    line(c,0,-137,0,-47-78*k,11,INK)
    line(c,0,-137,0,-47-78*k,4,ICE)
    rr(c,-15,-65-78*k,30,22,6,INK)
    rr(c,-10,-61-78*k,20,7,2,LILAC)
    strike_marks(c,0,-30,[(a,dt-j)for j,a in enumerate((185,192,218,341,350,357))],162,IVORY if screen else BLUE)
def next_hit(t,name):
    hits=[f for f,n in DRUM_EVENTS if n==name]
    return min(hits,key=lambda h:abs(t-h))
def phase8(f):
    b=5 if f<when(7) else 7
    return sat((f-when(b))/(when(b+2)-when(b)))
def event8(f):
    return round(phase8(f)*16)/16
def stave(c,t,op=1.):
    x=318;w=1284;y=855
    if op<.005:return
    alpha=op
    line(c,x,y,x+w,y,1.8,IVORY,.25*alpha)
    for j in range(9):
        xx=x+j*w/8
        line(c,xx,y-10,xx,y+10,1.7,IVORY,.45*alpha)
    for f,n in DRUM_EVENTS:
        if f<=t:
            pos=event8(f)
            r=14 if n=='Kick' else 11
            xx=x+pos*w
            if n=='Hat':disc(c,xx,y-28,6.5,BLUSH,op)
            else:disc(c,xx,y,r,BLUE if n=='Kick' else RED,op)
    # An eighth-note guide. No animated cursor or detached transport travels over it.
    pos=phase8(t)
    disc(c,x+w*pos,y,6,IVORY,op)
    chips(c,'2 bars',960,929,25,IVORY,490,op)
def audition(c,t):
    c.clear(ink(INK))
    menu(c,t,1,1,INK,IVORY,RED)
    copy(c,'Street kit',960,261,48,IVORY)
    for j,(fn,n)in enumerate(zip([kick,snare,hats],['Kick','Snare','Hat'])):
        x=484+476*j
        loc(c,x,492,.91)
        fn(c,t,next_hit(t,n),screen=True)
        c.restore()
        chips(c,n,x,739,34,IVORY,490)
    stave(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:audition(c,f),'kit.png')
