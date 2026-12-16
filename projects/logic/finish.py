"""The record jacket becomes the red metal bell. Its last chime cuts the
negative space of the mark. The complete signature holds still for 102 frames.
"""
from sleeve import *
import bell
from opening import curve
FINAL_Z=1.38
HERO=(960.,542.,1.43,0.)
REST=2484.
RELEASE=2440
CATCH=2457
BASIS=607.
STAGE=TILE/1080
TOP=CARD_Y-TILE/2
MARK_X=960.+(1.32-137.)*FINAL_Z
MARK_Y=540.+(2.025+9.*1.04)*FINAL_Z
MARK_SCALE=FINAL_Z*1.04
def badge(c,z=FINAL_Z):
    c.clear(ink(PAPER))
    signature(c,960,540,z)
def striker_point(local):
    theta=radians(bell.angle_strike(local))
    return (960+(222+81.4*cos(theta)+135*sin(theta))*1.43,
            542+(55+81.4*sin(theta)-135*cos(theta))*1.43)
def cap(c,t):
    # The tangent of the road rolls out into the edge of the lacquered cap.
    b=pwr(t,2442,CATCH,1.82)
    pts=[]
    tails=[]
    for j in range(125):
        angle=pi*j/124.
        x=-540*cos(angle)
        d=sin(angle)
        from_y=BY+BR-sqrt(BR*BR-x*x)
        to_y=BASIS-d*1080.*217/568
        y=between(from_y,to_y,b)
        pts.append((960+x,y))
        tails.append((960+x,between(1084.,BASIS+d*1080.*74/568,b)))
    q=path(c,pts+tails[::-1],0,RED,1.,True)
    decor=1.-soft(t,2440,2448)
    if decor:
        # Keep the original stonework until the clapper has been released.
        c.save();c.clipPath(q)
        opacity(c,decor)
        bridge(c,t)
        c.restore();c.restore()
def cap_thumb(c,t):
    disc(c,960,980,58,RED)
def empty_shell(c,t):
    ui(c,t,1.-soft(t,2441,2454))
    exposure=pwr(t,2444,2465,1.71)
    w=between(TILE,1934,exposure)
    h=between(TILE,1104,exposure)
    y=between(CARD_Y,540,exposure)
    rr(c,960-w/2,y-h/2,w,h,7*(1.-exposure),PAPER)
    loc(c,960,CARD_Y,STAGE)
    c.translate(-960,-540)
    c.save()
    mask(c,420,0,1080,1080,12.)
    if t<2452:
        k=lift(t,2440,2452,1.8)
        if k<.855:skyline(c,t)
        disc(c,960,425,363+577*k,shade(MOON,PAPER,k))
    cap(c,t)
    c.restore()
    cap_thumb(c,t)
    c.restore()
def shell_pose(t):
    k=pwr(t,CATCH,2477,1.6)
    return 960.,between(TOP+BASIS*STAGE,542.,k),between(TILE,568*1.43,k)
def mech(c,t,drop=0.,speed=0.,ball=True,sink=0.,arm=1.):
    loc(c,*HERO)
    bell.assembled(c,t-REST,True,drop,speed,sink,ball,arm)
    c.restore()
def print_cap(c,pose):
    x,y,w=pose
    print_shell(c,x,y,w,w*217/568,w*74/568)
def lower_cut(t):
    k=pwr(t,2461,2487,1.53)
    y=between(1216.,-170.,k)
    amp=139*sin(pi*k)
    q=sk.Path().moveTo(-7,1100).lineTo(-7,y-amp*.58)
    q.cubicTo(433,y-amp,611,y+amp,960,y+amp)
    q.cubicTo(1309,y+amp,1487,y-amp,1927,y-amp*.58)
    q.lineTo(1927,1100)
    return q.close()
def material(c,t):
    c.clear(ink(PAPER))
    if t<2466:
        ui(c,t,0.)
        exposure=pwr(t,2444,2465,1.71)
        w=between(TILE,1934,exposure)
        h=between(TILE,1104,exposure)
        y=between(CARD_Y,540,exposure)
        rr(c,960-w/2,y-h/2,w,h,7*(1-exposure),PAPER)
    q=lower_cut(t)
    print_cap(c,shell_pose(t))
    if t>=2461:
        c.save();c.clipPath(q,doAntiAlias=True)
        c.saveLayer(rect(-2,-2,1924,1084),None)
        rr(c,-1,-1,1922,1082,0,PAPER)
        a=max(0.,(2476-t)/13.)
        mech(c,t,349*a*a,698*a/13.,t>=2485,arm=soft(t,2475,2484))
        c.restore();c.restore()
    if t<2485:
        k=pwr(t,CATCH,2485,1.58)
        dx,dy=curve((960,TOP+980*STAGE),(1207,901),(1511,680),striker_point(0),k)
        disc(c,dx,dy,between(58*STAGE,36*HERO[2],k),shade(RED,INK,soft(t,2467,2482)))
def release(c,t):
    c.clear(ink(PAPER))
    mech(c,t)
def dot_place(t):
    k=pwr(t,2532,2567,1.85)
    x,y=curve(striker_point(48),(1487,758),(929,815),(960,MARK_Y+17*MARK_SCALE),k)
    r=between(36*HERO[2],12.5*MARK_SCALE,k)
    return x,y,r,shade(INK,RED,soft(t,2534,2557))
def transport(t,version=0):
    return pwr(t,2565,2594,1.91)if version==0 else pwr(t,2564,2588,1.72)
