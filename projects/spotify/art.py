"""Original sleeve paintings for Night Swim. All shapes and lighting are authored locally.

Working units are a 1000 square inside an overscan panorama. The art doubles as
a short moving Canvas concept. All city, still water, architecture and detail
layers can be redrawn independently. No images from the catalog are used.
"""
from common import *
from dataclasses import dataclass

INK=0x071429
CYAN=0x7afff4
GLOW=0xffefb5
@dataclass
class PaintSet:
    sky:tuple
    sun:tuple
    sun_color:tuple
    haze:int
    skyline:tuple
    clouds:tuple
    lights:tuple

POOL=PaintSet(
    (0x12348a,0x467cda,0xfa8295,0xff884e,0xffd495),
    (640,356,124),(0xffffe7,0xffef9c,0xffc059),
    0xff7c3d,(0xfc8b83,0xd66c79,0x965978,0x624677,0x292f57),
    (0xff8394,0xffc39d,0xff9348),(0xffb779,0xffd591,0xff9982,0xec769b)
)
ARENA=PaintSet(
    (0x020e30,0x083b91,0x1d7de0,0x9165cd,0xfa779c),
    (348,292,150),(0xffa777,0xff6945,0xff3621),
    0xff6354,(0xa35ca6,0x664a95,0x302a75,0x0d215f,0x060f31),
    (0x4f4b9b,0x939de3,0x7763bd),(0xff9974,0xffd675,0x65c9fc,0xfb7470,0xffdeb7)
)
B=460; X=-B; W=1920; HGT=1080
def grad(c,y1,y2,cols,stops=None,alpha=1.):
    box(c,X,y1,W,y2-y1,linear((0,y1),(0,y2),cols,stops),alpha)
def aura(c,x,y,r,tint,a=1.,height=None):
    with save(c):
        c.translate(x,y)
        if height:c.scale(1,height/r)
        dot(c,0,0,r,radial(0,0,r,[(tint,1),(tint,.38),(tint,.08),(tint,0)],[0,.25,.6,1]),a)
def stars(c,seed,count,h):
    rng=random.Random(seed)
    u=rng.uniform
    for _ in range(count):
        x=u(X,1460); y=u(0,h); r=.24+u(0,1)**4*1.1
        a=(1-y/h)**.42
        dot(c,x,y,r,0xf7fbff,a)
        if r>1 and a>.7:
            aura(c,x,y,r*6,0xb6ebff,.6)
            line(c,x,y-r*3,x,y+r*3,0xc0e2ff,.8,.42)
def cloud(c,rng,x,y,w,h,tint,op=.7):
    n=21
    h0=h
    pts=[(x,y)]
    for j in range(1,n):
        tx=x+j*w/n; hy=h0*sin(pi*j/n)*(rng.uniform(.4,1)+.23*sin(j))
        pts.append((tx,y-hy))
    pts.append((x+w,y+1))
    for j in range(n-1,0,-1):
        tx=x+j*w/n
        pts.append((tx,y+h0*sin(pi*j/n)*rng.uniform(.05,.4)))
    poly(c,pts,tint,op)
    line(c,x+w*.2,y+h*.09,x+w*.67,y+h*.12,0xffd8ad,h*.12,.3*op)
def bird(c,x,y,s,a):
    with save(c):
        c.translate(x,y); c.scale(s,s); c.rotate(a)
        poly(c,[(-12,-5),(-1,-5,0,-1),(6,-6,16,-3),(7,-4,0,2),(-2,-3,-12,-5)],0x151836)
