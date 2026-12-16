"""One hit becomes a phrase, the phrase bends around the kick.
The score and percussion refer to the audio arrangement at all times.
"""
from kit import *
from opening import intro
BAND=1536
# Eight distinct start positions in the two-bar phrase.
INTERVALS=[(b,(CHORDS[j+1][0]if j<7 else 8)-b,p)for j,(b,p)in enumerate(CHORDS)]
PIGMENTS=(RED,BLUSH,0x405efd)
def dot_radius(w):
    # At full compression the closest pair has 46 native pixels between rows.
    return min(9.4,w*.082)
def clapper_travel(dt):return 2.15+1.35*sin(pi*sat(dt/23.))
def rail(k):
    beat,dur,idx=INTERVALS[k]
    return (960-BAND*.5+beat*BAND/8,dur*BAND/8,idx)
def notation(c,x,y,width,height,clr,played,a,hit,r=.13):
    if min(width,height)<=1. or a<.002:return
    loc(c,x,y)
    if played:
        dome(c,0,0,width,height,clr,a)
        pulse=1.-lift(hit,0,21,2.1)
        if pulse>0:
            c.save()
            c.clipPath(dome_path(width,height))
            for j in range(2):
                k=lift(hit-j*3,0,24,1.35)
                if k>0:oval(c,0,0,k*width*.52,k*height*1.1,IVORY,a*pulse*.64,2.)
            c.restore()
    else:
        c.drawPath(dome_path(width,height),pen(IVORY,a*.39,1.9))
    radi=dot_radius(width)
    offset=radi*clapper_travel(hit)
    disc(c,0,offset,radi,clr if played else IVORY,a*(1 if played else .28))
    c.restore()
def roll_skin(c,w,h,bend,dy,clr,t_hit):
    # The armature is bent in cylindrical coordinates. Base and shoulder remain
    # concentric as the pen travels, preserving each note’s fraction of the phrase.
    R=BAND/(tau*bend)
    radius=R+dy
    height=h*(1.-.37*bend)
    def map_pt(dx,offset):
        ang=dx/R
        return (radius+offset)*sin(ang),(radius+offset)*cos(ang)-radius
    pts=[map_pt(w*.5*cos(j*pi/30),-height*sin(j*pi/30))for j in range(31)]
    pts.extend(map_pt(-w/2+w*j/27,0.)for j in range(1,27))
    if t_hit>=0:
        q=path(c,pts,0,clr,close=True)
        a=1.-lift(t_hit,0,21,2.1)
        if a>0.:
            c.save();c.clipPath(q)
            k=lift(t_hit,0,24,1.35)
            oval(c,0,0,k*w*.51*radius/R,k*height*1.1,IVORY,a*.56,2.)
            c.restore()
    else:path(c,pts,1.9,IVORY,.39,True)
    rad=dot_radius(w)*(1.-.18*bend)
    offset=rad*clapper_travel(t_hit)
    disc(c,0,offset,rad,clr if t_hit>=0 else IVORY,1 if t_hit>=0 else .28)
def curved_pose(x,yo,w,h,v,shrink=0.):
    if v<.0002:return (x,540+yo,w,h,0.)
    r=BAND/tau
    theta=(x-960)*v/r
    radius=r/v
    off=yo
    y0=540-radius*cos(pi*.5*v)
    sx=960+(radius+off)*sin(theta)
    sy=y0+(radius+off)*cos(theta)
    # Chord widths on concentric circles. A larger pipe receives a wider wedge.
    width=2*(radius+off-h*.18)*sin(w/(2*radius))
    return sx,sy,max(width,4.),h,-degrees(theta)
def hinge(t,j):
    # The line between the three notes turns a quarter turn. The voices stay
    # upright, leaving a measured gap on each side for the incoming measures.
    q=pwr(t,438,473,1.75)
    x=between(960.,816.,q)
    y=between(710.,594.,q)
    a=q*pi*.5
    radi=between(451.,181. if j==2 else 188.,q)
    h2=131 if j==2 else 135
    w=between(370,277,q)-38*sin(a*2)
    h=between(240,h2,q)-28*sin(a*2)
    return x+(j-1)*radi*cos(a),y-(j-1)*radi*sin(a),w,h
def accordion(t,k,left,w):
    if k<2:
        x,_,sw,_=hinge(t,0)
        seam=x-sw*.5-5.5
        a=sat((seam-192)/480)
        return seam-(672-left-w*.5)*a,(w-11)*a
    else:
        x,_,sw,_=hinge(t,2)
        seam=x+sw*.5+5.5
        a=sat((1728-seam)/768)
        return seam+(left+w*.5-960)*a,(w-11)*a
