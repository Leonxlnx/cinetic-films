"""Movement VIII. The last two words and one physical release of the original signature."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from again import *

FILM_WIDTH=606


def payoff(t):
    p=spine(t,2510,2548,.42,2.4,3.83)
    return words("Next gig.",mix(155,183,p),960,mix(158,540,p),TITLE)


def next_gig(c,t):
    q=payoff(t)
    if t<2509:
        p=spine(t,2484,2509,.47,2.27,2.46)
        a=same()
        c.save()
        clip(c,0,46,W,262)
        a.part("Same").draw(c,RED,dy=-207*p)
        a.part("three letters.").draw(c,WHITE,dy=-207*p)
        q.part("Next").draw(c,RED,dy=207*(1-p))
        q.part("gig.").draw(c,WHITE,dy=207*(1-p))
        c.restore()
    else:
        q.part("Next").draw(c,RED)
        q.part("gig.").draw(c,WHITE)


def leave(c,t,mode):
    p=spine(t,2510,2548,.42,2.4,3.83)
    if p<.998:lower_panel(c,t,762*p,mode)
    next_gig(c,t)


@lru_cache(1)
def centerline():
    red,white=original("raycast-wordmark-dark.svg")
    l,t,r,d=bounds(red)
    end=bounds(white)[2]
    k=FILM_WIDTH/(end-l)
    return 960-FILM_WIDTH*.5+(r-l)*.5*k


def brand(c):
    signature(c,960,540,FILM_WIDTH)


def rotation_about(x,y,ratio):
    # The hinge runs parallel with the 45 degree stroke in the actual mark.
    a=.5*(1+ratio)
    b=.5*(1-ratio)
    return skia.Matrix.MakeAll(a,b,b*(x-y),b,a,b*(y-x),0,0,1)


def end_p(t):
    # A finite terminal speed leaves a final, exact release at frame 2590.
    return .805*spine(t,2560,2590,.48,2.8,2.45)+.195*phase(t,2560,2590)


def turn_out(c,t):
    if t>=2590:return brand(c)
    if t<=2560:return next_gig(c,t)
    p=end_p(t)
    angle=p*PI*.5
    k=math.cos(angle)
    h=math.sin(PI*p)
    x=centerline()
    y=540.
    q=payoff(t)
    # An unprinted sheet below the ink hides the stationary wordmark until the edge turns.
    brand(c)
    c.save()
    c.concat(rotation_about(x,y,k))
    face=linear((x-255,y+255),(x+245,y-245),
                  [(0,BLACK),(.49,color(BLACK,0x211F20,h)),(.61,color(BLACK,0x1C191A,h)),(1,BLACK)])
    rect(c,569,415,1351,665,face)
    grip=1-smooth(p,.56,.875)
    q.part("Next").draw(c,RED,grip)
    q.part("gig.").draw(c,WHITE,grip)
    c.restore()


def slip(c,t):
    if t>=2590:return brand(c)
    if t<=2560:return next_gig(c,t)
    p=end_p(t)
    q=payoff(t)
    # A single diagonal boundary passes through both lines of lettering.
    x=mix(1385,599,p)
    c.save()
    facet(c,x,3900,1)
    brand(c)
    c.restore()
    c.save()
    facet(c,-3100,x,1)
    q.part("Next").draw(c,RED,dy=32*p,dx=-100*p)
    q.part("gig.").draw(c,WHITE,dy=32*p,dx=-100*p)
    c.restore()


def reveal_below(c,t):
    # The paper has no visible edge until a letter reveals the mark underneath it.
    if t>=2590:return brand(c)
    if t<=2560:return next_gig(c,t)
    p=end_p(t)
    angle=p*PI*.5
    k=math.cos(angle)
    x=centerline()
    y=540.
    q=payoff(t)
    brand(c)
    c.save()
    c.concat(rotation_about(x,y,k))
    rect(c,569,415,1351,665,ink(BLACK))
    q.part("Next").draw(c,RED,1-smooth(p,.56,.787))
    q.part("gig.").draw(c,WHITE,1-smooth(p,.31,.57))
    c.restore()


def drop_in(c,t):
    # The incoming signature is always whole and the SVG's visible extrema do not change size.
    if t>=2590:return brand(c)
    if t<=2560:return next_gig(c,t)
    if t<2577:
        p=spine(t,2560,2577,.59,2.4,1.05)
        q=payoff(t)
        c.save()
        c.concat(rotation_about(960,540,math.cos(p*PI*.49)))
        q.part("Next").draw(c,RED)
        q.part("gig.").draw(c,WHITE)
        c.restore()
    else:
        p=phase(t,2577,2590)
        x=24.2*((1-p)**2.8*.77+.23*(1-p))
        signature(c,960-x,540-x,FILM_WIDTH)


def exchange(c,t):
    # A single angled cut stays outside both ink bounds. The picture never
    # asks two unrelated words to share a glyph.
    if t>=2590:return brand(c)
    if t<=2560:return next_gig(c,t)
    p=end_p(t)
    edge=mix(1420,542,p)
    q=payoff(t)
    if p<.78:
        c.save()
        facet(c,-3100,edge-63,1)
        pull=spine(t,2561,2584,.35,1.86,2.3)
        q.part("Next").draw(c,RED,dy=76*pull,dx=-156*pull)
        q.part("gig.").draw(c,WHITE,dy=23*pull,dx=-68*pull)
        c.restore()
    c.save()
    facet(c,edge+63,3900,1)
    brand(c)
    c.restore()


def signature_film(c,t,mode="soft",end="reveal"):
    if t<2484:return reuse(c,t,mode)
    c.clear(argb(BLACK))
    if t<2560:return leave(c,t,mode)
    return {"turn":turn_out,"slip":slip,"reveal":reveal_below,"drop":drop_in,"exchange":exchange}[end](c,t)