def lettering(c,t,version=0):
    if t<=2567:return
    q=transport(t,version)
    x=960+FINAL_Z*(1.32-65)
    y=540+FINAL_Z*(2.025-29.3)
    ix=between(960,MARK_X,q)
    if version==4:
        # The word is drawn from fitted monoline centerlines. The initial
        # pen and the i's dot take pressure together, then stop completely.
        q=pwr(t,2574,2593,1.52)
        if q<=0:return
        shift=max(ix+MARK_SCALE*58-x,39.*(1-pwr(t,2570,2598,1.57)))
        opacity(c,soft(t,2574,2583))
        word(c,x+shift,y+10*(1-q),FINAL_Z,INK,True,between(2.,8.4,lift(q,0,1,1.7)))
        c.restore()
        return
    if version:
        # The dot tensions the entire line in one impression. All six
        # hand-drawn letters share an aperture and a settling baseline.
        phase=pwr(t,2573,2595,1.72) if version!=3 else pwr(t,2570,2591,1.54)
        move=pwr(t,2571,2598,1.62)
        if phase<=0:return
        shift=between(42.,0.,move)
        if version==3:shift=max(shift,ix+MARK_SCALE*58.-x)
        cx=x+shift+171
        c.save()
        mask(c,ix+MARK_SCALE*53.,427,500,219)
        if version in (1,3):
            h=68*phase
            a=31*sin(pi*phase)
            z=sk.Path().moveTo(cx-186,540-h)
            z.cubicTo(cx-81,540-h-a,cx+83,540-h-a,cx+186,540-h)
            z.lineTo(cx+186,540+h)
            z.cubicTo(cx+91,540+h+a,cx-82,540+h+a,cx-186,540+h)
            c.clipPath(z.close(),doAntiAlias=True)
            opacity(c,soft(t,2573,2586) if version==3 else 1.)
            word(c,x+shift,y+8*(1.-move),FINAL_Z,INK)
            c.restore()
        else:
            width=348
            h=192.*phase
            y0=613-h
            arc=61*sin(phase*pi)
            z=sk.Path().moveTo(cx-width*.6,y0+arc*.5)
            z.cubicTo(cx-width*.3,y0-arc,cx+width*.3,y0-arc,cx+width*.6,y0+arc*.5)
            z.lineTo(cx+width*.6,628).lineTo(cx-width*.6,628)
            c.clipPath(z.close(),doAntiAlias=True)
            word(c,x+shift,y-17*(1.-move),FINAL_Z,INK)
        c.restore()
        return
    open0=ix+MARK_SCALE*58.
    sweep=lift(t,2568,2596,2.4)
    if sweep<=0:return
    # The type is one mechanical unit. Its stem clears the advancing edge.
    c.save()
    mask(c,open0,401,380*sweep,282)
    at=between(960.-MARK_X,0.,pwr(t,2567,2598,1.6))
    word(c,x+at,y,FINAL_Z,INK)
    c.restore()
def press(c,t,version=4,with_dot=True):
    if t<SIGN:lettering(c,t,version)
    q=transport(t,version)
    k=pwr(t,2542,2566,1.62)
    x=between(960,MARK_X,q)
    width=between(568*HERO[2],92*MARK_SCALE,k)
    height=between(217*HERO[2],49*MARK_SCALE,k)
    lip=74*HERO[2]*(1.-k)
    yy=between(542,MARK_Y,k)
    punch=lift(t,2556,2571,2.2)
    if k<1.:
        print_shell(c,x,yy,width,height,lip,edge=3.3*MARK_SCALE*soft(t,2555,2566))
    else:dome(c,x,yy,width,height,RED,r=3.3*MARK_SCALE)
    if punch:
        dome(c,x,yy+2*MARK_SCALE,34*MARK_SCALE*punch,21*MARK_SCALE*punch,PAPER,r=0)
    if t>=2532 and with_dot:
        dx,dy,r,color=dot_place(t)
        x0=dx+(MARK_X-960)*q
        if t>=2567:dy+=4.2*sin(pi*u(t,2567,2578))
        disc(c,x0,dy,r,color)
def endmark(c,t):
    c.clear(ink(PAPER))
    if t<2548:
        d=soft(t,2534,2548)
        a=max(0.,(t-2532)/10.)
        c.save()
        # The second lacquer impression rolls downward. The bar releases separately.
        y=-54+1260*d
        q=sk.Path().moveTo(-1,-1).lineTo(-1,y)
        q.cubicTo(622,y+132,1193,y+122,1921,y)
        q.lineTo(1921,-1);q.close()
        mech(c,t,379*a*a,758*a/10.,False,soft(t,2530,2536),1.-soft(t,2534,2542))
        c.restore()
        c.save();c.clipPath(q,doAntiAlias=True)
        c.saveLayer(rect(-2,-2,1924,1084),None)
        rr(c,-1,-1,1922,1082,0,PAPER)
        press(c,t,with_dot=False)
        c.restore();c.restore()
        dx,dy,r,color=dot_place(t)
        disc(c,dx,dy,r,color)
    else:press(c,t)
def trials(c,t):
    version=int(t//3000)
    t=t%3000
    c.clear(ink(PAPER))
    if t>=SIGN:badge(c)
    else:press(c,t,version)
def film(c,t):
    if t<RELEASE:music(c,t)
    elif t<CATCH:empty_shell(c,t)
    elif t<2487:material(c,t)
    elif t<2532:release(c,t)
    elif t<SIGN:endmark(c,t)
    else:badge(c)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:film(c,f),f'end-{f}.png')
