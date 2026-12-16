"""The prototype becomes a rally. Type holds the baseline. A cursor volleys back."""
from common import *
from controls import Cam,cursor,select,curve_path
from poster import badge,shade
from volley import volley,spin,WIPE

def lettering(c,s,x,y,w,h,ink,b,start,contact,shear=.09):
    widths={'GAME':(.248,.231,.314,.207),'SET':(.332,.327,.341),'MATCH':(.277,.197,.169,.179,.178)}[s]
    ax=x
    for j,(ch,f) in enumerate(zip(s,widths)):
        d=arrival(b,start+j*.091,start+j*.091+1.15)
        j0=j if s=='SET' else len(s)-1-j
        compress=.166*pulse(b,contact+.059*j0,.145)-.035*pulse(b,contact+.23+.041*j0,.199)
        rise=h*d*(1-compress)
        sw=w*f-17
        stamp(c,ch,ax,y+h-rise,sw,rise,ink,-.016,shear)
        ax+=w*f

def graphic(c,b):
    # One continuous three-tier print. The travelling camera follows the ball.
    rr(c,0,0,1920,3240,i=COURT)
    for j,(color1,color2) in enumerate([(0x2A65FC,0x151AC2),(0xFF744B,0xE63519),(0x1B56FF,0x0925C3)]):
        y=j*1080
        gradient(c,0,y,1920,1080,[color1,color2],(283,y-50),(1129,y+1210))
    line(c,1517,0,1517,1080,26,CHALK)
    line(c,394,1080,394,2160,26,CHALK)
    line(c,1585,2160,1585,3240,26,CHALK)
    for y in (1080,2160):line(c,0,y,1920,y,26,CHALK)
    lettering(c,'GAME',71,108,1159,834,CHALK,b,55.25,58.03)
    lettering(c,'SET',693,1193,1101,843,CHALK,b,58.86,61.04)
    lettering(c,'MATCH',70,2295,1282,811,CHALK,b,62.55,64.88,.079)

def mural(g,b):
    c=g.c
    c.clear(color(PAPER))
    # A small breath between the two drops keeps the second contact asymmetric.
    cam=Cam(960,540,1.03)
    cam=cam.mix(Cam(961,1620,1.04),ease(b,58.64,60.68))
    cam=cam.mix(Cam(960,2700,1.03),ease(b,62.53,64.49))
    cam=cam.mix(Cam(1308,1580,.276),ease(b,66.1,68.69))
    cam=cam.mix(Cam(5660,1230,.321),ease(b,69.59,70.99))
    cam.to(c)
    graphic(c,b)
    c.restore()
    g.paper(*cam.at(0.,0.),cam.z,.58,3240.)
    if b>67.2 and b<71:
        xx,yy=cam.at(0,0)
        t=ramp(b,67.55,68.21)
        txt(c,'Match',xx,yy-21,23,SEL,'Text',-.02,0,o=t)
        rr(c,xx,yy,1920*cam.z,3240*cam.z,i=SEL,o=t,stroke=2)
        for x in [xx,xx+1920*cam.z]:
            for y in [yy,yy+3240*cam.z]:
                rr(c,x-7,y-7,14,14,i=W,o=t)
                rr(c,x-7,y-7,14,14,i=SEL,o=t,stroke=2)
    if b<58.03:
        # Match the tracking insert at the cut, including velocity and scale.
        # The next acceleration is gravity in the coordinate space of the print.
        t=b-56.;p=t/2.03
        x=mix(960.+475./1.03,1512.,(1.-exp(-2.575*t))/(1.-exp(-2.575*2.03)))
        y=mix(540.-471./1.03,768.,p*p)-150./1.03*t*(1.-p)
        r=mix(300./1.03,292.,ramp(p,0.,1.))
    elif b<61.04:
        p=step(b,58.03,61.04)
        x=mix(1512,394,ramp(p,0,1))
        y=mix(768,1852,p)-340.*sin(pi*p)-1000.*p*(1.-p)**4
        r=mix(292,301,p)
    elif b<64.88:
        p=step(b,61.04,64.88)
        x=mix(394,1585,ramp(p,.09,.98))
        y=mix(1852,2991,p)-526*sin(pi*p)
        r=mix(301,242,p)
    else:
        p=step(b,64.88,67.51)
        x=1585+63*sin(pi*p)
        y=mix(2991,2610,p)-322*sin(pi*p)
        r=242.
    impact=sum(.192*pulse(b,k,.104)-.039*pulse(b,k+.204,.147) for k in (58.03,61.04,64.88))
    x,y=cam.at(x,y+r*impact)
    r*=cam.z
    if b>67.51:
        t=step(b,67.51,70.32)
        # Depart from the sheet in independent screen coordinates.
        baseCam=Cam(960,2700,1.03).mix(Cam(1308,1580,.276),ease(b,66.1,68.69))
        xb,yb=baseCam.at(1585,2610)
        x=mix(xb,1190.,t)+330*sin(pi*t)
        y=mix(yb,347.,t)-336*sin(pi*t)
        r=mix(242.*baseCam.z,154.,t*t)
    shade(c,x,y,r,1.,1.-ramp(b,67.8,69.1))
    if g.center<70.32:
        ax,ay,az=spin(b)
        g.ball(x,y,r*(1+impact*.61),r*(1.-impact),ax=ax,ay=ay,az=az)
        if b>68.05:
            x,y=curve_path(b,[(68.13,2057,1112),(69.87,1471,788,-133),(70.32,1341,617)])
            cursor(g.fg,x,y,1.37+.65*ramp(b,69.6,70.32),b)
    else:volley(g,b)

