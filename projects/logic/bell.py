"""The hero bicycle bell with a spring striker and independent tuned shell."""
from brand import *
from clockwork import *
from enamel import PLATES,ANGLE,R
SAMPLE=sk.SamplingOptions(sk.FilterMode.kLinear)
@memo(None)
def asset(name):
    file=CACHE/(name+'.png')
    im=sk.Image.open(str(file))
    return im.makeRasterImage()
def image(c,im,x,y,w,h,alpha=1.):
    if alpha<=0 or w<=0 or h<=0:return
    c.drawImageRect(im,rect(x,y,w,h),SAMPLE,pen(IVORY,alpha))
def plate(c,name,alpha=1.):
    x,y,w,h=PLATES[name]
    image(c,asset(name),x,y,w,h,alpha)
def pm(c,x,y,rx,ry,h,colors,bottom,gloss=.18):
    # A machined cylinder with its lathe axis in the vertical image plane.
    oval(c,x,y+h,rx,ry,bottom)
    q=sk.Path().moveTo(x-rx,y)
    q.lineTo(x-rx,y+h)
    q.cubicTo(x-rx,y+h+.552*ry,x-rx*.552,y+h+ry,x,y+h+ry)
    q.cubicTo(x+rx*.552,y+h+ry,x+rx,y+h+.552*ry,x+rx,y+h)
    q.lineTo(x+rx,y)
    q.close()
    c.drawPath(q,pen(shader=linear(x-rx,y,x+rx,y,colors)))
    oval(c,x,y,rx,ry,s=linear(x-rx,y,x+rx,y,colors))
    oval(c,x,y,rx,ry,IVORY,gloss)
    arc_mask=sk.Path().moveTo(x-rx,y)
    arc_mask.cubicTo(x-rx,y+ry*.552,x-rx*.552,y+ry,x,y+ry)
    arc_mask.cubicTo(x+rx*.552,y+ry,x+rx,y+ry*.552,x+rx,y)
    c.drawPath(arc_mask,pen(IVORY,gloss*2,1.15))
def linear(x,y,a,b,colors):
    if isinstance(colors[0],int):return sk.GradientShader.MakeLinear([(x,y),(a,b)],[ink(k) for k in colors])
    return stops(x,y,a,b,colors)
METAL=[(0,0x58596b),(.035,0x161624),(.122,0xb6b8bf),(.17,0xfefdfa),(.28,0xb5b3b0),(.38,0x5e616a),(.50,0x2d303a),(.68,0x85848a),(.73,0x30333e),(.88,0xe3e6ee),(.925,0xfafefe),(.96,0x56545b),(1,0x242932)]
RUBBER=[0x15161e,0x0d0e17,0x262933,0x393b44,0x191b22,0x101218,0x10111a,0x181821,0x333743,0x101117]
def allen(c,x,y,r,bore=1.,warm=0):
    loc(c,x,y,r/22.)
    disc(c,.15,1.5,23,0x03040c,.68,0,1.55)
    disc(c,0,0,22,s=gr(-13,-16,9,15,0xc0c0c6,0x292a32))
    disc(c,0,0,20.5,0x131520)
    disc(c,0,0,18.55,s=linear(-4,-18,8,18,[0x868890,0xebedf2,0x323640,0x818286,0x31343b,0x6a6d77]))
    disc(c,0,0,17.1,s=linear(-13,-9,12,16,[0xabb0b5,0x45495b,0x888d92,0xb4b3b9,0x646570]))
    disc(c,0,0,16.75,W,.28,.65)
    if warm:disc(c,0,0,16.5,RED,warm)
    points=lambda d:[(d*cos(i*pi/3+.14),d*sin(i*pi/3+.14))for i in range(6)]
    path(c,points(10.3*bore),0,0xe2e1da,.7,True)
    path(c,points(9.7*bore),0,0x080a13,1.,True)
    path(c,[(x,y+1.5)for x,y in points(7.7*bore)],0,0x12141d,1.,True)
    p=points(9.5*bore)
    path(c,[p[1],p[2],p[3],(-5,5),(5.4,6.8)],0,0x606471,.55)
    c.restore()
