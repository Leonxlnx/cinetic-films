"""Follow the surviving five from the 25 marks to one hypotenuse."""
from crossing import *
from incipit import facets
UNIT=188.
EAR=STEP_ANGLE
LAST_FACE=1.24
@lru_cache(None)
def band(number,j=-1):
    p=fitted(str(number),0.,0.,h=1.,k='Heavy',ls=-.009,ax=.5,ay=.5)
    if j<0:return p
    bounds=sk.Path()
    bounds.addRect(rect(-.6,j*.2-.502,1.2,.204))
    return sk.Op(p,bounds,sk.kIntersect_PathOp)
def flip(p,axle,angle,depth):
    # Rotate a printed cut around its own horizontal axis. Project it
    # onto the drawing plane. The reverse bears the corresponding part
    # of 5, so its horizontal orientation remains the same throughout.
    cs=max(.001,abs(cos(angle)))
    sn=sin(angle)
    z=(-sn if cos(angle)<0. else sn)/6.4
    scale=1./(1.-axle*z)
    a=cs+axle*z
    b=axle*(1.-a)+depth*sn
    q=sk.Path(p)
    q.transform(sk.Matrix.MakeAll(scale,0.,0.,0.,a*scale,b*scale,0.,z*scale,1.))
    return q
def reverse_two(c,t):
    if t<INK_TURN or t>INK_TURN+4.*INK_LAG+INK_LENGTH:
        c.drawPath(band(2 if t<INK_TURN else 5),paint(BLACK))
        return
    plates=[]
    done=0
    ready=5
    for j in range(5):
        begin=INK_TURN+INK_LAG*j
        if t>=begin+INK_LENGTH:
            done+=1
            continue
        if t<=begin:
            ready=j
            break
        angle=pi*ease(t,begin,begin+INK_LENGTH,1.472)
        amount=sin(angle)
        axle=(j-2.)*.2
        thickness=.042*(1.-.85*amount**11)
        strip=band(2 if angle<.5*pi else 5,j)
        under=flip(strip,axle,angle,-.5*thickness)
        face=flip(strip,axle,angle,.5*thickness)
        translated(c,under,-.023*amount,.033*amount,paint(BLACK,.19*amount))
        plates.append((axle,under,face,amount,thickness))
    # Keep the original continuous outline anywhere the cut is not yet
    # active. As each strip settles it rejoins the new printing.
    for number,start,end in [(5,0,done),(2,ready,5)]:
        if end<=start:continue
        rectclip(c,-.6,start*.2-.502,1.2,.2*(end-start)+.004)
        c.drawPath(band(number),paint(BLACK))
        c.restore()
    for axle,under,face,amount,thickness in plates:
        if amount>.0001:
            # At the widest projected angle there are about eleven
            # pixels between faces. Keep the exposed side continuous
            # all the way to the oblique corner of the original 2.
            depth_steps=18
            for j in range(depth_steps):
                offset=j/depth_steps
                translated(c,under,0.,thickness*amount*offset,
                           paint(tint(0x646469,0x151517,offset)))
            # The edge connects the ink on the two faces at ninety degrees.
            if amount>.71:
                w=.014*amount**5
                line0(c,(-.317,axle),(.317,axle),w,BLACK,amount**14)
        c.drawPath(face,paint(tint(BLACK,0x262628,amount**2)))
def start_label(c,t):
    h=UNIT*5.*.451
    p=text(c,'25',0.,0.,h,BLACK,'Heavy',-.009,.5,.5)
    ink=.47*.36*(1.-ramp(t,6.518,6.849))
    if ink<=.0:return
    setclip(c,p)
    for k in range(1,5):
        a=(k-2.5)*UNIT
        line0(c,(a,-2.5*UNIT),(a,2.5*UNIT),.011*UNIT,WHITE,ink)
        line0(c,(-2.5*UNIT,a),(2.5*UNIT,a),.011*UNIT,WHITE,ink)
    c.restore()
def factor(c,t):
    # The 25 on the exposed square and these two outlines share the same
    # ink bounds. Two is seen from the reverse, one slat at a time.
    if t<6.869:return start_label(c,t)
    ext=UNIT*5*.451
    ratio=ext/1538.
    whole=ratio*2412.567871
    size=1514.*ratio
    x2=-whole*.5+ratio*1141*.5
    x5=whole*.5-ratio*1173*.5
    slide=ease(t,6.869,7.583,1.746)
    amount=ease(t,8.927,9.632,1.958)
    height=mix(mix(size,307.,slide),.842*UNIT,amount)
    # Right 5 never disappears.
    rx=mix(mix(x5,278.,slide),INK_FIVE*UNIT,amount)
    ry=mix(12.*ratio,0.,slide)
    xf(c,rx,ry,1.,-90.*amount)
    text(c,'5',0.,0.,height,BLACK,'Heavy',-.009,.5,.5)
    c.restore()
    lx=mix(mix(x2,-278.,slide),0.,amount)
    ly=mix(mix(-12.*ratio,0.,slide),-1.75*UNIT,amount)
    xf(c,lx,ly,height)
    reverse_two(c,t)
    c.restore()
    cross=ease(t,MID_TURN-.044,PRODUCT,1.277)*(1.-ease(t,8.907,9.184,1.72))
    if cross>.0:
        xf(c,0.,0.,cross)
        text(c,'×',0.,0.,182.,BLACK,'Heavy',.0,.5,.5)
        c.restore()
