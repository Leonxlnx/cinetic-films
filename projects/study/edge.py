"""Once found, the length itself can be typed."""
from measure import *
from conversation import hit,text_at
import chat
START=36.404
CONFIRM=38.4
STUDENT=chat.SOLVE
BEGIN='I see it.'
KEYS=[(2241,' '),(2244,'T'),(2246,'he '),(2250,'hy'),(2253,'po'),(2257,'te'),
      (2260,'nu'),(2263,'se '),(2268,'i'),(2272,'s '),(2304,'5'),(2314,'.')]
assert BEGIN+''.join(a for _,a in KEYS)==STUDENT
X_A=591.
Y_A=472.
EM_A=63.
SP_A=-.017
U_A=1.5455
MID=(307.+X_A+width(STUDENT,EM_A,'Text',SP_A))*.5
BASE=(MID,Y_A)
PIVOT=FOUR_POSE
CNT_X,CNT_Y=four_xy(*FIVE_ORIGIN)
SHAPE_K=FOUR_SCALE
TURN=-degrees(atan2(4.,3.))
SPAN=170.
@lru_cache(None)
def foot():
    # Intersect 0.8x + 0.6y = 516 with the outer horizontal strokes.
    # Keep the inner triangle clean when its ruled surface moves away.
    return polygon([(645.,0.),*FOUR_RING[1:9],(29.25,821.),(165.,640.),
                    (525.,640.),(525.,160.)])
def heel(c,x,y):
    # The outer 29.25 units of the lower edge belong to the side that
    # moves left. The edge has eighteen individual layers. A flat ramp
    # ends up about 2.7 units short between successive layers.
    xf(c,ORIGIN[0]+x,ORIGIN[1]+y,FOUR_SCALE)
    top=821.;pitch=1.95;height=1.01
    start=top-.6
    tip=29.25+pitch+.75*height+.5-.6*pitch/height
    q=polygon([(-2.,start),(tip,start),(tip+19*pitch,start+19*height),(-2.,start+19*height)])
    c.clipPath(q,doAntiAlias=True)
    for j in range(18,0,-1):
        shade=tint(0x121314,0xADAFB1,(j/18.)**1.4)
        c.drawRect(rect(pitch*j,top+j*height-27.,42.,27.),paint(shade))
    c.restore()
def local_word(s,pre=''):
    p=textshape(s,'Text',SP_A)
    x=X_A+(width(pre,EM_A,'Text',SP_A)+SP_A*EM_A if pre else 0.)
    return transform(p,960.+U_A*(x-MID),540.+.367*EM_A*U_A,U_A*EM_A/2048.)
LAST=local_word('5',STUDENT[:-2])
def locate(q):
    x,y,a,b=boxshape(q)
    return x+a*.5,y+b*.5,a,b
ZX,ZY,ZW,ZH=locate(LAST)
CARET=960.+U_A*(chat.after(STUDENT[:-1])-MID)
@lru_cache(None)
def phrase():
    output=[]
    for i,(s,x,y,h) in enumerate([('I see',86.,222.,218.),('it.',83.,514.,238.)]):
        a=fitted(s,x,y,h=h,k='Semibold',ls=-.033)
        b=local_word(s,'I see ' if i else '')
        if not a.isInterpolatable(b):raise ValueError(s)
        output.append((a,b))
    return output
def phrases(t):
    for i,(a,b) in enumerate(phrase()):
        ratio=ease(t,36.443 if i else 36.482,37.344 if i else 37.333,1.683)
        p=sk.Path()
        if not a.interpolate(b,1.-ratio,p):raise ValueError(i)
        if i:
            # The dot clears the last e before its stem rises. The two
            # baselines then meet at the left of the student's reply.
            left=ease(t,36.437,37.094,1.663)
            down=ease(t,36.786,37.336,1.573)
            dx=(locate(b)[0]-locate(a)[0])*(left-ratio)
            dy=(locate(b)[1]-locate(a)[1])*(down-ratio)
        else:
            dx=19.*sin(pi*ratio)
            dy=-39.*sin(pi*ratio)
        yield transform(p,dx,dy)
@lru_cache(None)
def diagonal():
    # Intersections of v=90 with the top and the lower crossbar. The
    # ruled triangle stays on the right, with no second printed edge on
    # the left as the cut opens.
    return polygon([(0.,560.),(420.,.0),(645.,.0),(29.25,821.),(.0,821.)])
