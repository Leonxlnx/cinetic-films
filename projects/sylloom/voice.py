"""The result is a short typographic performance, recorded in four parts.

The gesture at the center of the film has this sequence
beat 1 → it (kick), beat 2 → Play (clap), the and → a,
beat 3 → gain, sustained until the next bar.
"""
from editor import *
from sentence import *
from song import bar,silky,half_beat
from stress import middle
from weave import cross_section,fabric

@dataclass(frozen=True)
class Stock:
    paper: str
    letter: str
    kick: str
    clap: str
    tip: str

NIGHT=Stock(INK,SNOW,LILAC,YOLK,CLAY)
DAY=Stock(LIGHTBG,INK,PURPLE,'ae4b09',YOLK)
IRIS=Stock(LILAC,INK,PURPLE,MULBERRY,YOLK)
OCHRE=Stock(YOLK,INK,ORCHID,'762e36',CLAY)

def s_bend(c,p,x,y,w,a,col,width,alpha=1):
    if alpha<.001 or width<.25:return
    q=curve((x-w,y),(x-w*.37,y,x-w*.42,y-a,x,y-a),(x+w*.42,y-a,x+w*.37,y,x+w,y))
    line(c,q,col,width,alpha)

def drum(c,p,t,k,col,accent,depth=1,show=True):
    # The crest actually smacks the bottom of the t. The tops of the
    # i and t rebound together, not as separate scaled copies.
    z=p.computeTightBounds();x=z.centerX();y=z.bottom()
    d=t-k
    h=z.height()
    active=plateau(d,-13,-4,9,24)
    if active>.001 and show:
        stroke=h*.082*active
        ay=h*knots(d,(-14,1.58),(-5,1.07),(0,.44),(6,.72),(16,.56),(24,.50))
        r=h*knots(d,(-14,.23),(0,.87),(9,1.83),(24,.08))
        amp=ay-h*knots(d,(-14,1.58),(-5,.65),(0,.111),(6,.28),(16,.48),(24,.50))
        s_bend(c,p,x,y+ay,r,amp,accent,stroke)
        if -6<d<11:
            w=.45*h*beat(d,0,6,11)
            s_bend(c,p,x,y+ay+h*.17,w,.28*amp,accent,stroke*.32,beat(d,0,6,11))
    kick(c,p,t,k,col,accent,depth)

def hands(c,p,t,k,col,accent,depth=1,show=True):
    # The two sides of the actual character spacing close on one frame.
    d=t-k
    z=p.computeTightBounds();h=z.height()
    x=split_gap(p)
    if show and -13<d<17:
        a=plateau(d,-12,-6,3,14)
        approach=knots(d,(-13,1.1),(-6,.66),(0,0),(6,.11),(17,.07))
        rise=knots(d,(-13,-.18),(-5,.07),(0,.015),(9,-.14),(17,-.07))
        w=knots(d,(-13,.05),(-5,.34),(0,.335),(7,.41),(17,0))*h
        for side in (-1,1):
            sx=x+h*approach*side
            y=z.bottom()+h*.454+h*rise
            z0=h*knots(d,(-13,.05),(-5,.08),(0,.32),(6,.20),(16,0))
            with local(c,sx,y,side,1):
                q=curve((0,0),(.26*w,0,.2*w,-z0,.52*w,-z0),(.82*w,-z0,.77*w,0,w,0))
                line(c,q,accent,h*.071*a,a)
    clap(c,p,t,k,col,accent,depth)

def hold_pose(d,extent):
    gate=plateau(d,11,22,31,44)
    gap=gate*extent
    tension=unit(d,12,43)
    twist=knots(d,(4,.34),(16,.52),(28,1.03),(38,.74),(46,.14))
    shear=(37*sin(2*pi*tension)+21*sin(pi*tension))*gate
    spread=1+.205*gate
    return gap,tension,twist,shear,spread

def held(c,p,size,t,k,stock,extent,phase=0,style=0):
    # The graphic duration is exactly two beats long, with a much shorter
    # opening in which the silk is exposed. Hold the clear ink at either end.
    d=t-k
    cut=-.206*size+.002
    strokes=cross_section(p,cut)
    gap,tension,twist,shear,spread=hold_pose(d,extent)
    pulse=plateau(d,-3,0,10,19)
    inkcol=blend(stock.letter,stock.kick,pulse)
    if d>33:inkcol=blend(inkcol,stock.kick,plateau(d,33,45,51,58)*.64)
    if gap>.9:
        fabric(c,p,strokes,cut,gap,inkcol,twist,phase+tension*.37,shear,spread,style=style)
    else:
        z=p.computeTightBounds()
        press=beat(d,0,4,9)
        mod(c,p,0,-z.height()*.037*press,1+.019*press,1+.081*press,col=inkcol)

def live(c,t,cue,first='Play',tail='again',stock=NIGHT,size=201,extent=375,style=0,center=(960,540),smile=0,first_in=0):
    actor=bar(first,tail,size)
    L=actor.line
    p0,p1,p2,p3=actor.pieces
    C,P,A,G=phrase_frames(cue)[:4]
    # The prepared offbeat and move-aside stay within the phrase's
    # original balance. The other syllables never lose their bearings.
    lift=beat(t,A,7,12)
    strain=plateau(t,G+9,G+17,G+34,G+43)
    gap=43*strain
    short=knots(t-A,(-12,0),(-5,1),(3,.78),(11,0))
    lead=short*(19 if tail=='again' else 28)
    x,y=L.origin(*center)
    with local(c,x,y):
        with local(c,-gap*.46-lead*.46,0):
            hands(c,p0.path,t,P,stock.letter,stock.clap,1.06,True)
            drum(c,p1.path,t,C,stock.letter,stock.kick,.99)
        with local(c,-gap*.46+lead*.32,0):
            half_beat(c,p2.path,t,A,stock.letter,stock.clap,1.25)
        with local(c,gap*.54+lead*.77,0):
            held(c,p3.path,L.size,t,G,stock,extent,smile,style)

def collect(c,t):
    # The last two syllable bars empty toward the optical center. In
    # parallel the two words that already have instruments enter from left.
    if t<1390:middle(c,t)
    else:wash(c,INK)
    if t<1374:return
    actor=bar('Play','again',201)
    L=actor.line
    rise=u(t,1374,1390)
    x,y=L.origin()
    for i,elem in enumerate(actor.pieces):
        with local(c,x,y):
            if i==0:breath(c,elem.path,t,1387,SNOW,YOLK,0)
            if i==1:
                if t<1387:breath(c,elem.path,t,1387,SNOW,LILAC,1)
                else:drum(c,elem.path,t,f(48),SNOW,LILAC,.99)
            if i>=2:
                k=unit(t,1375+i,1389+i)
                a=biased(k,0,1,.43)
                z=elem.path.computeTightBounds()
                l0=timeline_x(1.5 if i==2 else 2)+(76 if i==2 else 104)
                du=(l0-z.centerX()-x)*(1-a)
                dv=(70 if i==2 else 215)*(1-a)
                s=.28+.72*a
                col=blend(YOLK if i==2 else LILAC,SNOW,a)
                mod(c,elem.path,du,dv,s,s,col=col,alpha=clamp(2*k))

def solo(c,t):
    if t<1392:
        collect(c,t)
    else:
        wash(c,INK)
        live(c,t,48,extent=368)
if __name__=='__main__':still(lambda c:solo(c,int(sys.argv[1])),f'live-{sys.argv[1]}.png')
