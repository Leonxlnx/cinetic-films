"""Three measured inner contours light the night arcade in sequence.
The camera is fixed at road height. A foreground arch carries the cut.
"""
from ride import *
WALL=0x191c4a
VAULT=0x293478
NIGHT=0x4251b5
VIOLET=0x826ec9
SLATE=0x342f83
RIVER=0x5d74cd
ROSE=0xff9a81
SILL=0x44469a
LIGHT=0xffddd0
MIST=0x6a76da
DARK=0x101633
W0=0x101639
ACT=(0x5367ff,0xffa4a1,0xff4b36)
def nv(t,z):
    return ct.dx(t,z,when(14))
def stars(c,t,base=0,start=0,col=0xffebd8):
    for j in range(31):
        x=(j*337.+(j%3)*17-nv(t,.022)-base+93)%2120.-93
        y=(j*142.+113*(j%5)+start)%460.+42
        if j%7==2:spark(c,x,y,8+j%4,col,4,0,.25)
        elif j%5:disc(c,x,y,1.8+.83*(j%3),col,.72)
def purple(c,t):
    rr(c,-5,-5,1930,1090,0,NIGHT)
    stars(c,t)
    x=1580-nv(t,.052)
    disc(c,x,245,152,0xffc7ba)
    # A long ink cloud and the narrow atmospheric band beneath it.
    for j in (-1,1):
        tx=851*j+x-290
        ct.plume(c,tx-nv(t,.024),357 if j==1 else 254,416,46,0x6974dc)
    for j,x0 in ct.wayside(t,.13,131,225,164):
        tall=166+32*(j%5)
        ct.skyline_shape(c,x0,711,137,tall,0x283883,j*3,MIST)
    rr(c,-4,697,1928,154,0,RIVER)
    for j,x0 in ct.wayside(t,.24,137,411,187):
        y=702+11*(j%3)
        line(c,x0,y,x0+58+17*(j%3),y,3.,0xb3aafd)
def vault(x0,x1,top,bottom=853.,inset=0.):
    x0+=inset;x1-=inset;top+=inset
    mid=(x0+x1)*.5
    rx=mid-x0
    ry=min(477,rx*.93+53.)
    y=top+ry
    p=sk.Path().moveTo(x0,bottom)
    p.lineTo(x0,y)
    p.cubicTo(x0,top+.4477*ry,mid-.5523*rx,top,mid,top)
    p.cubicTo(mid+.5523*rx,top,x1,top+.4477*ry,x1,y)
    p.lineTo(x1,bottom)
    return p
@memo(128)
def spans(t):
    z=.76
    apertures=[]
    for k in range(len(ct.STARTS)-1):
        (beat,ch),(nxt,_) = ct.STARTS[k:k+2]
        x=1512+ct.set_dx(beat,z)-ct.dx(t,z)
        gap=ct.set_dx(nxt,z)-ct.set_dx(beat,z)
        if gap<224 or x+gap<-140 or x>2100:continue
        y=(93,151,202)[ch]
        x0=x+49
        x1=x+gap-49
        apertures.append((x0,x1,y,round(beat),ch))
    return apertures
def portals(c,t):
    apertures=spans(t)
    walls=sk.Path().addRect(rect(-5,-5,1930,859))
    walls.setFillType(sk.PathFillType.kEvenOdd)
    for x0,x1,y,_,_ in apertures:
        walls.addPath(vault(x0,x1,y,862.))
    c.drawPath(walls,pen(WALL))
    for x0,x1,y,f,ch in apertures:
        k=t-f
        h=flash(t,[f],18.8)
        p=vault(x0,x1,y,864.,2)
        c.drawPath(p,pen(0x1e285a,1,13))
        for j in range(3):
            off=-(13+11*j)
            # The three outlines are the same voices and relative attacks as Arrange.
            active=flash(t,[f+1.6*(2-j)],10.7)
            color=shade(0x323978 if j!=2 else 0x464aa6,ACT[j],.82*active)
            p=vault(x0,x1,y,861.,off)
            c.drawPath(p,pen(color,1,6.3))
        if x0>0 and x0<2180:
            x=x0-49
            rr(c,x-36,573,72,232,16,W0)
            for j in range(3):
                active=flash(t,[f+1.6*(2-j)],11.4)
                y0=622+63*j
                v=shade(0x545999,ACT[j],.44+.56*active)
                dome(c,x,y0-7*active,50,24+4*active,v)
                disc(c,x,y0+12+4*active,6.1,v)
def quay(c,t):
    rr(c,-5,799,1930,58,0,WALL)
    rr(c,-4,806,1928,8,0,VIOLET)
    rr(c,-4,835,1928,35,0,VAULT)
    rr(c,-4,863,1928,232,0,0xb9a7ef)
    rr(c,-4,869,1928,118,0,0xd7d1fc)
    rr(c,-5,992,1930,6,0,ROSE)
    rr(c,-5,1014,1930,74,0,0x8176d5)
    rr(c,-5,1018,1930,12,0,0x5d5bbe)
    for j,x in ct.wayside(t,ct.GROUND,578,207,600):
        line(c,x,870,x+42,993,1.8,0x9588e5)
        path(c,[(x+90,974),(x+270,974),(x+276,983),(x+95,983)],0,IVORY)