def clamp(c):
    # The compressed band partly occludes the handlebar. A loose cable runs behind it.
    rr(c,-65,135,130,137,21,0x010209,.67,0,4.7)
    stops_band=[(0,0x11131b),(.01,0x858992),(.035,0x171820),(.106,0x2f3035),(.22,0x15171d),(.30,0x292c33),(.35,0x181a20),(.44,0x0c0d13),(.65,0x1e1f29),(.74,0x171720),(.80,0x292b34),(.89,0x10121a),(.985,0x05050d),(1,0x1e202d)]
    rr(c,-59,127,118,152,5,s=stops(0,127,0,279,stops_band))
    rr(c,-57.5,129,115,148,5,s=stops(-57,0,57,0,[(0,W,.19),(.03,W,0),(.06,W,.05),(.58,W,0),(.965,W,0),(1,W,.16)]))
    for k in (-54,53):
        rr(c,k,133,2,142,1,0x02030a,.7)
        rr(c,k+1.7,134,1,141,.5,W,.18)
    rr(c,-46,112,92,87,9,s=linear(-44,115,44,115,RUBBER))
    rr(c,-51,132,102,107,18,s=gr(0,132,0,239,0x292a37,0x0c0e18))
    rr(c,-50,134,100,103,17,0x13141e)
    rr(c,-48,137,96,98,15,s=linear(-33,137,-26,235,[0x12131a,0x1f202a,0x171820,0x101019]))
    for x in (-37,37):
        line(c,x,151,x,218,1.25,0x090916)
        line(c,x+.8,151,x+.8,218,.8,W,.05)
    allen(c,0,198,23,.94,.06)
    pm(c,0,78,43,9,44,METAL,0x171920,.04)
    pm(c,0,98,57,10,19,RUBBER,0x0c0e15,.06)
    for dx in [-16,0,16]:
        rr(c,dx-2,111,4,10,1,0x090a11,.5)
    oval(c,0,104,75,15,0x01020a,.68,0,8)
def stem(c):
    # Rubber gasket, extruded receiver and the annular lower lip.
    pm(c,0,24,124,23,57,RUBBER,0x070916,.045)
    pm(c,0,28,199,33,23,[0x090910,0x13141e,0x222531,0x0a0a13,0x1b1b23,0x11121d],0x090912,.05)
    pm(c,0,20,255,48,18,RUBBER,0x070812,.04)
    pm(c,0,19,269,51,7,[0x080913,0x15161f,0x030510,0x181820],0x060713,.025)
    pm(c,0,16,273,54,4,METAL,0x414347,.055)
    # Ground shadow from the mechanical collar.
    c.save();mask(c,-43,73,86,35)
    oval(c,-4,80,69,12,0x000106,.55,0,5);c.restore()
def crown(c):
    oval(c,0,-203,68,12,DEEP,.50,0,5.6)
    oval(c,0,-205,48,10,0x3f0710,.56,0,2.4)
    pm(c,0,-216,44,9,9,RUBBER,0x070810,.06)
    pm(c,0,-218,41,9,3,METAL,0x41231d,.05)
    pm(c,0,-230,37.5,8,12,RUBBER,0x080810,.09)
    oval(c,0,-230,36.8,7.4,0x23252f)
    oval(c,0,-231,32,5.5,s=gr(0,-235,0,-225,0x313342,0x191a20))
    for j in range(21):
        a=pi*(j+.5)/21
        x=37*cos(a);y=8*sin(a)
        line(c,x,y-229,x,y-219,.9,0x05060d,.6)
        line(c,x+1,y-229,x+1,y-221,.6,W,.14)
    oval(c,0,-232,25,4.5,0x12131d)
    oval(c,0,-233,23,4,s=linear(-19,-237,17,-229,METAL))
    path(c,[(-12,-233.),(-7,-235),(6,-235.1),(12,-233),(6,-231.2),(-6,-231)],0,0x16151e)
def angle_strike(t):
    if t<19:return 12+27*soft(t,3,19)
    if t<28:return 39*(1-u(t,19,28)**2.7)
    if t<43:return 25*sin(pi*u(t,28,43))**.82
    return 12+13*sin((t-43)*.45-.83)*exp(-(t-43)*.15)-2.4*exp(-(t-43)*.18)
