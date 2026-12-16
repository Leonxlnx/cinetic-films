"""Lightroom desktop icon geometry, traced at publication scale."""
from device import *
from ink import rr,disk,paint,rect,line,xf,path,sk
GREY=0x8c8c8c
DARK=0x2d2d2d
def plus(c,x,y,size,stroke,i,horiz=False):
    a=size*.5
    rr(c,x-a,y-stroke*.5,size,stroke,.24,i)
    if not horiz:rr(c,x-stroke*.5,y-a,stroke,size,.24,i)
def eye(c,x,y,i=0xa7a7a7):
    xf(c,x,y,1.)
    path(c,[(-6.9,.05),(-3.64,-5.78,3.54,-6.41,7.23,0.),(3.05,6.12,-4.24,5.75,-6.9,.05)],1.,i)
    disk(c,0.,0.,3.1,i)
    disk(c,.7,-.93,1.42,DARK)
    c.restore()
def invert(c,x,y,i=0xababab):
    xf(c,x,y,1.)
    # Boundary bisects the exterior and interior shapes diametrically.
    rr(c,-9.,-8.,18.,16.,.2,i,1.,1.4)
    disk(c,0.,0.,5.73,i)
    s=path(c,[(-9.,8.),(9.,-8.),(9.,8.)],i=i,closed=True)
    c.clipPath(s,doAntiAlias=True)
    disk(c,0.,0.,5.73,0x242424)
    c.restore()
def bubble(c,x,y,i=GREY):
    xf(c,x,y,1.)
    rr(c,-6,-5.1,12,9.76,1.1,i)
    path(c,[(-4.,3.),(-4.,7.),(.58,3.)],i=i,closed=True)
    for dx in [-3.1,.0,3.1]:disk(c,dx,-.3,.83,0x242424)
    c.restore()
def toggles(c,selected=False):
    xf(c,805.5,95.3,1.)
    rr(c,-42.,-52.,84.,237.,3.8,DARK)
    rr(c,-42.,-52.,84.,237.,3.8,0x151515,1.,1.)
    eye(c,10.,-40.43)
    path(c,[(32.,-44.32),(27.45,-39.62),(32.,-34.92)],2.,GREY)
    line(c,28.2,-39.62,40.,-39.62,1.9,GREY)
    rr(c,-42.,-30.6,84.,1.,0,0x222222)
    disk(c,0.,0.,20.2,0x398ff1)
    plus(c,0.,0.,11.9,1.99,0xfefefe)
    rr(c,-34.9,28.1,70.,121.9,4.7,0x171717)
    for side in (-1,1):
        disk(c,side*15.51,131.55,11.44,GREY,1.,1.)
        plus(c,side*15.51,131.55,11.7,1.57,0xa7a7a7,horiz=side>0)
    rr(c,-30.6,162.37,24.26,12.7,6.35,0x338bee if selected else 0x585858)
    disk(c,-12.7 if selected else -24.24,168.72,6.2,0xededed if selected else 0xcacaca)
    if not selected:disk(c,-24.24,168.72,4.51,0x292929)
    rr(c,16.76,160.8,15.2,13.43,.2,0x777777)
    disk(c,24.36,167.52,4.36,0xff1a00 if selected else 0x252525)
    path(c,[(32.,178.),(35.,175.),(35.,178.)],i=0xb9b9b9,closed=True)
    c.restore()
