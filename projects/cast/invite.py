"""Movement VI. The cue, the insertion point, the first answer."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from plates import *
from message import *
from counter import counter
from flow import transport


@lru_cache(1)
def line_up():
    return words("Type those three letters.",151,960,540,TITLE,1670)


def sheet_edge(baseline,curve,lean):
    p=skia.Path()
    p.moveTo(-44,baseline-lean)
    p.quadTo(960,baseline+2*curve,1964,baseline+lean)
    return p


def panel(c,t,side,variant):
    # The gap between the two data lines is a real seam. Pull the plates
    # apart there to show the instruction on the fresh stock below.
    lower=side>0
    p=spine(t,1736+lower*3,1789-lower*6,.39,2.4,3.83)
    if p>=.999:return
    g=664
    h=g+side*(552 if lower else 754)*p
    lift=math.sin(PI*p)
    bend=side*33*lift
    skew=24*lift
    edge=sheet_edge(h,bend,skew)
    if t<1740:
        contact=spine(t,1727,1740)
    else:contact=1-smooth(t,1774,1784)
    if contact>.002:
        q=edge
        c.save()
        # A short cast on the surface underneath, with the shallow bend of the edge.
        for j,gain in ((34,.025),(17,.047),(7,.071)):
            k=lift*(.29+lift)
            c.translate(0,-side*j*.11*k)
            c.drawPath(q,ink(0x371F18,gain*contact*j/34,j*k+1,j*.16*lift))
        c.restore()
    far=1233 if lower else -85
    boundary=skia.Path(edge)
    boundary.lineTo(1964,far)
    boundary.lineTo(-44,far)
    boundary.close()
    c.save()
    c.clipPath(boundary,skia.ClipOp.kIntersect,True)
    rect(c,-3,-3,W+3,H+3,ink(PAPER))
    c.translate(0,h-g+side*31*lift)
    if not lower:paper_title(c,t)
    i=1 if lower else 0
    height=(math.sin(PI*phase(t,1719,1744))**2 if lower else 0)
    die(c,plate(i),1,height*1.62,variant)
    c.restore()
    if contact>.002:
        c.drawPath(edge,ink(0xB4ACA0,.62*contact,1.22+3.1*lift))
        at(c,0,side*(1.54+1.6*lift))
        c.drawPath(edge,ink(WHITE,.93*contact,1.2+1.4*lift))
        c.restore()


def unbind(c,t,variant):
    p=spine(t,1740,1787,.43)
    q=line_up().moved(0,122*(1-p))
    q.part("Type those").draw(c,INK)
    q.part("three").draw(c,REG)
    q.part("letters.").draw(c,INK)
    panel(c,t,-1,variant)
    panel(c,t,1,variant)


def center_cue(c,t):
    q=line_up()
    before=q.part("Type those")
    red=q.part("three")
    after=q.part("letters.")
    if t<1835:
        before.draw(c,INK)
        after.draw(c,INK)
        red.draw(c,REG)
        return
    pull=spine(t,1835,1863,.39,2.64,3.2)
    pivot=spine(t,1858,1887,.49,2.15,2.51)
    cy=540+71*spine(t,1848,1881,.47)
    xx=mix(red.center[0],960,pull)
    mid=red.posed(xx,cy,mix(1,267/red.size,pull))
    if pull<.999:
        for i,sp in enumerate((before,after)):
            at(c,0,0)
            x=mid.box[2 if i else 0]
            gap=25+28*math.sin(PI*pull)
            clip(c,x+gap if i else 0,304,W if i else x-gap,824)
            d=sp.w+180
            sp.draw(c,INK,1-smooth(pull,.20,.46),dx=(-1 if i else 1)*d*pull,dy=(cy-540)*.6)
            c.restore()
    from hinge import pivot_ink
    pivot_ink(c,t,mid,pivot,"sky")


def cue(c,t,variant="A"):
    c.clear(argb(SNOW))
    if t<1789:return unbind(c,t,variant)
    if t>1852:
        p=spine(t,1852,1889,.46,2.63,3.22)
        top=-286*(1-p)
        compose(c,0,top,W,H-top,0,1.3)
    if t<1887:return center_cue(c,t)
    arc_insert(c,t)


def answer(c,t,second=False,option="pressed"):
    c.clear(argb(SNOW))
    compose(c,0,0,W,H,0,1.3)
    if option in ("grid","column","pool","smear"):
        return transport(c,t,second,option)
    return counter(c,t,second,option)


def opening_answer(c,t,option="pressed",variant="A",editor="C"):
    if t<1727:return blank(c,t,variant,editor)
    if t<1923:return cue(c,t,variant)
    return answer(c,t,False,option)