def sky(c,p,horizon,solar=True):
    rng=random.Random(741)
    u=rng.uniform
    grad(c,0,horizon,p.sky,[0,.36,.63,.79,1] if p==POOL else [0,.45,.75,.9,1])
    if p==ARENA:stars(c,989,840,horizon*.68)
    x,y,r=p.sun
    if solar:
        aura(c,x,y,r*2.7,p.haze,.38)
        dot(c,x,y,r,linear((x,y-r),(x,y+r),p.sun_color))
    if p==POOL:
        if solar:aura(c,x,y+r*.3,r*1.38,0xffffbf,.42)
        for j in range(14):
            cy=y+r*u(-.1,1.08)
            dx=sqrt(max(0.,r*r-(cy-y)**2))
            if dx>1:line(c,x-dx,cy,x+dx,cy,0xffc978,u(.2,2),.46 if solar else 0)
    for i in range(40):
        ax=u(X,1450); ay=u(horizon*.21,horizon*.90); aw=u(42,355)
        cloud(c,rng,ax,ay,aw,u(1,7),rng.choice(p.clouds),u(.17,.55) if p==POOL else u(.08,.26))
    if p==POOL:
        for i in range(6):
            bird(c,341+i*33+u(-17,11),129+i*11+u(-29,21),u(.35,.76),u(-19,15))
        bird(c,853,308,.68,13)
        bird(c,896,300,.4,-20)
    else:
        for ax,ay in [(741,154),(1170,275)]:
            line(c,ax-127,ay+21,ax,ay,linear((ax-127,ay+21),(ax,ay),[(0x93d9ff,0),(0x93d9ff,.84)]),.89)
            dot(c,ax,ay,1.2,0xeafeff)
def skyline(c,p,horizon,layer):
    rng=random.Random(8381+layer*38)
    u=rng.uniform
    plan=[
        (6,21,28,69),(9,35,25,92),(16,44,21,134),(33,68,34,136),(45,108,23,108)
    ][layer]
    x=X-20
    base=p.skyline[layer]
    while x<1460:
        w=u(*plan[:2]); h=u(plan[2],plan[3])
        if rng.random()<.13:h*=1.62
        if p==POOL:
            h*=.34+.68*min(1,abs((x-640)/320))**1.4
        else:h*=1.23
        y=horizon-h; z=u(.14,.41)*w
        k=mix(base,0xffb373 if p==POOL else 0x4d83ea,u(.04,.18) if p==POOL else u(.02,.18))
        if p==ARENA and x<800:y-=u(0,88)*(.8 if layer<3 else .22)
        box(c,x,y,w,horizon-y,k)
        box(c,x+z,y,w-z,horizon-y,base)
        if rng.random()<.37:
            box(c,x+2,y-2,w*.5,4,base)
            box(c,x+w*.16,y-u(2,7),w*.1,5,base)
        if rng.random()<.28:
            k0=u(3,29); ax=x+w*.58
            line(c,ax,y-1,ax,y-k0,base,1.05)
            line(c,ax+2,y-1,ax+2,y-k0*.5,base,.75)
            if p==ARENA and rng.random()<.8:dot(c,ax,y-k0,1.4,0xff4739)
        if layer>=1:
            winw=u(1.1,3.8) if layer<3 else u(1.8,5.1)
            winh=u(.6,2.4) if layer<3 else u(1.2,3.)
            stepx=winw+u(1,4); stepy=winh+u(2,6)
            nwin=int((w-z)/stepx)
            night=(p==ARENA)
            if rng.random()<.7:
                t=y+4
                while t<horizon:
                    if rng.random()<.11:
                        box(c,x+z+1,t,w-z-3,.93,rng.choice(p.lights),u(.18,.55))
                    else:
                        for j in range(nwin):
                            if rng.random()<(.51 if night else .2):
                                box(c,x+z+j*stepx,t,winw,winh,rng.choice(p.lights),u(.36,1 if night else .68))
                    t+=stepy
        x+=w-u(-4,3)
def crane(c,x,y,w,h,k):
    poly(c,[(x,y),(x+8,y),(x+6,y-h),(x+4,y-h)],k)
    poly(c,[(x-w*.25,y-h+18),(x+w*.74,y-h+12),(x+w*.74,y-h+15),(x-w*.25,y-h+23)],k)
    poly(c,[(x-w*.25,y-h+18),(x+4,y-h),(x+w*.58,y-h+12)],k,1,1.14)
    line(c,x+w*.63,y-h+13,x+w*.63,y-h+42,k,.95)
def rail(c,x1,x2,y,h,k,w,step=36):
    for yy in (y,y+h*.31,y+h*.61):
        line(c,x1,yy,x2,yy,k,w)
    x=x1
    while x<x2:
        line(c,x,y,x,y+h,k,w*1.35)
        x+=step
