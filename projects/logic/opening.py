"""0:00–0:07. A real, struck profile is the join into the live instrument."""
from instrument import *
from bell import assembled,bell_pose,angle_strike
def curve(a,b,c,d,k):
    p=1-k
    return tuple(p**3*u+3*p*p*k*v+3*p*k*k*w+k**3*z for u,v,w,z in zip(a,b,c,d))
def bell_dot(t):
    x,y,z,d=bell_pose(t)
    angle=radians(angle_strike(t))
    x0=222+81.4*cos(angle)+135*sin(angle)
    y0=55+81.4*sin(angle)-135*cos(angle)
    return x+(x0*cos(radians(d))-y0*sin(radians(d)))*z,y+(x0*sin(radians(d))+y0*cos(radians(d)))*z
def print_shell(c,x,y,width,h,lip,col=RED,edge=0.):
    if width<1 or h<1:return
    loc(c,x,y)
    a=width*.5
    k=.55228475
    r=min(edge,h*.42,a*.42)
    p=sk.Path().moveTo(-a+r,0)
    if r:p.quadTo(-a,0,-a,-r)
    p.cubicTo(-a,-r-k*(h-r),-k*a,-h,0,-h)
    p.cubicTo(k*a,-h,a,-r-k*(h-r),a,-r)
    if r:p.quadTo(a,0,a-r,0)
    p.cubicTo(a-r,k*lip,k*(a-r),lip,0,lip)
    p.cubicTo(-k*(a-r),lip,-a+r,k*lip,-a+r,0)
    p.close()
    c.drawPath(p,pen(col))
    c.restore()
def wordsizes():
    left='Make a'
    right='sing.'
    return widths(left,74)[0],widths(right,74)[0],widths('bike bell',74)[0]
def slot_pose(t):
    l,r,q=wordsizes()
    x=960+(l-r)/2
    slotw=between(125,q,pwr(t,87,105))
    return x,slotw
def inline(c,t):
    # The flanking words share one baseline. The measured opening is already
    # large enough to hold 'bike bell' when its two groups take the silhouette.
    l,r,q=wordsizes()
    x,w=slot_pose(t)
    enter=lift(t,75,92,3.)
    d=65*(1-enter)
    if enter>0:
        c.save();mask(c,320,460,x-w/2-332,170)
        copy(c,'Make a',x-w/2-25+d,540,74,INK,490,enter,align=1,base=562)
        c.restore()
        c.save();mask(c,x+w/2+12,460,1000,170)
        copy(c,'sing.',x+w/2+25-d,540,74,INK,490,enter,align=0,base=562)
        c.restore()
    if t<117:
        scale=pwr(t,58,84,1.91)
        bx,by,z,rot=bell_pose(min(62,t))
        width=between(568*z,118,scale)
        y=between(by,545,scale)
        cx=between(bx,x,scale)
        lip=between(74*z,0.,scale)
        h=between(217*z,63,scale)
        # Compress the bell into an underline. Its dot springs up to the i in bike.
        if t<113:
            flatten=pwr(t,90,100,1.55)
            diminish=1.-soft(t,103,112)
            print_shell(c,cx,between(y,579,flatten),between(width,q,flatten)*diminish,
                        between(h,7,flatten)*diminish,lip+2.1*flatten)
        if t<107:
            k=soft(t,51,83)
            start=bell_dot(min(t,51))
            dx,dy=curve(start,(1495,430),(1185,851),(x,573),k)
            rr0=between(36*z,15.,k)
            j=pwr(t,91,107,1.38)
            right=x-q*.5+44.797
            dx,dy=curve((dx,dy),(x-30,579),(right-11,481),(right,512.87),j)
            disc(c,dx,dy,between(rr0,4.2,j),shade(INK,RED,soft(t,51,72)))
def center_words(c,t):
    x,w=slot_pose(t)
    move=pwr(t,135,151,1.78)
    for j,s in enumerate(['bike','bell']):
        arrive=lift(t,98+j*2,107+j*5,2.3)
        if arrive<.003:continue
        txt=('Bike' if t>=148 else 'bike') if j==0 else 'bell'
        z=between(74,54,move)
        gap=between(20,14.4,move)
        length=widths('Bike' if t>=148 else 'bike',z)[0]+widths('bell',z)[0]+gap
        x0=between(x,960,move)-length*.5
        px=x0+(widths('Bike' if t>=148 else 'bike',z)[0]+gap if j else 0)
        base=between(562,293,move)
        c.save()
        mask(c,px-2,base-z-4,widths(txt,z)[0]+6,z+12)
        baseline=base+55*(1-arrive)
        if j==0 and t<107:
            # At 74 px the shaped i has a 40.626–48.988 by −53.28–−44.918 dot.
            # Withhold it until the traveling striker has taken that exact seat.
            c.clipRect(rect(px+38.5,baseline-55.6,13.,12.8),sk.ClipOp.kDifference,False)
        copy(c,txt,px,540,z,shade(RED,IVORY,soft(t,143,151)),490,arrive,align=0,base=baseline)
        c.restore()