def dock(c):
    rr(c,1146.,42.,54.,733.,0.,DARK)
    rr(c,1145.,42.,1.23,733.,0.,0x181818)
    xf(c,1173.,70.,1.)
    disk(c,-2.16,1.38,6.4,GREY)
    disk(c,2.1,-2.53,6.06,DARK,.58)
    disk(c,2.1,-2.53,6.13,GREY,1.,1.)
    for j in range(3):
        y=44.5+j*6.37
        x=(-4.25,4.31,-.7)[j]
        rr(c,-9.,y-1.,18.,2.,.37,GREY)
        disk(c,x,y,3.21,GREY);disk(c,x,y,1.53,DARK)
    for y in (83,251):rr(c,-17.,y,34.,.89,0.,0x444444)
    for a in range(2):
        xf(c,0.,116.,1.,a*180.)
        path(c,[(-4.65,-7.42),(-4.65,4.5),(7.7,4.5)],1.9,GREY)
        path(c,[(2.53,-10.),(8.09,-9.6,8.17,-4.64)],1.32,GREY)
        path(c,[(.88,-9.76),(4.36,-7.67),(4.36,-12.01)],i=GREY,closed=True)
        line(c,-7.9,-4.5,-4.5,-4.5,1.6,GREY)
        c.restore()
    path(c,[(-9.,172.),(3.,157.1),(10.2,164.4),(-2.2,176.8),(-5.3,176.8)],1.1,GREY,closed=True)
    path(c,[(-5.5,167.),(3.,157.1),(10.2,164.4),(1.6,173.7)],i=GREY,closed=True)
    line(c,-5.,176.8,10.3,176.8,1.,GREY)
    rr(c,-17.,201.,34.,34.,1.9,0x414141)
    mask_icon(c,.0,218.)
    path(c,[(10.,231.),(13.5,227.5),(13.5,231.)],i=0xfefefe,closed=True)
    path(c,[(23.,218.),(27.,214.),(27.,222.)],i=0xfefefe,closed=True)
    disk(c,.0,284.,9.2,GREY,1.,1.5)
    rr(c,-11.,283.95,5.,6.,0.,DARK)
    path(c,[(-11.8,282.),(-9.2,285.),(-6.5,282.)],i=GREY,closed=True)
    path(c,[(.0,277.6),(.0,284.),(3.,287.)],1.9,GREY)
    for x in (-7.,.0,7.):disk(c,x,331.,1.74,GREY)
    bubble(c,.0,691.)
    c.restore()
def mask_icon(c,x,y,i=0xffffff):
    for j in range(32):
        a=j*2.*pi/32.
        disk(c,x+10.*cos(a),y+10.*sin(a),.73,i)
    for v in range(-4,5):
        for u in range(-4,5):
            if v*v+u*u<18:disk(c,x+u*2.02,y+v*2.02,.52,i)
def top(c,label):
    rr(c,0.,0.,1200.,42.,0.,DARK)
    rr(c,0.,41.5,1200.,1.45,0.,0x151515)
    rr(c,46.,3.,707.,34.,2.,0x222222)
    rr(c,46.,3.,707.,34.,2.,0x444444,1.,1.)
    disk(c,297.6,18.48,5.53,GREY,1.,1.57)
    line(c,301.76,22.64,307.41,28.27,2.7,GREY)
    label(c,'Search All Photos',316.,19.46,14.,GREY)
    path(c,[(766.,13.75),(781.12,13.75),(775.38,20.06),(775.38,25.86),(772.,27.72),(772.,20.06)],i=GREY,closed=True)
    xf(c,1032.34,18.7,1.)
    disk(c,0.,8.08,2.01,GREY)
    path(c,[(-7.09,6.6),(-5.,3.39),(-5.,-.73),(-5.,-6.,5.,-6.,5.,-.73),(5.,3.39),(7.09,6.6)],i=GREY,closed=True)
    disk(c,.0,-6.14,1.19,GREY)
    c.restore()
    path(c,[(1070.5,14.7),(1067.9,14.7),(1067.9,27.1),(1084.7,27.1),(1084.7,14.7),(1082.1,14.7)],2.,GREY)
    line(c,1076.4,9.,1076.4,19.,1.92,GREY)
    path(c,[(1072.6,12.5),(1076.4,8.5),(1080.2,12.5)],1.85,GREY)
    disk(c,1121.,19.1,8.69,GREY,1.,1.53)
    label(c,'?',1121.,19.1,14.31,GREY,'semi',.5)
    disk(c,1162.,20.7,5.5,GREY);disk(c,1168.6,16.5,6.6,GREY);disk(c,1173.9,21.03,5.3,GREY)
    rr(c,1162.,20.7,11.9,5.5,0.,GREY)