def pool_tower(c,x,y,s=1.):
    with save(c):
        c.translate(x,y); c.scale(s,s)
        # Glazed white concrete and the stair in silhouette.
        poly(c,[(-98,0),(-42,-304),(-17,-317),(17,-316),(46,0)],0x101833)
        poly(c,[(-50,0),(-22,-284),(-4,-310),(17,-310),(14,0)],0x342353)
        poly(c,[(5,0),(12,-314),(30,-301),(35,-226),(25,-89),(53,0)],linear((12,-301),(0,-10),[0xffaf7b,0xdb6468,0x823562]))
        for yy,ln,b,hh in [(-295,182,-96,33),(-187,132,-128,24),(-90,189,-101,26)]:
            poly(c,[(b,yy+12),(ln,yy),(ln,yy+11),(40,yy+33),(-12,yy+65),(-40,yy+43),(b,yy+28)],0x131e3a)
            poly(c,[(8,yy+22),(ln,yy+7),(ln,yy+11),(41,yy+33),(16,yy+51)],0x86335a)
            poly(c,[(b,yy+10),(ln,yy),(ln,yy+7),(10,yy+23),(b,yy+23)],0xffce96)
            poly(c,[(b,yy+10),(ln,yy),(ln,yy+3),(b,yy+14)],0xfff0cd)
            line(c,b,yy+24,4,yy+24,0x802245,1.5)
            rail(c,b+8,ln-59,yy-hh+10,hh-1,0x132344,1.6,31)
            line(c,ln-58,yy-hh+10,ln-58,yy+2,0x172648,1.8)
            line(c,ln-58,yy-hh+9,ln-58,yy+2,0xffc3ad,.77)
            if yy==-295:
                line(c,ln-39,yy+1,ln+14,yy-2,0xf8f5c9,2.5)
                line(c,ln+14,yy-1,ln+17,yy-1,0xffe6c6,1.6)
        for sy,ey,u,v in [(-1,-77,-101,-59),(-96,-176,-65,-105),(-191,-279,-107,-50)]:
            for z in range(16):
                q=z/15.; t=lerp(sy,ey,q)
                line(c,lerp(u,v,q)-12,t,lerp(u,v,q)+12,t,0x041933,2.5)
                line(c,lerp(u,v,q)-12,t-1.6,lerp(u,v,q)+12,t-1.6,0xea9a79,.89)
            poly(c,[(u-12,sy-3),(u-12,sy-28),(v-12,ey-28),(v-12,ey+1)],0x121537,1,2.2)
            line(c,u-12,sy,v-12,ey,0x081b36,4)
        line(c,34,0,17,-112,0xffc28c,1.8)
        line(c,20,-133,19,-180,0xffd7a4,1.2)
        box(c,-115,-12,212,12,0x221b36)