def count(c,t):
    u=UNIT
    for j in range(5):
        sx=arrival(t,6.813+.139*j,7.081+.139*j,2.77)
        sy=arrival(t,7.441+.139*j,7.777+.139*j,2.77)
        focus=ramp(t,8.68,9.58)
        for k,r in enumerate([sx,sy]):
            if r<=0.:continue
            xf(c,0.,0.,1.,90.*k)
            x=(j-2.5)*u
            y=(-2.5+.076)*u
            span=(.61+.28*focus)*u
            center=x+.5*u
            half=span*r*.5
            w=(.042+.025*sin(pi*r))*u
            line0(c,(center-half,y),(center+half,y),w,BLACK)
            c.restore()
def aperture(c,x,y,u,theta,answers=1.,grid=1.,outline=None,phase=LAST_FACE):
    # The same glyph as in the cold open. Local 4 coordinates are tied to
    # the right angle of the lowest triangle, never to the lens.
    xf(c,x,y,u/FOUR_UNIT,theta)
    c.translate(-525.,-640.)
    q=outline if outline is not None else four()
    for j in range(18,-1,-1):
        col=tint(0x121314,0xADAFB1,(j/18.)**1.4)
        translated(c,q,j*1.95,j*1.01,paint(col))
    c.drawPath(q,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    facets(c,phase,mask=q)
    home=polygon(COUNTER)
    setclip(c,home);c.drawPath(home,paint(PAPER))
    if grid>0.:
        for i in range(1,4):
            line0(c,(525-120*i,145),(525-120*i,641),1.6,BLACK,.42*grid)
            line0(c,(135,640-i*120),(535,640-i*120),1.6,BLACK,.42*grid)
    c.restore()
    if answers>0.:
        text(c,'4',631.,421.,79.,WHITE,'Semibold',-.05,.5,.5,opacity=answers)
        text(c,'3',345.,727.,79.,WHITE,'Semibold',-.05,.5,.5,opacity=answers)
    c.restore()
def track(t):
    a,b,u,_=FOUR_POSE
    return hermite(t,[
        (9.567,1881.2,671.6,188.,-EAR),
        (9.901,1852.,696.,205.,-32.),
        (10.453,1454.,1160.,378.,-12.4),
        (10.672,1389.,1186.,342.,-3.98),
        (11.094,a-22.7*FOUR_SCALE,b+47.9*FOUR_SCALE,u+25.*FOUR_SCALE,.0),
        (11.392,*FOUR_POSE),
        (12.411,*FOUR_POSE)])
def pressure(c,t):
    # Only the lower right pair of sides is needed after the half-turn.
    x,y,u,theta=track(t)
    progress=ease(t,INK_BEGIN,INK_END,INK_POWER)
    xf(c,x,y,u/UNIT,theta)
    c.translate(-3.5*UNIT,-3.5*UNIT)
    c.rotate(EAR)
    if progress<1.:
        xf(c,0.,0.,1.,-EAR)
        c.translate(-3.5*UNIT,-3.5*UNIT)
        register(c,UNIT,1.,1.,1.,t*1.263,0.,0,0.,0.,1.)
        c.restore()
        factor(c,t);count(c,t)
    if progress>0.:
        # A match along the common edge. White and black exchange roles
        # only after the viewer has tracked the length label to this side.
        v=INK_START-INK_SPAN*progress
        edge=INK_RUN*UNIT
        clipper=polygon([(UNIT*(v+INK_LEAN),-edge),(18*UNIT,-edge),(18*UNIT,edge),(UNIT*(v-INK_LEAN),edge)])
        setclip(c,clipper)
        c.drawRect(rect(-18*UNIT,-16*UNIT,36*UNIT,32*UNIT),paint(PAPER))
        xf(c,0.,0.,1.,-EAR)
        aperture(c,3.5*UNIT,3.5*UNIT,UNIT,.0,1.,1.,phase=mix(.514,LAST_FACE,ramp(t,10.288,11.392)))
        c.restore()
        xf(c,INK_FIVE*UNIT,.0,1.,-90.)
        text(c,'5',0.,0.,.842*UNIT,WHITE,'Heavy',-.009,.5,.5)
        c.restore()
        c.restore()
    c.restore()
def answer(c,t):
    c.clear(color(PAPER))
    if t<6.48:turn(c,t)
    else:
        pressure(c,t)
        if t>=10.82:
            for j,(s,x,y,h) in enumerate([('I see',86.,222.,218.),('it.',83.,514.,238.)]):
                p=arrival(t,10.922+.174*j,11.488+.15*j,3.3)
                rectclip(c,35.,y-14.,662.,h+43.)
                text(c,s,x,y+345.*(1.-p),h,BLACK,'Semibold',-.033)
                c.restore()
if __name__=='__main__':
    folder=S/'solve-a';folder.mkdir(exist_ok=True)
    for i,t in enumerate((6.41,6.51,7.114,7.296,7.52,7.818,8.6,8.92,9.228,9.57,9.8,10.15,10.30,10.42,10.51,10.627,10.73,10.84,10.975,11.1,11.24,11.32,11.45,11.85)):
        s,c=sheet(640)
        answer(c,t)
        encode(folder/f'{i}.png',pixels(s))
