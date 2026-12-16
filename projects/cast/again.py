"""Movement VII. Another show, another draft. Change both inputs, reuse the trigger."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from invite import *


def second_script(i=0):
    return copy_words(i,True).moved(960,0)


@lru_cache(1)
def same():
    return words("Same three letters.",149,960,158,TITLE,1610)


@lru_cache(1)
def rewind_x():
    # The old caret reaches the exact gap between the last two words of the
    # next instruction. On the musical cut it reveals one complete word.
    q=second_script()
    return .5*(q.part("new").box[2]+q.part("time").box[0])


def expand_cursor(c,t):
    # The free end avoids the longer first line and then pulls both edges taut.
    a,b=out_text()
    left=b.end+1.25
    right=rewind_x()
    p=spine(t,2037,2064,.52,2.41,2.36)
    s=spine(t,2049,2064,.51,2.38,2.46)
    middle=b.baseline-(.352+.57)*b.size
    tip=b.baseline+(.57-.352)*b.size
    bottom=mix(tip,H+4,p)
    color0=color(INSERT,INK,release(t,2037,2047))
    col=color(color0,RED,release(t,2046,2058))
    x=mix(left,right,s)
    curve=skia.Path()
    curve.moveTo(x,bottom)
    curve.lineTo(x,middle)
    curve.cubicTo(x,middle-15,right,middle-42,right,middle-58)
    curve.lineTo(right,-4)
    measure=skia.PathMeasure(curve,False,1.9)
    active=skia.Path()
    measure.getSegment(0,mix(tip-middle,measure.getLength(),p),active,True)
    compose(c,0,0,W,H,0,1.3)
    destination(c,t,False,0)
    c.drawPath(active,ink(col,1,4.4+p*.72))


def object_change(c,t):
    first=second_script()
    last=second_script(1)
    if t<2152 or t>=2185:
        q=first if t<2152 else last
        q.part("Copy a" if t<2152 else "and a").draw(c,INK)
        q.part("new").draw(c,REG)
        q.part("time" if t<2152 else "place.").draw(c,INK)
        return
    p=spine(t,2156,2181,.48,2.2,2.8)
    med=first.part("a new").toward(last.part("a new"),p)
    med.part("a").draw(c,INK)
    med.part("new").draw(c,REG)
    for i,(before,after) in enumerate(((first.part("Copy"),last.part("and")),(first.part("time"),last.part("place.")))):
        u=spine(t,2152+6*i,2178+6*i,.43)
        y=1 if i else -1
        c.save()
        l,r=(med.box[2]+10,W) if i else (960,med.box[0]-10)
        clip(c,l,488,r,617)
        before.draw(c,INK,dy=168*y*u)
        after.draw(c,INK,dy=-168*y*(1-u))
        c.restore()


def reassign(c,t):
    c.clear(argb(SNOW))
    if t<2064:return expand_cursor(c,t)
    a,b=out_text()
    p=spine(t,2064,2104,.35,2.03,3.98)
    split=mix(rewind_x(),960,p)
    c.save()
    clip(c,0,0,split,H)
    rect(c,-3,-3,W+3,H+3,ink(BLACK))
    c.translate(-1440+split*.5,0)
    program(c,t,True)
    c.restore()
    c.save()
    clip(c,split,0,W,H)
    # The new page opens over fixed type. No partial Copy on the cut.
    object_change(c,t)
    c.restore()
    if p<.999:line(c,split,-2,split,H+3,RED,5.12*(1-p))


def word_flip(c,t,method='press'):
    # Take the real e out of ‘new’ and set it back into ‘Same’.
    q=second_script(1)
    if t<2249:
        k=spine(t,2236,2249,.51,2.3,2.88)
        c.save()
        clip(c,952,471,W,629)
        q.part("and a").draw(c,INK,dy=-172*k)
        q.part("place.").draw(c,INK,1-smooth(k,.63,.77),dy=172*k)
        c.restore()
    a=q.part("new")
    b=same().part("Same")
    e0=a.part("e")
    e1=b.part("e")
    from inkbeats import reprise,arc_location
    p=reprise(t,method)
    h=math.sin(PI*p)
    x,y=e0.center
    xx,yy=e1.center
    cx,cy=arc_location(x,y,xx,yy,p)
    em=mix(e0.size,e1.size,p)+94*h
    current=e0.posed(cx,cy,em/e0.size)
    col=color(REG,RED,p)
    if t<2251:
        for i,k in enumerate(("n","w")):
            z=spine(t,2241+1.23*i,2249+1.6*i,.50)
            c.save()
            clip(c,1160,455,1620,650)
            a.part(k).draw(c,REG,dy=(1 if i else -1)*159*z)
            c.restore()
    if t>2255:
        r=spine(t,2255,2271 if method=='long' else 2266,.43,2.26,3.32)
        s=b.part("Sam")
        c.save()
        clip(c,s.box[2]-s.w*r-2,72,s.box[2]+1,243)
        s.draw(c,RED,dx=-(1-r)*31,dy=(1-r)*17)
        c.restore()
    if h<.019:current.draw(c,col)
    else:
        leaf(c,current,col,depth=65*h,yaw=(.34*h,.13*h),twist=(.37*h,.35*h),rise=-.08*h,
             wave=.052*h,curl=.18*h,phase0=p-.4,shade=h,shadow=.13*h,edge=2.2*h,
             rake=(1-p,.22*h),face_size=274)


def second_heading(c,t,method='press'):
    q=same()
    if t<2274:word_flip(c,t,method)
    else:q.part("Same").draw(c,RED)
    if t>=2285:
        q.part("three letters.").draw(c)
        return
    for i,s in enumerate(("three","letters.")):
        # Their common baseline is identical to the earlier instruction.
        reveal(c,q.part(s),t,2262+i*3,2280+i*3,WHITE,-1,1.1,.07)


def shift_stage(c,t,method='press',light='hood'):
    c.clear(argb(SNOW))
    u=spine(t,2242,2264,.50,2.5,2.88)
    x=960+960*u
    c.save()
    clip(c,0,0,x,H)
    rect(c,-3,-3,W+3,H+3,ink(BLACK))
    c.save()
    c.translate(-960,-1170*spine(t,2238,2265,.56,2.45,3.07))
    program(c,t,True)
    c.restore()
    if light!="flat" and t>2241:
        # The listing loses its light as it leaves the page. The moving e
        # keeps its contrast and moves towards the next line alone.
        energy=smooth(t,2241,2251)
        if light=="ink":energy*=.65
        rect(c,-3,-3,968,791,linear((0,-26),(0,783),[
            (0,BLACK,.84*energy),(.36,BLACK,.52*energy),(.74,BLACK,.16*energy),(1,BLACK,0)]))
    c.restore()
    second_heading(c,t,method)


def lower_panel(c,t,dy=0,option="soft"):
    # The second proof retains the same body size and the new draft's own title bar.
    c.save()
    c.translate(0,dy)
    compose(c,0,318,W,H-318,0,1.03)
    c.translate(0,130)
    if t<2358:
        arc_insert(c,t,True,251,smooth(t,2309,2316))
    elif option in ("grid","column","pool","smear"):
        transport(c,t,True,option)
    else:
        counter(c,t,True,option)
    c.restore()


def reuse(c,t,option="soft"):
    if t<2037:return opening_answer(c,t,option)
    if t<2236:return reassign(c,t)
    if t<2268:return shift_stage(c,t)
    c.clear(argb(BLACK))
    second_heading(c,t)
    if t>2274:
        distance=762*(1-spine(t,2274,2314,.41,2.71,3.49))
        lower_panel(c,t,distance,option)