def light_band(c,x,w,top,bottom,shift,color,mode=sk.BlendMode.kSrcOver,a=1.):
    q=sk.Path().moveTo(x,top).lineTo(x+w,top)
    q.lineTo(x+w+shift,bottom).lineTo(x+shift,bottom).close()
    fill=pen(color,a)
    fill.setBlendMode(mode)
    c.drawPath(q,fill)
def paving(c,t,mode=1):
    if not mode:return
    # The same load-bearing piers throw a family of foreshortened shadows.
    # Their red edges recall the attack at the top of each portal.
    for x0,x1,y,f,ch in spans(t):
        center=x0-49
        if center<-80 or center>2150:continue
        tilt=-117.+.073*(center-960.)
        w=92 if mode==1 else 118
        light_band(c,center-w*.5,w,862.,1017.,tilt,0x353681,a=.15 if mode==1 else .34)
        light_band(c,center+w*.5,13,862.,1017.,tilt,0xffd0bd,a=.35)
def painted_rider(c,t,mode=1):
    if not mode:return riderplate(c,t,True)
    # Premultiplied ink multiplication keeps the silhouette and every cutout.
    c.saveLayer(rect(420.,0.,1110.,995.),None)
    riderplate(c,t,True)
    mod=sk.BlendMode.kModulate
    atop=sk.BlendMode.kSrcATop
    light_band(c,366.,1248.,-6.,1003.,0,0xfff6ff if mode==1 else 0xffeffc,mod)
    for x0,x1,y,f,ch in spans(t):
        center=x0-49
        tilt=-117.+.073*(center-960.)
        pos=center+tilt*(ct.FLOOR-862.)/155.+176.*(ct.FLOOR+6.)/1010.
        if pos<205 or pos>1806:continue
        w=92 if mode==1 else 118
        tint=0xc9d1ff if mode==1 else 0xa2ace7
        light_band(c,pos-w*.5,w,-6.,1004.,-176.,tint,mod)
        light_band(c,pos+w*.5,14,-6.,1004.,-176.,0xffcaad,atop,.08 if mode==1 else .18)
    c.restore()
def midnight(c,t,plain=False,light=1):
    purple(c,t)
    if not plain:portals(c,t)
    else:
        for j,x in ct.wayside(t,.55,953,224,360):
            ct.cypress(c,x,823,414,WALL,DARK)
            ct.cypress(c,x+78,823,296,WALL,DARK)
        rr(c,-5,762,1930,59,0,VAULT)
        rr(c,-5,755,1930,9,0,ROSE)
    quay(c,t)
    if not plain:paving(c,t,light)
    # Ground contact at the exact same height as the clear road before the insert.
    ct.contact(c,960,AXLE_Y,BIKE_Z,t,col=DARK)
    painted_rider(c,t,light)
def illumination(c,t):
    mode=int(t//3000)
    midnight(c,t%3000,False,mode)
def pier_edge(x,y0,y1,side,rad):
    sign=1 if side else -1
    pts=[(x+sign*rad,y0),(x+sign*.4477*rad,y0,x,y0+rad*.4477,x,y0+rad),(x,y1)]
    return pts
def change(c,t,incoming,leaving,f=1999,width=469.,rad=472.):
    # A load-bearing pier passes very near the lens, carrying the scene change.
    start=2594.
    q=u(t,f-25,f)
    edge=between(start,-width-rad-89.,q)
    if edge-rad>=1922:return leaving(c,t)
    if edge+width+rad<0:return incoming(c,t)
    leaving(c,t)
    a=pier_edge(edge,-30,1090,False,rad)
    b=pier_edge(edge+width,-30,1090,True,rad)
    shape=sk.Path().moveTo(*b[0]).cubicTo(*b[1]).lineTo(*b[2]).lineTo(1980,1090).lineTo(1980,-30).close()
    c.save();c.clipPath(shape,doAntiAlias=True)
    incoming(c,t)
    c.restore()
    sh=sk.Path().moveTo(*a[0]).cubicTo(*a[1]).lineTo(*a[2]).lineTo(*b[2])
    sh.lineTo(edge+width,-30+rad).cubicTo(edge+width,-30+rad*.4477,edge+width+.4477*rad,-30,edge+width+rad,-30)
    sh.close()
    c.drawPath(sh,pen(0x172050))
    c.save();c.clipPath(sh,doAntiAlias=True)
    rr(c,edge+38,-8,width*.28,1100,0,WALL)
    rr(c,edge+width*.65,-8,width*.33,1100,0,VAULT)
    for x,k in [(edge,0),(edge+width,1)]:
        path(c,pier_edge(x,-30,1090,k,rad),36,0x4c5ab6)
        path(c,pier_edge(x-33*(1 if k else -1),-33,1094,k,rad-6),7.8,0x6076d0)
    rr(c,edge-600,832,width+1200,53,0,DARK)
    rr(c,edge-600,886,width+1200,28,0,SILL)
    rr(c,edge-600,922,width+1200,171,0,WALL)
    c.restore()
def ride_through(c,t):
    if t<1974:run(c,t)
    elif t<1999:change(c,t,midnight,profile)
    else:midnight(c,t)
def version(c,t):
    if t>3499:midnight(c,t-2000,True)
    else:ride_through(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:version(c,f),f'night-{f}.png')
