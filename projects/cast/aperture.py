"""The active editor yields its Keyword field. The design is already complete
behind it when the larger control comes forward. Still comparisons only via main.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from ray import *


@lru_cache(1)
def unexposed():
    """Author the backdrop at exactly two physical pixels per form point."""
    surface=skia.Surface(1656,1106)
    c=surface.getCanvas()
    c.clear(0)
    snippet(c,Place(78,78,2),keyword="",isolate_key=True)
    return surface.makeImageSnapshot()


def panel(c):
    c.save()
    c.scale(.5,.5)
    c.drawImage(unexposed(),-78,-78,skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()


def pole(t):
    from editor import FORM
    from keymotion import framing
    return FORM.between(framing("anchor"),spine(t,1358,1393,.47))


def trim(c,t):
    # The opening crosses one corner just as the editor takes focus.
    from editor import FORM
    left,top=FORM.point(387,222)
    right,bottom=FORM.point(694,293)
    p=spine(t,1357,1384,.54)
    c.save()
    c.clipPath(path([(0,H+80),(0,top-577+1100*p),(W,top-920+1640*p),(W,H+80)]),
               skia.ClipOp.kIntersect,True)
    clip(c,-1,-1,W+1,1082-384*p)
    FORM.enter(c)
    panel(c)
    c.restore()
    c.restore()


def skip(c,t):
    from editor import FORM
    p=spine(t,1357,1378,.465,2.4,2.77)
    g=spine(t,1357,1373,.465,2.1,2.2)
    if p>=1:return
    q=pole(t)
    l,u=q.point(377,218)
    r,d=q.point(714,304)
    c.save()
    # Withdraw the two sides at different speeds, keeping the caret free.
    a=1-p
    x=mix(1860,51,p)
    y=mix(0,746,g)
    if g>.04:
        clip(c,0,0,x,1080)
        rect1=skia.Rect.MakeLTRB(l,u,r,d)
        c.clipRect(rect1,skia.ClipOp.kDifference,True)
    else:clip(c,0,0,x,1080)
    FORM.enter(c)
    c.translate(-143*p,58*p)
    panel(c)
    c.restore()
    c.restore()


def pocket(c,t):
    from editor import FORM
    q=pole(t)
    p=spine(t,1357,1374,.455,2.1,2.09)
    v=spine(t,1357,1378,.445,2.45,1.96)
    if v>=1:return
    # The left control and opposite column feed through in sequence. Project
    # their rightmost edge onto the moving side of the extracted control.
    axis,top=q.point(375,218)
    right,bottom=q.point(717,303)
    height_0=FORM.k*(303-218)
    height=bottom-top
    glow=.96*math.sin(PI*max(v,p))
    sleft=math.cos(PI*.5*v)
    stop=math.cos(PI*.5*p)
    if sleft>.025:
        c.save()
        c.translate(axis,(top+bottom)/2)
        c.scale(sleft*FORM.k,FORM.k*(1-.46*v))
        c.translate(-375,-260.5)
        clip(c,-39,-39,375,514)
        panel(c)
        if glow>.025:rect(c,-4,-1,375,476,linear((112,0),(375,0),[(0,BLACK,0),(1,BLACK,.74*glow)]))
        c.restore()
    if stop>.025:
        for i in (0,1):
            c.save()
            c.translate(axis,bottom if i else top)
            c.scale(FORM.k*(1-.30*p),FORM.k*stop)
            c.translate(-375,-303 if i else -218)
            a,b=(303,514) if i else (-39,218)
            clip(c,375,a,789,b)
            panel(c)
            if glow>.025:rect(c,375,a,750,b,ink(BLACK,.36*glow))
            c.restore()
        c.save()
        c.translate(axis,top)
        c.scale(FORM.k*(1-.30*p),height/85)
        c.translate(-375,-218)
        clip(c,375,218,789,303)
        if p<.25:panel(c)
        else:
            c.saveLayerAlpha(skia.Rect.MakeLTRB(375,218,789,303),round(255*stop))
            panel(c)
            c.restore()
        c.restore()


def wash(c,t):
    from editor import FORM
    a=spine(t,1357,1382,.403,2.61,3.55)
    if a>=1:return
    # A shutter runs down the body of the message and clears both margins.
    FORM.enter(c)
    panel(c)
    c.restore()
    q=pole(t)
    x0,y0=q.point(377,219)
    x1,y1=q.point(707,304)
    w=math.sin(PI*a)*95
    b=mix(-600,1790,a)
    c.save()
    c.clipPath(path([(0,0),(1920,0),(1920,1210),(0,1210)]))
    rect(c,-2,-2,W+2,H+2,linear((1834,b),(1824,b+221),[(0,BLACK),(.24,BLACK,.88),(.53,BLACK,.26),(1,BLACK,0)]))
    x=mix(-690,1920,a)
    y=mix(569,428,a)
    rect(c,-2,-2,W+2,H+2,linear((x,y),(x+221,y+78),[(0,BLACK),(1,BLACK,0)]))
    d=spine(t,1357,1366,.54)
    if d>.001:rect(c,x0,y0,x1,y1,ink(BLACK,d),22)
    c.restore()


def withdrawal(c,t,mode="arch"):
    from editor import FORM
    q=pole(t)
    p=spine(t,1357,1376,.445,2.1,2.09)
    v=spine(t,1357,1379,.469,2.45,1.96)
    if v>=1:return
    # Hinges at a blank part of the form. Their near edges remain attached to
    # the Keyword margin as it lifts into the foreground. All three portions
    # turn back, catching the same soft reflection on their far edges.
    l,top=q.point(375,219)
    _,bottom=q.point(375,303)
    height=bottom-top
    h=height/84
    brief=mode=="sheath"
    focal=522 if mode=="arch" else (330 if brief else 855)

    def reflection(u,x0,y0,x1,y1,horizontal,high,back):
        if u<.003:return
        g=math.sin(PI*u)**1.85
        amount=.045 if mode=="arch" else (.087 if brief else .023)
        axis=(x1,y0) if horizontal else (x0,y1 if not high else y0)
        far=(x0,y0) if horizontal else (x0,y0 if not high else y1)
        if back:
            col=color(WHITE,0xF9DCD1,.48*math.sin(PI*u))
            position=mix(.88,.16,u)
            steps=[(0,col,0),
                   (position*.53,col,.14*amount*g),
                   (position,col,amount*g),(.5*(1+position),col,.14*amount*g),(1,col,0)]
            paint=linear(axis,far,steps)
        else:
            amount=smooth(u,0,.778)
            paint=linear(axis,far,[(0,BLACK,.78*amount),(.165,BLACK,.55*amount),(1,BLACK,.17*amount)])
        rect(c,x0,y0,x1,y1,paint)

    def sheet(u,x0,y0,x1,y1,horizontal=False,high=False):
        if u>.941:return
        a=1-smooth(u,.387,.94)
        clip(c,x0,y0,x1,y1)
        c.save()
        c.scale(.5,.5)
        c.drawImage(unexposed(),-78,-78,skia.SamplingOptions(skia.FilterMode.kLinear),ink(WHITE,a))
        c.restore()
        reflection(u,x0,y0,x1,y1,horizontal,high,False)
        reflection(u,x0,y0,x1,y1,horizontal,high,True)

    if v<.941:
        si,ca=math.sin(v*PI*.5),math.cos(v*PI*.5)
        c.save()
        c.translate(l,(top+bottom)/2)
        # Recede from the headline as the two hinged halves separate.
        zoom=FORM.k*(1-.257*v) if mode in ("arch","sheath") else FORM.k
        c.scale(zoom,zoom)
        c.concat(skia.Matrix.MakeAll(ca,0,0,0,1,0,-si/focal,0,1.))
        c.translate(-375,-261)
        sheet(v,-39,-39,375,514,True)
        c.restore()
    if p<.941:
        si,ca=math.sin(p*PI*.5),math.cos(p*PI*.5)
        w=FORM.k*(1-.18*p)
        for below in (0,1):
            c.save()
            c.translate(l,bottom if below else top)
            c.scale(w,FORM.k)
            c.concat(skia.Matrix.MakeAll(1,0,0,0,ca,0,0,(-1+2*below)*si/focal,1))
            c.translate(-375,-303 if below else -219)
            y0,y1=(303,514) if below else (-39,219)
            sheet(p,375,y0,789,y1,False,below==1)
            c.restore()
        # A soft strip of partially transmitted light occupies the gap.
        c.save()
        c.translate(l,top)
        c.scale(w,h)
        c.translate(-375,-219)
        clip(c,375,219,789,303)
        c.scale(.5,.5)
        a=1-smooth(p,.0,.76)
        if a>.002:
            c.drawImage(unexposed(),-78,-78,skia.SamplingOptions(skia.FilterMode.kLinear),ink(WHITE,a))
        c.restore()


def carriers(c,t,mode):
    if mode=="trim":trim(c,t)
    elif mode=="skip":skip(c,t)
    elif mode=="pocket":pocket(c,t)
    elif mode=="wash":wash(c,t)
    elif mode in ("arch","sheath","plain"):withdrawal(c,t,mode)
    else:raise ValueError(mode)


def proof(c,t,mode):
    from keymotion import keys_in
    c.clear(argb(BLACK))
    carriers(c,t,mode)
    keys_in(c,t,spine(t,1358,1393,.47),"","anchor-fold")


if __name__=="__main__":
    from proofplates import compact
    if "new" in sys.argv:
        compact("withdrawal",["pocket","arch","sheath","plain"],[1361,1364,1366,1368,1370,1373],proof,(226,0,1890,1064),269,focus=[1368])
        raise SystemExit(0)
    compact("liftout",["trim","skip","pocket","wash"],[1359,1364,1367,1370,1373,1377],proof,(226,135,1906,1066),265,focus=[1367])

    if "light" in sys.argv:
        import shade
        shade.costs()