def bridge_slot(c,t,k,j,fadein=1.,alt=False):
    f,idx=STACK[k]
    left,w,ix=rail(k)
    x=left+w*.5
    width=w-11
    # Voicings change height as each chord is struck.
    y0=810-188*j
    pitch=VOICINGS[ix][j]-VOICINGS[0][j]
    target=(x,y0-7*pitch,width,min(119,width*.71)+4*pitch)
    onset=438+j*2
    redir=pwr(t,onset,onset+31,1.68)
    amt=lift(t,440+3.3*abs(k-2)+1.2*(2-j),476+2.*abs(k-2),2.65)
    a=1.
    if alt:
        if k==2:
            x,y,w,h=blend(ROW[j],target,redir)
            y-=69*(2-j)*sin(redir*pi)
        else:
            a=amt
            x,y,w,h=target
            h*=amt
            if a<.004:return
            x=between(820.,x,1-(1.-amt)**2)
    elif k==2:
        redir=pwr(t,438,473,1.75)
        x,y,w,h=hinge(t,j)
    else:
        _,y,_,h=target
        x,w=accordion(t,k,left,w)
        a=soft(t,444+2*abs(k-2)+2*(2-j),463+1.7*abs(k-2)+1.3*(2-j))
        h*=lift(a,0,1,1.8)*min(1.,w/(width*.72))
        if a<.004 or w<2:return
    hit=t-f
    v=exp(-max(0.,hit)/8.)*(1-.38*sin(max(0.,hit)*.50)) if hit>=0. else 0.
    if k==2 and redir<1. and not alt:
        h*=1.-.085*flash(t,[426],5.5)*pressure(k)
    else:
        h*=1.-.145*v*pressure(k)
        y+=2.9*v*pressure(k)
    bend=pwr(t,570,623,1.9)
    # Fold all three strips around their center of curvature. Their order never reverses.
    center=between(540,600,bend)
    dy=(y-center)*(1.-.26*bend)
    flatw=w
    x,y,w,h,ang=curved_pose(x,dy,w,h,bend)
    loc(c,x,y,1.,ang)
    if bend>.001:
        roll_skin(c,flatw,h,bend,dy,PIGMENTS[j],hit)
    elif k==2 and redir<1.:
        color=PIGMENTS[j]
        arch(c,0,0,w,h,color,INK,dot=0,ring=1.36*u(t,426,452))
        rr0=between(21,dot_radius(w),redir)
        carry=44+51*sin(pi*sat((t-426)/16))**1.25*pressure(2)-24*flash(t,[426],5.5)
        disc(c,0,between(carry,2.15*rr0,redir),rr0,color)
    else:
        notation(c,0,0,w,h,PIGMENTS[j],hit>=0,a*fadein,hit)
    c.restore()
def roll_header(c,t):
    away=soft(t,552,579)
    to=pwr(t,438,461)
    nav=1.-away
    menu(c,t,1+to,nav,INK,IVORY,RED)
    if t<455:
        alpha=1.-soft(t,438,449)
        c.save();mask(c,645,210,630,131)
        loc(c,0,-99*to)
        opacity(c,alpha)
        flat_parts(c,t)
        c.restore();c.restore();c.restore()
        for j in range(3):
            x,y,w,h=ROW[j]
            tone(c,note_name(VOICINGS[1][j]),x,y-h-49-25*to,44,IVORY,490,alpha)
        modes(c,1.,912,IVORY,alpha)
    if t>=447 and t<586:
        alpha=fade(t,447,474,563,580)
        for k in range(8):
            left,w,idx=rail(k)
            x=left+.5*w
            name=['Bb','Dm','C'][idx]
            tone(c,name,x,235-28*(1-alpha),32,IVORY,490,alpha*(1. if t>=STACK[k][0] else .40))
            if k and k!=4:line(c,left,252,left,847,1.12,IVORY,.075*alpha)
        line(c,960,252,960,847,1.25,IVORY,.23*alpha)
        line(c,192,880,1728,880,1.1,IVORY,.27*alpha)
        for j in range(17):
            x=192+1536*j/16
            line(c,x,881,x,891+10*(j%2==0),1.5,IVORY,.35*alpha)
        chips(c,'2 bars',960,966,26,IVORY,490,alpha)
        mark=192+1536*(t-fr(3))/(2*BAR)
        disc(c,mark,880,9.5,IVORY,alpha)
def band(c,t,alt=False):
    c.clear(ink(INK))
    roll_header(c,t)
    if t>=593:
        # A true drumhead grows underneath the same pattern as the gaps close.
        k=pwr(t,598,636,1.75)
        disc(c,960,540,435*k,BLUE)
        disc(c,960,540,397*k,INK)
        disc(c,960,540,359*k,RED)
        disc(c,960,540,341*k,PAPER)
    for k in [0,1,7,6,5,4,3,2]:
        for j in [2,1,0]:
            bridge_slot(c,t,k,j,alt=alt)
    if t>=619:
        k=pwr(t,618,636,1.7)
        # One opening in the printed skin reveals the pedal and receding shell.
        c.save()
        c.clipPath(sk.Path().addCircle(960,540,1220*k),doAntiAlias=True)
        bass_flash(c,t)
        c.restore()
