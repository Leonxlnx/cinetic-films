"""The first audible downstroke, a name in a sentence and an input becoming motion."""
from signature import *
from sentence import *

STARTSIZE=164
CAPSIZE=96
@lru_cache(maxsize=8)
def first():
    b=badge()
    left=b[0].computeTightBounds().left()
    right=b[2].computeTightBounds().right()
    ph=phrase('sets your words in motion',131,468,-.032)
    return b,ph,left,right


def flight(t,start,end,ramp_up=.16,ramp_down=.26):
    """Integral of a smooth acceleration, a hold and a smooth release."""
    q=unit(t,start,end)
    def ease(z):return z**3*(1-.5*z)
    whole=1-.5*(ramp_up+ramp_down)
    if q<ramp_up:return ramp_up*ease(q/ramp_up)/whole
    if q>1-ramp_down:return 1-ramp_down*ease((1-q)/ramp_down)/whole
    return (q-.5*ramp_up)/whole

def home(t):
    b,ph,left,right=first()
    # The last s of words clears at 39. Four words are already known
    # before the entire sentence comes to rest at 44.
    frames=[24,29,37,41,44]
    offset=right+31-ph.am[0].x
    # Shorten the line in a single camera move. An arriving word never
    # pushes one already in the eye into another little acceleration.
    endx=-.5*(left+ph.am[-1].end+offset)
    size=lerp(STARTSIZE,CAPSIZE,biased(t,8,38,.37))
    pos=endx*flight(t,12,44)*CAPSIZE/size
    return (pos,0),size,frames,offset

def sentence2(c,t):
    v=phrase('to the beat of your music.',126,466,-.036)
    with local(c,*v.origin()):
        for i,p in enumerate(v.am):
            if i==2:
                kick(c,p.path,t,154,INK,PURPLE,.73,True)
            elif i==5:
                strips(c,p.path,t,185,INK,PURPLE,17)
            else:paint(c,p.path,INK)

def gate(c,t):
    # Drawn from the low stroke under “beat”. The edge rises at that
    # x-coordinate first and physically carries the line out.
    ph=phrase('to the beat of your music.',126,466,-.036)
    x=ph.am[2].cx+960-ph.cx
    under=540-ph.cy+ph.am[2].bottom+26
    cover=None
    for shade,lag in [(YOLK,-3),(LILAC,0),(INK,3)]:
        a=unit(t,208+lag,235+lag)
        if a<=0:continue
        lift=u(a,.49,1)
        w=lerp(0,1640,biased(a,0,.92,.35))
        l=x-w*.69
        r=x+w
        y=under+73*hop(a,.09,.75)-940*lift
        bulge=knots(a,(0,0),(.28,18),(.47,105),(.76,275),(1,30))
        fall=knots(a,(0,9),(.29,24),(.48,181),(.67,756),(1,1450))
        p=curve((l,y),(l+w*.31,y,x-w*.31,y+bulge,x,y+bulge),(x+w*.47,y+bulge,r-w*.42,y,r,y),
                 (r+w*.15,y,r+w*.234,y+fall,r,y+fall),(r-w*.33,y+fall,x+w*.32,y+fall+bulge,x,y+fall+bulge),
                 (x-w*.31,y+fall+bulge,l+w*.37,y+fall,l,y+fall),(l-w*.15,y+fall,l-w*.15,y,l,y),None)
        paint(c,p,shade)
        if shade==INK:cover=p
    return cover
