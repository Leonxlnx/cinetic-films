"""The sleeve, built from the same performer, road and bell.
A circular bridge keeps both real wheel radii tangent as it passes.
The last musical bar holds the camera. The bicycle rides off the artwork.
"""
from arcade import *
from instrument import menu
from opening import print_shell
CROWN_T=when(16)
ZED=.317
BR=3050.
BY=707.
TYRE_Z=ZED*TIRE
SEP=ZED*HUB
DELTA=asin(SEP/(BR+TYRE_Z))
MID=(BR+TYRE_Z)*cos(DELTA)
INKBLUE=0x1e277e
MOON=0xffecd4
MALT=0xff9a82
SEA=0x161b63
SKYLINE=0x192059
TILE=612.
CARD_Y=536.
def crest(t):
    d=(road(t)-road(CROWN_T))*ZED
    th=d/BR
    # The tracking shot locks to the bridge at the downbeat of the final bar.
    k=1.-soft(t,2222,2302)
    adjust=151*(1.-soft(t,2144,2258))
    cx=960.-(MID*sin(th)+adjust)*k
    cy=BR+BY
    x=cx+MID*sin(th)
    y=cy-MID*cos(th)
    return x,y,th,cx,cy
def skyline(c,t,alt=False):
    x,y,a,cx,cy=crest(t)
    bg=0x474ccc if not alt else 0xffaa99
    rr(c,-15,-15,1950,1110,0,bg)
    k=soft(t,2148,2297)
    if not alt:
        stars(c,t,74,182)
    sx=960+(cx-960)*.43
    sy=425-144*(1-k)
    r=337+26*k
    disc(c,sx,sy,r,MOON)
    if alt:disc(c,sx,sy,r-24,IVORY)
    vv=(cx-960)
    for j,(xx,yy,w,h) in enumerate([(332,248,405,66),(1540,306,380,58),(196,486,341,63),(1750,561,360,68)]):
        tx=xx+vv*.23
        col=0x6369d5 if not alt else 0xffd5b9
        ct.plume(c,tx,yy,w,h,col)
    for j in range(3):
        q=390+cx*.051+j*57
        ct.gull(c,q,390+15*j+12*sin(.012*t+j),.87-.09*j,t,j,INKBLUE)
    far=0x383da3 if not alt else 0xe66a65
    near=INKBLUE if not alt else 0xb8344a
    descent=181*soft(t,2222,2294)
    for j in range(-9,12):
        tx=960+j*148+vv*.15
        h=122+30*(j%3)+40*(j%5==1)
        ct.skyline_shape(c,tx,869+descent,158,h,far,j*3+1)
    for j in range(-13,10):
        tx=960+j*182+vv*.28
        h=121+35*(j%3)+40*(j%4==0)
        ct.skyline_shape(c,tx,913+descent,188,h,near,j*3+4,MALT if j%2 else None)
    rr(c,-4,865,1928,224,0,SEA if not alt else 0xae2c50)
    for j in range(-17,11):
        tx=960+j*143+vv*.46
        y=895+33*(j%5)
        line(c,tx,y,tx+76+8*(j%4),y,4,0x637bff if not alt else MALT)
@memo(None)
def finale_hit():
    return [when(14,b) for b,_ in CHORDS]+[when(16,b)for b in (0.,1.5,2.5,3.)]
def bridge(c,t,alt=False):
    x,y,a,cx,cy=crest(t)
    shape_col=RED
    disc(c,cx,cy,BR,shape_col)
    # Edge pinstripes show the pitch of the road. They remain concentric.
    disc(c,cx,cy,BR-9,IVORY,1.,18.)
    disc(c,cx,cy,BR-23,INK,1.,7.)
    disc(c,cx,cy,BR-56,BLUSH,1.,5.)
    disc(c,cx,cy,BR-76,DEEP,1.,9.)
    # Expansion joints pass the tyres at the calculated distance on the road.
    for j in range(-11,11):
        angle=-pi*.5+j*.145
        p=offset((cx,cy),BR-29,angle)
        if p[0]<-70 or p[0]>1990 or p[1]>1090:continue
        q=offset((cx,cy),BR-49,angle)
        line(c,*p,*q,7.,DEEP)
    # A single clapper hangs in the bridge opening.
    h=flash(t,finale_hit(),12.)
    px=cx
    py=980+16*h
    disc(c,px,1102,249,0x1c266f)
    disc(c,px,1102,239,0xffe7c9)
    disc(c,px,1102,223,0x253ab0 if not alt else 0xffaf9a)
    disc(c,px,py,58,RED)
    for j in (-1,1):
        tx=cx+879*j
        disc(c,tx,1236,289,0x2f3275)
        disc(c,tx,1236,270,0x3648b3)
def contacts(c,t):
    x,y,a,cx,cy=crest(t)
    for side in (-1,1):
        angle=a+side*DELTA
        loc(c,cx+BR*sin(angle),cy-BR*cos(angle),1.,degrees(angle))
        oval(c,0,1.1,43,3.8,INK,.79)
        c.restore()
def highbridge(c,t,alt=False):
    skyline(c,t,alt)
    bridge(c,t,alt)
    contacts(c,t)
    x,y,a,cx,cy=crest(t)
    loc(c,x,y,ZED,degrees(a))
    rider.rider(c,t,False,True)
    c.restore()
def panelpose(t):
    crop=pwr(t,2240,2274,1.70)
    fold=pwr(t,2260,2302,1.75)
    w=between(1920,1080,crop)
    z=between(1.,TILE/1080,fold)
    y=between(540,CARD_Y,fold)
    return (960,y,w*z,1080*z,z)
def ui(c,t,a):
    c.clear(ink(INK))
    menu(c,t,3.,a,INK,IVORY,RED)
    k=soft(t,2281,2308)
    if k<=0:return
    q=1.-soft(t,2426,2447)
    copy(c,'Bell Street',960,907+32*(1.-k),53,IVORY,490,a*k*q)
    if t<2445:
        t0=fr(3);t1=fr(17)
        u0=sat((t-t0)/(t1-t0))
        w=between(190,840,k)
        x=960-w/2
        y=979
        rr(c,x,y-1.6,w,3.2,1.6,IVORY,a*k*.31*q)
        rr(c,x,y-1.6,w*u0,3.2,1.6,RED,a*k*q)
        disc(c,x+w*u0,y,8.5,RED,a*k*q)
        line(c,x+w/2,y-6,x+w/2,y+6,1.7,IVORY,a*k*q*.45)
def cover(c,t,alt=False):
    if t<2240:return highbridge(c,t,alt)
    u=soft(t,2253,2285)
    ui(c,t,u)
    x,y,w,h,z=panelpose(t)
    c.save()
    mask(c,x-w/2,y-h/2,w,h,7*u)
    aim(c,960,540,z,x,y)
    highbridge(c,t,alt)
    c.restore()
    c.restore()
    if u:rr(c,x-w/2,y-h/2,w,h,7*u,IVORY,.23*u,1.4)
def music(c,t):
    if t<2150:ride_through(c,t)
    else:cover(c,t)
def version(c,t):
    if t>=4000:cover(c,t-2000,True)
    else:music(c,t)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:version(c,f),f'sleeve-{f}.png')