def bass_flash(c,t):
    rr(c,-1,-1,1922,1082,0,BLUE)
    skin=2.18+.07*exp(-abs(t-634)/13.)*sin((t-634)*.5)
    loc(c,985,517,skin)
    kick(c,t,634,screen=True)
    c.restore()
def graphic_pulse(c,t):
    if t<634:band(c,t)
    elif t<672:bass_flash(c,t)
    elif t<691:
        c.clear(ink(BLUSH))
        loc(c,960,550,2.32)
        snare(c,t,672)
        c.restore()
    elif t<802:trio(c,t)
    else:audition(c,t)
def hinges(c,t):
    # The two color fields close into their own first two recorder stamps.
    for j in (0,1):
        q=pwr(t,748+3*j,780+3*j,1.7)
        x=between(480+960*j,318+160.5*j,q)
        y=between(540,855,lift(q,0,1,1.28))
        w=between(960,28-6*j,q)
        h=between(1080,28-6*j,q)
        radius=lift(q,0,.81,2.1)*min(w,h)*.5
        rr(c,x-w/2,y-h/2,w,h,radius,BLUE if j==0 else RED if q==1 else shade(BLUSH,RED,soft(q,.24,.9)))
def stamps(c,t):
    # The two split fields are initially larger than the frame. The first
    # kick and snare contact marks inherit those exact circles on the track.
    values=[]
    for j in (0,1):
        q=pwr(t,748+2*j,779+3*j,1.56)
        x=between(480+960*j,318+160.5*j,q)
        y=between(540,855,lift(q,0,1,1.48))
        d=between(740,11 if j else 14,q)
        color=BLUE if j==0 else shade(BLUSH,RED,soft(q,.18,.77))
        values.append((x,y,d,color))
    x0,y0,r0,_=values[0]
    x1,y1,r1,_=values[1]
    # The moving joint between the circles is their exact radical axis.
    # The larger blue plate continues behind the red plate at that joint.
    d=hypot(x1-x0,y1-y0)
    angle=atan2(y1-y0,x1-x0)
    seam=(d*d+r0*r0-r1*r1)/(2*d)
    disc(c,*values[0])
    x,y,r,color=values[1]
    if d<r0+r1:
        loc(c,x0,y0,1,degrees(angle))
        mask(c,seam,-1800,3000,3600)
        disc(c,d,0,r,color)
        c.restore()
    else:disc(c,x,y,r,color)
def trio(c,t,alt=False):
    # The second kick gives half the composition to the snare. Its new neighbor
    # is moving before the first sound releases. The kit then takes its final spacing.
    c.clear(ink(INK))
    two=pwr(t,697,724,1.90)
    three=pwr(t,749,787,1.70)
    x=between(1920,960,two)
    split_colors=1.-soft(t,749,774)
    if t>=748 and not alt:
        stamps(c,t)
    elif t>=748 and alt==2:
        hinges(c,t)
    elif split_colors>.002:
        rr(c,-1,-1,x+1,1082,0,shade(INK,BLUE,split_colors))
        rr(c,x,-1,1922-x,1082,0,shade(INK,BLUSH,split_colors))
    nav=three if alt else soft(t,764,785)
    menu(c,t,1,nav,INK,IVORY,RED)
    copy(c,'Street kit',960,261,48,IVORY,490,nav)
    for j,(fn,n) in enumerate(zip([kick,snare,hats],['Kick','Snare','Hat'])):
        a=[(985,517,2.18),(2380,545,1.68),(2450,475,.89)][j]
        b=[(500,530,1.72),(1440,545,1.68),(2100,485,.86)][j]
        y=492
        p=blend(a,b,two)
        k=pwr(t,747+j*4,782+j*5,1.72)
        pt=blend(p,(484+476*j,y,.91),k)
        if j==2 and t<753:continue
        loc(c,*pt)
        fn(c,t,next_hit(t,n),screen=(j!=1 or t>764))
        c.restore()
        labelon=k if alt else k*soft(t,775+j,786+j*2)
        chips(c,n,484+476*j,739+27*(1-k),34,IVORY,490,labelon)
    stave(c,t,three if alt else soft(t,773,785))
def test(c,t):
    alt=int(t//3000)
    t=t%3000
    if t<634:band(c,t,alt)
    else:trio(c,t,alt)
def passage(c,t):
    if t<438:intro(c,t)
    else:graphic_pulse(c,t)