def striker(c,angle,ball=True):
    # The hammer travels on a radius measured from the steel pivot.
    rr(c,165,27,90,67,24,s=linear(171,36,223,105,[0x10111a,0x242734,0x0a0a15]))
    loc(c,222,55,1,angle)
    path(c,[(0,0),(13,9),(68,11,101,9,153,-2),(163,9),(99,27),(57,36),(9,35),(-7,25)],0,s=linear(70,0,70,37,[0x52525d,0x14151d,0x0b0c14,0x1c1e26]))
    line(c,74,15,143,3,1.2,0x878b92,.36)
    loc(c,149,2,1,-13)
    rr(c,-13,-10,79,31,9,s=linear(0,-10,0,20,[0x636672,0x232531,0x12141d,0x080912,0x30313e]))
    rr(c,-4,-9,66,8,4,0x2f313b)
    for x in range(-1,62,5):
        line(c,x,-8,x+.6,.3,1.55,0x080910)
        line(c,x+1.8,-9,x+2,-1,.7,0x5f6068)
    c.restore()
    # Bent wire and compression spring with its own inset split.
    line(c,0,0,82,-135,12,0x05060e)
    line(c,1,0,83,-135,8,0x56575f)
    line(c,2,0,84,-135,2.3,0xf9f8ee)
    for j in range(13):
        x=19.5+j*3.65;y=-31-j*5.96
        path(c,[(x-9,y-4),(x-2,y-7,x+10,y-2,x+10,y+6)],6,0x10111a)
        path(c,[(x-9,y-4.8),(x-2,y-7.5,x+10,y-3,x+10,y+5)],3,0x51525a)
        line(c,x-4,y-5,x+2.7,y-3.1,1.6,0xf6f5eb,.75)
    if ball:
        loc(c,81.4,-135)
        plate(c,'ball')
        c.restore()
    c.restore()
    disc(c,222,55,34,0x111219)
    disc(c,222,55,32,s=gr(200,20,239,69,0x575964,0x10111c))
    disc(c,222,55,29,s=gr(204,38,243,79,0x1f2029,0x111219))
    allen(c,222,55,16,.91)
def rod(c):
    path(c,[(-1420,-15),(-900,129,-482,167,-175,360),(31,493,317,517,660,534)],20,0x0a0b14)
    path(c,[(-1420,-18),(-900,126,-482,164,-175,357),(31,490,317,514,660,531)],6,0x22232f)
    path(c,[(-1420,-21),(-900,123,-482,161,-175,354),(31,487,317,511,660,528)],1.9,0x494956)
    plate(c,'rod')
    # Red reflection cast on the chrome beneath the bell.
    c.save();mask(c,-345,135,704,135)
    loc(c,0,165,1.,0,.18)
    bloom(c,0,0,326,0x991015,.37)
    c.restore();c.restore()
def imprint(draw,x,y,w,h,z=2):
    # Accumulate the tiny machining and studio gradients once in premultiplied
    # subpixels. Keep each element on its own plate for the linkage animation.
    surface=sk.Surface(w*z,h*z)
    c=surface.getCanvas()
    c.clear(0);c.scale(z,z);c.translate(-x,-y)
    draw(c)
    return surface.makeImageSnapshot(),x,y,w,h
@memo(None)
def mount():
    def grip(c):
        rod(c)
        clamp(c)
    return imprint(grip,-850,-5,1700,513)
@memo(None)
def gasket():
    return imprint(stem,-291,-55,582,181,3)
@memo(None)
def screw():
    return imprint(crown,-95,-249,190,82,3)
def ring_wave(t):
    def mode(a):
        if t<a:return 0
        d=t-a
        return exp(-.23*d)*sin(d*1.41)
    return mode(28)+1.2*mode(43)
def assembled(c,t,bar=True,drop=0.,speed=0.,sink=0.,hammer_ball=True,arm=1.):
    if bar and drop<302:
        loc(c,0,drop)
        if speed>5.:
            # Expose only the departing bar. Motion in its own axis leaves the enamel sharp.
            fx=sk.ImageFilters.Blur(.12,speed*.095,sk.TileMode.kDecal)
            c.saveLayer(rect(-1180,-400,2290,1200),sk.Paint(ImageFilter=fx))
        image(c,*mount())
        if speed>5.:c.restore()
        c.restore()
    elif not bar:clamp(c)
    image(c,*gasket())
    if arm>.01:
        loc(c,222,55,arm)
        c.translate(-222,-55)
        striker(c,angle_strike(t),hammer_ball)
        c.restore()
    k=ring_wave(t)
    loc(c,-2.5*k,-1.85*k,1.,k*.47)
    plate(c,'cap')
    if sink<.998:
        loc(c,0,-203,1.,0,1.-sink)
        c.translate(0,203)
        image(c,*screw())
        c.restore()
    c.restore()
def bell_pose(t):
    return 920+32*soft(t,0,27)+8*soft(t,29,60),521+21*soft(t,0,32),1.485-.055*soft(t,12,44),-5.8+3.1*soft(t,0,34)+2.7*soft(t,33,62)
def reveal(c,t):
    c.clear(ink(PAPER))
    loc(c,*bell_pose(t));assembled(c,t);c.restore()
if __name__=='__main__':
    f=int(sys.argv[1])if len(sys.argv)>1 else 28
    show(lambda c:reveal(c,f),f'bell-{f}.png')