def physical(c,t,alt=False):
    c.clear(ink(PAPER))
    if t<48:
        loc(c,*bell_pose(t))
        assembled(c,t)
        c.restore()
        return
    if t<68:
        # Strike-side takeover. A separate downward release lets the grip leave in full.
        slip=max(0.,(t-51)/8.)
        d=450*slip**2.25
        v=450*2.25*slip**1.25/8.
        # Retract the thumb piece into the expanding contact. Its far corner
        # clears the moving edge before the pivot disappears at frame 52.
        arm=1.-soft(t,50,53)
        loc(c,*bell_pose(t))
        assembled(c,t,True,0. if alt else d,0. if alt else v,soft(t,48,54),arm=arm)
        c.restore()
        c.save()
        xx,yy=bell_dot(48)
        r=1835*pwr(t,47,68,1.58)
        if alt:
            # The entire grip clears under a single matched curve, the rest from the striker.
            b=sk.Path().addCircle(xx,yy,r)
            h=720*soft(t,49,60)
            b.addOval(rect(-305,1150-h,2490,1120))
            c.clipPath(b,doAntiAlias=True)
        else:c.clipPath(sk.Path().addCircle(xx,yy,r),doAntiAlias=True)
        # A single incoming paint coat avoids a paper hairline across the enamel.
        c.saveLayer(rect(-2,-2,1924,1084),None)
        rr(c,-1,-1,1922,1082,0,PAPER)
        inline(c,t)
        c.restore()
        c.restore()
        return
    inline(c,t)
def intro(c,t,alt=False):
    if t<155:
        physical(c,t,alt)
    else:c.clear(ink(INK))
    if t<136:
        if t>=96:center_words(c,t)
        return
    if t<155:
        # The period at the end of "sing." opens the sampler.
        ox,ow=slot_pose(t)
        x=ox+ow/2+25+wordsizes()[1]-6
        k=pwr(t,136,155,1.7)
        radius=6+1500*k
        c.save()
        c.clipPath(sk.Path().addCircle(x,556,radius),doAntiAlias=True)
        rr(c,-1,-1,1922,1082,0,INK)
        capture(c,t,1,False)
        c.restore()
        center_words(c,t)
    elif t<194:
        capture(c,t,1,False)
        center_words(c,t)
    elif t<217:
        k=pwr(t,194,217,1.75)
        menu(c,t,k,1,INK,IVORY,RED)
        a=1.-soft(t,194,205)
        if a>0:capture(c,t,a,False,nav=False)
        copy(c,'Bike bell',960,275-18*k,54-11*k,IVORY)
        pitch_play(c,t,0,True,soft(t,200,215),True)
        transfer(c,t)
    else:pitch_play(c,t)
def proof_alt(c,t):
    intro(c,t,True)
@memo(None)
def arch_curve():
    x=np.linspace(0,1,426)
    pk=wavepeaks(426,START,END)
    arc=np.sqrt(1.-(x*2-1)**2)
    return x,np.float32(pk),arc
def transfer(c,t):
    # Interpolate the actual sample envelope into the bell's vector profile.
    k=pwr(t,194,217,1.82)
    L=240+1440*START/REC_SEC
    width=1440*(END-START)/REC_SEC
    x,y,w,h=DIMES[0]
    cx,cy=curve((L+width/2,533),(880,513),(626,606),(x,y),k)
    W0=between(width,w,k)
    a,peaks,arc=arch_curve()
    X=cx+W0*(a-.5)
    bottom=cy+165*peaks*(1-k)
    top=cy-165*peaks*(1-k)-h*k*arc
    vertices=np.column_stack((np.r_[X,X[::-1]],np.r_[top,bottom[::-1]]))
    p=sk.Path()
    p.addPoly([sk.Point(*v)for v in vertices.tolist()],True)
    c.drawPath(p,pen(RED))
    j=lift(t,201,216)
    if j:
        disc(c,cx+W0*.5*(1-j),between(cy+78,cy+21,j),21*j,RED)
if __name__=='__main__':
    f=int(sys.argv[1])
    show(lambda c:intro(c,f),f'intro-{f}.png')
