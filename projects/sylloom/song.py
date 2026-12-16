"""A line, its four voiced parts and the part that can live between beats."""
from stage import *
from sentence import *
from weave import part,fabric,cross_section

@dataclass(frozen=True)
class Tied:
    text:str
    size:float
    line:Line
    pieces:tuple
    @property
    def width(self):return self.line.w

@lru_cache(maxsize=60)
def bar(first='Play',last='again',size=195,weight=477,track=-.035):
    assert last in ['again','louder']
    text=f'{first} it {last}'
    a=len(first)
    b=a+4
    split=1 if last=='again' else 4
    L=shape(text,size,weight,track)
    points=[(0,a),(a+1,a+3),(b,b+split),(b+split,len(text))]
    actors=[]
    for i,j in points:
        p=L.slice(i,j)
        l,t,r,z=box(p)
        actors.append(Piece(text[i:j],p,l,r,t,z))
    return Tied(text,size,L,tuple(actors))

def silky(c,p,size,pull,shade,twist,phase,shear=0,spread=1,style=0):
    cut=-.206*size+.002
    strokes=cross_section(p,cut)
    fabric(c,p,strokes,cut,pull,shade,twist,phase,shear,spread,style=style)

def half_beat(c,p,t,k,col=INK,v=YOLK,power=1):
    b=p.computeTightBounds();h=b.height();v0=t-k
    # Short pickup, deliberately earlier than the fourth syllable.
    amt=knots(v0,(-9,0),(-5,-1),(0,.12),(6,-.18),(12,0))*power
    y=h*.42*amt
    x=h*knots(v0,(-10,0),(-6,-.07),(-2,.04),(0,0))
    tint=blend(col,v,plateau(v0,-8,-1,2,12))
    sx=1+.1*amt
    sy=1-.18*amt
    pivot(c,p,b.centerX(),b.bottom(),x,y,sx,sy,col=tint)

def in_from_seam(c,p,t,hit,base,accent):
    # The two pieces meet for the first time on the same handclap that
    # teaches this gesture in the second measure.
    z=p.computeTightBounds();a=u(t,hit-12,hit)
    if a<.0005:return
    yy=(1-a)*244
    for side in (-1,1):
        cx=z.centerX()
        v=cx-260 if side<0 else cx
        with local(c,-side*yy*.54,side*yy):
            with mask(c,stripe_gate(v,v+260,z.top()-3,z.bottom()+3,z.centerY())):
                paint(c,p,accent,u(a,0,.7))

def first_bar(c,t):
    # The first word grows through the descending gesture of the prior wave.
    phrase0=bar('Play','again',196,481,-.036)
    L=phrase0.line
    p0,p1,p2,p3=phrase0.pieces
    end=p0.end+(p1.end-p0.end)*u(t,253,270)+(p3.end-p1.end)*u(t,279,302)
    center=960-(p0.x+end)/2

    with local(c,center,540-L.cy):
        if t<240:
            lift=lerp(870,0,biased(t,228,240,.42))
            silky(c,p0.path,L.size,lift,LILAC,.62,unit(t,229,240),165*clamp(lift/340),1.14)
        elif t<=262:kick(c,p0.path,t,240,SNOW,LILAC,.94)
        elif t<333:
            strips(c,p0.path,t,298,SNOW,LILAC,15)
        else:
            silk_gate(c,p0.path,1-u(t,332,349),SNOW,LILAC,1,80,True)
        if t<269:in_from_seam(c,p1.path,t,269,SNOW,YOLK)
        elif t<300:clap(c,p1.path,t,269,SNOW,YOLK,.9)
        elif t<334:clap(c,p1.path,t,327,SNOW,YOLK,.91)
        else:silk_gate(c,p1.path,1-u(t,337,349),SNOW,YOLK,1)
        if t<312:
            breath(c,p2.path,t,294,SNOW,LILAC,1)
            breath(c,p3.path,t,298,SNOW,LILAC,0)
        elif t<337:
            half_beat(c,p2.path,t,319,SNOW,YOLK,.58)
            strips(c,p3.path,t,327,SNOW,LILAC,10)
        else:
            silk_gate(c,p2.path,1-u(t,337,349),SNOW,LILAC,1,90)
            silk_gate(c,p3.path,1-u(t,338,349),SNOW,LILAC,1,115)
    # A bass crest linking the first struck word to the assignment.
    x=960-(p3.end-p0.x)*.5+p0.w*.52
    a=unit(t,332,351)
    if a>.0001:
        w=lerp(10,1420,u(a,0,.82))
        y=knots(t,(332,708),(337,708),(342,739),(351,531),(355,503))
        scale=knots(a,(0,0),(.28,29),(.54,47),(1,1320))
        wv=knots(a,(0,0),(.3,64),(.65,358),(1,0))
        p=curve((x-w,y),(x-w*.25,y,x-w*.42,y-wv,x,y-wv),(x+w*.44,y-wv,x+w*.4,y,x+w*1.65,y))
        line(c,p,LILAC,scale)