def handles(c,x,y,r,o):
    if o<=.001:return
    t=max(.3,o)
    rr(c,x-r,y-r,2*r,2*r,i=SEL,o=o,stroke=2.85*t)
    for X in (x-r,x+r):
        for Y in (y-r,y+r):
            u=6.4*t
            rr(c,X-u,Y-u,u*2,u*2,i=W,o=o)
            rr(c,X-u,Y-u,u*2,u*2,i=SEL,o=o,stroke=2.4*t)
LAND=86.91
LOCK_WIDTH=601.
LOCK_Y=783.
DROP_SCALE=.911
DROP_Y=827.
ICON_OFFSET=.360375

def full_stop(c,b,target,ink):
    # Let the period clear the y descender before changing direction.
    # Land exactly on the center of the unmodified icon in the lockup.
    pos=step(b,85.95,LAND)
    p=timing(step(pos,.13,1.),.43,.04,.68,.96)
    u=sin(pi*step(pos,0.,.37))**2
    x=mix(target,960.-ICON_OFFSET*LOCK_WIDTH*DROP_SCALE,p)+14.*u
    y=mix(703.5,DROP_Y,p)+114.*sin(pi*pos)*(1.-.73*ramp(pos,.62,1.))
    disk(c,x,y,22.5+49.*p**1.69,ink)

def feature(c,y,opacity):
    # Preserve the title's center and give the r terminal four more pixels
    # before the following crossbar at smaller presentation sizes.
    text='Smart animate'
    face='Display';size=211.;tracking=-.035
    split=text.index('rt')+1
    half=(width(text,size,face,tracking)+4.)*.5
    txt(c,text[:split],960.-half,y,size,0x16161A,face,tracking,0.,o=opacity)
    txt(c,text[split:],960.+half,y,size,0x16161A,face,tracking,1.,o=opacity)

def closing(g,b):
    c=g.c
    c.clear(color(W))
    # A second two-frame transition echoes the product demonstration.
    trans=out(b,81.62,81.62+.9/B)
    v=step(b,WIPE,78.38)
    v*=1.-(1.-step(b,WIPE,WIPE+.22))**2
    disappear=ramp(b,85.94,86.67)
    ls=-.041
    ink=0x09090B
    zA=210.
    wordA,wordB='Two frames','One rally'
    wA=width(wordA,zA,'Display',ls)
    zB=(wA-1.6)/width(wordB,1.,'Display',ls)
    xA=(1920.-wA-157.)*.5
    xB=(1920.-wA-53.)*.5
    home=xA+wA+92.
    target=xB+wA+21.
    rise=out(b,81.89,81.89+.9/B)
    drop=ramp(b,81.77,83.5)
    floor=604.-103.*disappear
    baseA=floor-155.*trans
    baseB=floor+122.+287.*(1.-rise)
    x1=mix(xA,xB,trans)
    if disappear<1.:
        layer(c,1.-disappear)
        c.save();box(c,0.,146.,1920.,516.)
        come=arrival(b,76.64,78.2)
        txt(c,wordA,x1,baseA+323*(1.-come),zA,ink,'Display',ls,0,o=come,base=0.)
        disk(c,target,baseA-16.,17.9,ink,drop)
        c.restore()
        c.save();box(c,0.,370.,1920.,466.)
        txt(c,wordB,xB-6.,baseB,zB,ink,'Display',ls,0,o=rise,base=0.)
        c.restore()
        c.restore()
        radius=mix(65.,22.5,drop)
        r=1225.*(1.-v)**2.4+radius
        xx=mix(969.,mix(home,target,drop)+88.*sin(pi*drop),v)
        yy=mix(548.,floor-radius,v)-264.*sin(pi*v)+122.*drop-193.*sin(pi*drop)
        if b>78.38:
            t=step(b,78.38,79.7)
            yy-=4.*t*(1.-t)*137.
            t=step(b,79.7,80.43)
            yy-=4.*t*(1.-t)*44.
        crush=.14*pulse(b,78.38,.105)+.081*pulse(b,79.7,.091)+.04*pulse(b,80.43,.071)
        yy+=r*crush
        shade(c,xx,yy,r,1.,.51*(1.-drop))
        if drop<1.:
            ax,ay,az=spin(b)
            g.ball(xx,yy,r,ax=ax,ay=ay,az=az,squash=1.-crush)
        if .81<drop<1.:
            disk(g.fg,xx,yy,r,ink,ramp(drop,.81,.996))
        if 81.27<b<82.16:
            o=ramp(b,81.27,81.62)*(1.-ramp(b,81.79,82.16))
            handles(g.fg,xx,yy,r+2.,o)
        if 80.03<b<82.68:
            q=ramp(b,80.04,81.57)
            cx=mix(2033.,xA+wA+119.,q)
            cy=mix(981.,floor-45.,q)-sin(q*pi)*53.
            cursor(g.fg,cx,cy,1.16,b,[81.62],opacity=1-ramp(b,81.75,82.15))
    if drop>=1. and g.center<LAND:full_stop(g.fg,b,target,ink)
    if g.center>=LAND:
        u=arrival(b,LAND,88.86)
        lockup(c,960,mix(DROP_Y,LOCK_Y,u),LOCK_WIDTH*mix(DROP_SCALE,1.,u))
        v=arrival(b,87.57,89.54)
        feature(c,378.+65.*(1.-v),ramp(b,87.57,88.63))
def rally(g,b):
    if g.center<71.15:mural(g,b)
    elif g.center<WIPE:
        g.c.clear(color(PAPER))
        volley(g,b)
    else:closing(g,b)