def palm(c,x,y,h,slope,seed,dark=0x0a1634):
    rng=random.Random(seed)
    with save(c):
        c.translate(x,y);c.scale(h/300,h/300); c.rotate(slope)
        poly(c,[(-8,0),(-16,-130,9,-231,0,-299),(6,-299),(16,-232,-3,-122,10,0)],dark)
        c.translate(2,-294)
        for i in range(13):
            side=1 if i%2 else -1
            L=rng.uniform(76,156); j=(i//2)/6
            a=lerp(-1.0,1.0,j)+rng.uniform(-.18,.15)
            with save(c):
                c.scale(side,1); c.rotate(a*43)
                pathp=[(0,0),(L*.38,-L*.43,L*.75,-L*.43,L,-L*.08)]
                poly(c,pathp,dark,1,2.)
                for k in range(20):
                    q=.08+k*.044; f=q*L
                    y0=-L*1.5*q*(1-q)-L*.08*q
                    h0=L*.23*sin(pi*q)**.8
                    poly(c,[(f,y0+3),(f+8,y0-4),(f+h0*.98,y0+h0*.64,f+h0*.61,y0+h0),(f+8,y0+h0*.38)],dark)
                poly(c,[(0,0),(L*.38,-L*.49,L*.75,-L*.47,L,-L*.08),(L*.65,-L*.34,L*.42,-L*.23,0,0)],dark)
def pool(c,back=True):
    horizon=531
    if back:sky(c,POOL,horizon)
    for ix in range(5):skyline(c,POOL,horizon,ix)
    crane(c,872,516,120,128,0x533968)
    # Distant urban haze below the sun.
    aura(c,644,450,438,0xff934e,.72,155)
    box(c,X,514,W,52,0x182446)
    box(c,X,519,W,6,0x914167)
    line(c,X,514,1460,514,0xffa082,2)
    rail(c,X,1460,484,29,0x272644,1.35,48)
    rail(c,X,1460,483,1,0xffaf8a,.8,48)
    for ax in [-321,-34,263,476,896,1265]:
        line(c,ax,505,ax,429,0x182353,2.)
        line(c,ax-14,429,ax+17,429,0x15213f,3.8)
        line(c,ax-12,429.4,ax+14,429.4,0xffdd94,2)
        aura(c,ax,431,26,0xffbe71,.35,18)
    pool_tower(c,195,530,1.16)
    for x,y,h,lean in [(963,538,225,-9),(919,538,171,-19),(1091,538,369,-5),(-156,533,268,16)]:
        palm(c,x,y,h,lean,x)
    box(c,X,531,W,15,0x70315a)
    box(c,X,532,W,3,0xff946d)
    box(c,X,546,W,17,0x091b40)
    box(c,X,550,W,5,0x0e95af)
    box(c,X,557,W,2,0x22e0da)
    for i in range(27):
        x=X+i*85
        box(c,x,530,23,3,0xffdb94)
        box(c,x,535,1,8,0x13183d)
        if i%3==0:
            box(c,x+30,550,22,4,0xbafffb)
            aura(c,x+39,550,64,0x33ffff,.53,24)
    return 563
def block_light(c,x,y,w,k,h=4):
    box(c,x,y-h/2,w,h,k,r=h*.4)
    aura(c,x+w*.5,y,w*1.6,k,.55,h*3)
def arena(c,back=True):
    if back:sky(c,ARENA,675)
    for ix in range(5):skyline(c,ARENA,675,ix)
    aura(c,349,355,222,0xf14355,.4,193)
    # Tall mast and its diagonally braced viewing deck.
    for x,y,s in [(-111,657,1.4),(831,633,1.17),(1312,654,.76)]:
        with save(c):
            c.translate(x,y);c.scale(s,s)
            poly(c,[(-49,0),(3,-227),(9,-227),(42,0),(21,0),(6,-148),(-29,0)],0x06102a)
            poly(c,[(0,-222),(5,-420),(12,-420),(11,-219)],0x171f50)
            poly(c,[(12,-420),(17,-222),(10,-222)],0xb96ea6)
            line(c,9,-413,9,-459,0x113250,1.5)
            line(c,9,-416,9,-467,0xe9a07b,.79)
            oval(c,8,-333,24,6,0x08173a)
            oval(c,8,-336,24,4,0xff7473)
            box(c,-8,-335,33,7,0x15203c)
            oval(c,8,-332,15,2,0xf7fbff)
            for yi in [-468,-420,-398,-356,-287]:
                dot(c,9,yi,1.48,0xff4137);aura(c,9,yi,7,0xff331a,.79)
    # Elliptical arena with a glass concourse and tension ring.
    with save(c):
        c.translate(497,429); c.rotate(-3.2)
        oval(c,0,224,359,54,0x041433)
        poly(c,[(-459,0),(-342,218),(0,278),(342,218),(459,0)],0x040d25)
        rng=random.Random(9338)
        z=range(143)
        def xy(i,q):
            a=pi*(i+1)/144
            return -lerp(467,343,q)*cos(a),202*q+lerp(96,50,q)*sin(a)
        for i in z:
            p0,p1,p2,p3=xy(i,0),xy(i+1,0),xy(i+1,1),xy(i,1)
            k=mix(0x0038a0,0x091c48,abs(sin(.53+i*.034)))
            poly(c,[p0,p1,p2,p3],k,.9)
            x,y=xy(i,.8)
            if i%3:
                poly(c,[xy(i,.78),xy(i+1,.78),xy(i+1,.94),xy(i,.94)],rng.choice([0xff5221,0xff8747,0xff391e]),.94)
                line(c,x+1,y+1,*xy(i,.94),0xffb961,1.2)
            for q in [.12,.4,.6]:
                if rng.random()<.62:
                    poly(c,[xy(i,q),xy(i+1,q),xy(i+1,q+.1),xy(i,q+.1)],rng.choice([0x0076cc,0x27dbff,0x006ce3,0x0e4bce]),rng.uniform(.18,.95))
            line(c,*p0,*p3,0x5ca7dc,.85,.82)
            if i%5==1:line(c,*p0,*p3,0x07142f,3.8)
            if i%5==2:line(c,*p0,*xy(i,.72),0x6adbff,1.5)
        for q,col,w in [(0,0x061630,15),(.07,0x178ec9,2),(.18,0x0ebecb,1),(.48,0x305bba,1.8),(.61,0x071b39,19),(.69,0x0c2343,8),(.72,0xff4b1f,11),(.73,0xffc487,2.4),(.94,0x110f31,8),(.98,0xff5d32,2),(1,0x050c25,4)]:
            poly(c,[xy(i,q) for i in z],col,1,w)
        for i in z[::4]:line(c,*xy(i,.6),*xy(i+3,.6),0x9fe0ff,1.7)
        # Roof skin, radial steel seams, infield and upper rig.
        oval(c,0,0,469,98,0xf1edff)
        oval(c,0,-6,469,98,linear((0,-106),(0,93),[0x0396f4,0x137cf0,0x509cff,0xe4f6ff]))
        for i in range(310):
            a=i*pi/155
            line(c,467*cos(a),-6+97*sin(a),302*cos(a),-27+60*sin(a),0x1833a5 if i%5 else 0x0d368f,1.1 if i%3 else 2.4,.74)
            if i%5==1:
                line(c,462*cos(a),-6+97*sin(a),312*cos(a),-27+60*sin(a),0xbffffd,1.12,.96)
        oval(c,0,-27,309,62,0x0c1335)
        oval(c,0,-23,294,52,linear((0,-79),(0,30),[0x171741,0x14689e,0x7aeaf9]))
        oval(c,0,-27,311,62,0xbffcff,1,2.2)
        for i in range(40):
            a=i*pi/20
            x=451*cos(a); y=-9+96*sin(a)
            if i%3:
                poly(c,[(433*cos(a+.016),-7+96*sin(a+.016)),(x,y-50),(435*cos(a-.02),-8+96*sin(a-.02))],0x173b87,1,1.76)
                line(c,x,y-50,288*cos(a),-26+62*sin(a),0xbbe8ff,.85,.74)
                line(c,x,y-49,x,y-56,0xccf5ff,1)
                dot(c,x,y-55,1.24,0xff7651)
            else:
                dot(c,x,y-2,1.64,0xffffff)
                aura(c,x,y-4,38,0x21c1ff,.7,24)
        for i in range(14):
            a=i*pi/13
            x=424*cos(pi+a); y=-15+97*sin(pi+a)
            if i%4==0 or i in [3,11]:
                line(c,x,y,x,y-68,0x061947,3)
                for k in (-8,0,8):
                    for j in (0,-5):
                        box(c,x+k-3,y+j-68,7,4,0xfffced)
                aura(c,x,y-70,106,0x94d1ff,.6)
                aura(c,x,y-71,65,0xeeffff,.8,24)
                aura(c,x,y-71,156,0x94deff,.52,1.9)
        aura(c,0,-33,453,0x87f5ff,.35,91)
        aura(c,125,203,310,0xff4626,.58,42)
    # Standing on a slightly raised public terrace, level with the quay.
    for ax in range(129,875,22):
        y=634-abs(ax-500)*.055-(ax-500)*.056
        line(c,ax,y-2,ax-14,665,0x080e29,7)
        line(c,ax+3,y-2,ax-11,665,0xff682f,1.8)
    box(c,135,649,721,14,0x0b1638)
    for j in range(4):
        box(c,130-j*4,649+3*j,727+8*j,1,0x9ba5b4,.58)
    box(c,X,659,W,92,0x07112b)
    rail(c,X,1460,651,10,0x031532,1.,23)
    for i in range(68):
        ax=X+i*29
        if i%7 not in (0,1):
            block_light(c,ax,671,21,0xff7350,3)
    box(c,X,687,W,26,0x0e376b)
    box(c,X,698,W,14,0x0b1633)
    for ax in range(-440,1450,110):
        line(c,ax,653,ax,614,0x061122,2.4)
        line(c,ax,614,ax+12,614,0x051038,3.1)
        block_light(c,ax+7,616,8,0xfff7a7,2)
        aura(c,ax+11,620,27,0xffc46a,.43,35)
        box(c,ax+27,683,73,3,0xfc7044)
        box(c,ax+31,685,65,1,0xffdaa2)
    return 710
def pool_foreground(c):
    # The catch of sun on the down-side of two stainless rails.
    for j in [0,1]:
        x=1086-237*j; y=1070-32*j
        with save(c):
            c.translate(x,y)
            p=path([(0,38),(0,-197),(0,-356,-165,-378,-165,-233),(-165,-63)])
            for wid,shade in [(31,0x15162e),(26,linear((-180,-330),(0,-251),[0xffefb5,0xf6a57d,0x785974,0x081b41])),(19,linear((3,-330),(-22,-223),[0x343952,0x092e51,0xef9574,0xffd69a,0x6bb2cb])),(11,linear((-182,-310),(-10,-234),[0x11161d,0x1d3e72,0x142447,0x0b1638]))]:
                c.drawPath(p,ink(shade,1,wid))
            for dx,wid,shade in [(-9,2,0xffffbd),(6,2.1,0x93f6ec),(10,2.1,0xeb966b),(-11,.6,0xff7344)]:
                with save(c):
                    c.translate(dx,-3)
                    c.drawPath(p,ink(shade,.85,wid))
            # The waterline cuts the submerged end.
            box(c,-196,-89,65,56,0x0a8f9b,.15)
            for dx,dy,w in [(-211,-78,91),(-205,-75,45),(-165,-88,26),(-196,-71,62)]:
                line(c,dx,dy,dx+w,dy,0x5dffe8,1.3,.8)
            aura(c,-105,-330,41,0xffb871,.67,33)
            aura(c,-103,-329,45,0xffc583,.83,2)
    poly(c,[(764,1088),(1460,894),(1460,1180)],0x08192a)
    poly(c,[(874,1088),(1460,912),(1460,1180)],0xf2be93)
    poly(c,[(930,1088),(1460,936),(1460,1180)],0xdb866e)
    for x in range(889,1480,62):
        y=1083-(x-880)*.29
        line(c,x,y,x+146,y+62,0x542744,1.6)
def surface_displacement(h,w,u=0.):
    # Combination of travelling crests. More detail and smaller ripples at the far end.
    y,x=np.ogrid[:h,:w]
    q=(y.astype('float32')+.5)/h
    x=x.astype('float32')/w*1920-460
    z=np.log(q+.17)*338
    f=2*pi*u
    v=1.65*np.sin(x*.021+z*.088+f)+.73*np.sin(x*.031-z*.143+f*2)
    v+=.43*np.sin(x*.073+z*.252-f*3)
    v+=.28*np.sin(x*.117-z*.32-f)
    y0=z*.04+np.cos(x*.023+z*.12+v*.54-f*2)
    u0=(np.sin(x*.048+y0+v+f)+np.cos(y0*.86+x*.018-v))*q**.5
    ripple=(np.sin(v*.91+y0*1.35+z*.146)+.6*np.cos(v*.63+z*.029)+v*.52)*(.18+.82*q**.62)
    return ripple,u0
def mirror(skyarr,layer,hz,night,t=0.):
    h,w=layer.shape[:2]
    x=np.arange(w,dtype=np.float32)[None,:]
    dy=np.arange(h,dtype=np.float32)[:,None]
    ripple,wr=surface_displacement(h,w,t)
    sc=w/W
    srcx=x+wr*sc*18
    srcy=hz-dy*(.95 if night else 1.15)+ripple*sc*51
    m=cv.remap(skyarr,srcx,srcy,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    yy=dy/h
    xx=x/sc-B
    # Fresnel reflection of the city. Sunset in the direct reflection of the sun.
    if night:
        lam=np.clip(.76-.26*yy+ripple*.11,.08,.91)
        lam+=.095*np.exp(-yy*20)
    else:
        brown=np.exp(-((xx-645+ripple*52)/(144+44*yy))**2)
        lam=(.58-.44*yy**.37)+brown*.63*np.exp(-yy*1.3)
        lam+=ripple*.092+np.sin(ripple*7)*yy*.036
        lam+=.14*np.exp(-yy*18)
        lam=np.clip(lam,.06,.96)
    for i in range(3):
        layer[:,:,i]=np.clip(m[:,:,i]*lam+layer[:,:,i]*(1.-lam),0,255).astype('uint8')
    return layer
def glints(c,hz,night,rng):
    u=rng.uniform
    for _ in range(2420):
        ax=u(X,1460); ay=hz+(1080-hz)*u(0,1)**1.39
        f=(ay-hz)/(1080-hz)
        l=u(1.6,22)*(f+.32)**.68
        bright=False
        if night:
            if ay<790 and rng.random()<.54:k=rng.choice([0xffc567,0xfb3c1f,0xe2754a])
            else:k=rng.choice([0x45afd6,0xfc6147,0x0168d9,0x1746d1,0x0c2e81,0x0a438c,0x030f31])
        else:
            if abs(ax-643)<152*u(.55,1.2) and .06<f<.78:
                k=rng.choice([0xffac5e,0xffe98a,0xffffa7]);bright=True
            else:k=rng.choice([0x44f0d7,0x83ffde,0x2ffff4,0x155dab,0x135c9a,0x025797])
        h=u(.5,2.8)*(f+.51)
        line(c,ax,ay,ax+l,ay,k,h,u(.25,1. if bright else .66))
        if rng.random()<.25:
            line(c,ax+l*.72,ay+h+2,ax+l*1.33,ay+h+2,k,h*.44,.65)
    for j in range(105):
        ax=u(X,1460); ay=u(hz+24,1051);h=u(1,2.7);w=h*u(1.8,4)
        if not night and abs(ax-640)<190 and ay<832:k=0xffefad
        else:k=0x63ffe4 if not night else 0x3f9cff
        line(c,ax,ay,ax+w,ay,k,h,.95)
        if rng.random()<.31:
            line(c,ax+w/2,ay-h*1.6,ax+w/2,ay+h*1.6,k,h*.38,.87)
            aura(c,ax+w/2,ay,16,k,.72,13)
def mist(c,night):
    if night:
        grad(c,0,135,[(0x03051a,.24),(0x03051a,0)])
        grad(c,845,1080,[(0x000817,0),(0x000817,.47)])
    else:
        grad(c,0,125,[(0x112450,.13),(0x112450,0)])
        grad(c,846,1080,[(0x04223b,0),(0x041726,.36)])
def paper(a,grain=3.1,seed=421):
    rng=np.random.default_rng(seed)
    h,w=a.shape[:2]
    for j in range(0,h,128):
        b=a[j:j+128,:,:3]
        val=rng.standard_normal(b.shape[:2],dtype=np.float32)*grain
        b[:]=np.clip(b.astype('float32')+val[:,:,None],.1,254.95).astype('uint8')
    return a
def make(night=False,w=2880,t=0.):
    s=w/W
    h=round(HGT*s)
    c,a=new_canvas(w,h)
    c.scale(s,s)
    c.translate(B,0)
    hz=(arena if night else pool)(c)
    close=round(hz*s)
    backdrop=a[:close].copy()
    if night:
        grad(c,hz,1080,[0x15134f,0x0044ab,0x001d46])
    else:
        grad(c,hz,1080,[0x0c69a4,0x17efe1,0x0ea0b8,0x153768],[0,.31,.65,1])
    mirror(backdrop,a[close:],close,night,t)
    glints(c,hz,night,random.Random(1389))
    if not night:pool_foreground(c)
    mist(c,night)
    paper(a)
    return a
def draw(w=2880,save=True):
    ims=[]
    for i,n in enumerate(['pool','arena']):
        guard.budget(H)
        a=make(bool(i),w)
        if save:write(f'media/{n}_wide.jpg',a,99)
        b=round(B*w/W);h=round(w*1000/W)
        q=a[:h,b:b+h]
        if save:write(f'media/{n}.png',q)
        ims.append(cv.resize(q,(720,720),interpolation=cv.INTER_AREA))
    write('review/sleeves.jpg',np.hstack(ims),97)
if __name__=='__main__':
    draw(int(sys.argv[1]) if len(sys.argv)>1 else 3144)