def offcut(c,u0,u1,sx,sy):
    # The two transverse cuts meet a single unbroken diagonal. All the
    # print remains in the same local coordinates as the original face.
    xf(c,CNT_X+sx,CNT_Y+sy,SHAPE_K,TURN)
    c.clipRect(rect(u0,-125.,u1-u0,250.),doAntiAlias=True)
    c.rotate(-TURN);c.translate(-FIVE_ORIGIN[0],-FIVE_ORIGIN[1])
    q=diagonal()
    c.drawPath(q,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    facets(c,LAST_FACE,mask=q)
    c.restore()
def divide(c,t):
    a=ease(t,36.462,37.175,1.659)
    b=ease(t,36.549,37.021,1.673)
    d=ease(t,36.626,37.099,1.666)
    if b<1.:heel(c,-609.*b,812.*b)
    if a<1.:
        x,y,u,theta=PIVOT
        aperture(c,x+1440.*a,y+1080.*a,u,theta,outline=foot())
    if b<1.:offcut(c,-1276.,-SPAN+1.27,-609.*b,812.*b)
    if d<1.:offcut(c,SPAN-1.27,1344.,609.*d,-812.*d)
def entry(t):
    return hermite(t,[
        (36.613,7.99),(36.794,5.403),(36.987,3.187),(37.168,2.043),(37.333,U_A)])[0]
def school(c,t):
    if t<36.671:
        c.clear(color(tint(PAPER,WHITE,ramp(t,36.462,36.671))))
        return
    c.clear(color(chat.WEB))
    k=entry(t)
    frame(c,960.,540.,k,BASE)
    f=hit(t)
    cur=1. if 2304<=f<2336 else 0.
    words=BEGIN+text_at(f,KEYS) if t>=37.348 else ''
    chat.field(c,words,True,cur,.0,False,True,1.-ramp(k,2.526,3.26))
    c.restore()
def token(t):
    # World centre, inclination, height of the travelling 5, and the
    # horizontal and vertical extents of the enclosing strip.
    return hermite(t,[
        (36.626,CNT_X,CNT_Y,TURN,.842*PIVOT[2],SPAN*SHAPE_K,90.*SHAPE_K),
        (36.794,CNT_X+28.*SHAPE_K,CNT_Y-16.*SHAPE_K,-48.,104.*SHAPE_K,161.8*SHAPE_K,89.9*SHAPE_K),
        (37.125,1448.,364.,-21.4,145.,164.,105.),
        (37.382,1594.,354.,-8.6,141.,122.,95.),
        (37.653,1729.,361.,-5.,126.,89.,87.),
        (37.937,1794.,418.,-1.42,103.,67.,75.),
        (38.204,ZX,ZY,.0,ZH,25.45*U_A,38.*U_A),
        (CONFIRM,ZX,ZY,.0,ZH,25.45*U_A,38.*U_A)])
@lru_cache(None)
def figures():
    a=fitted('5',0.,0.,h=1.,k='Heavy',ls=-.009,ax=.5,ay=.5)
    b=fitted('5',0.,0.,h=1.,k='Text',ls=SP_A,ax=.5,ay=.5)
    if not a.isInterpolatable(b):raise ValueError('5')
    return a,b
def key(c,t):
    x,y,theta,h,u,v=token(t)
    q=ease(t,37.128,38.163,1.792)
    r=ease(t,38.163,CONFIRM,1.492)
    dark=ramp(t,37.092,38.142)
    a,b=figures()
    mark=sk.Path()
    if not a.interpolate(b,1.-q,mark):raise ValueError('5')
    mark=transform(mark,0.,0.,h)
    xf(c,x,y,1.,theta)
    plate=sk.Path()
    left=mix(-u,CARET-ZX-2.5*U_A,r)
    right=mix(u,CARET-ZX+2.5*U_A,r)
    base=r*(540.-ZY)
    plate.addRect(rect(left,base-v,right-left,2.*v))
    c.drawPath(mark,paint(chat.TYPE))
    sx=u/SPAN;sy=v/90.
    grad=gradient([(-180.2*sx,-183.6*sy),(39.*sx,612.*sy)],
                  [tint(0x2B2C2F,chat.TYPE,dark),tint(0x000001,chat.TYPE,dark)])
    c.drawPath(plate,grad)
    setclip(c,plate)
    finish=1.-ramp(t,36.69,37.079)
    if finish>0.:
        # The little strip still has the same cuts as the original 4.
        c.save()
        c.scale(sx,sy);c.rotate(-TURN);c.translate(-FIVE_ORIGIN[0],-FIVE_ORIGIN[1])
        facets(c,LAST_FACE,strength=finish)
        c.restore()
    c.drawPath(mark,paint(WHITE))
    c.restore();c.restore()
def response(c,t):
    school(c,t)
    if t<36.462:
        # Keep the intact outline until the actual cut. Avoid drawing two
        # antialiased copies of the same inner edge while it is stationary.
        pressure(c,12.4)
    if t<37.348:
        for glyph in phrases(t):
            c.drawPath(glyph,paint(tint(BLACK,chat.TYPE,ramp(t,36.514,37.291))))
    if t<36.462:return
    if t<37.176:divide(c,t)
    if hit(t)<2304:key(c,t)
