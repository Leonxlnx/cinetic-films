"""Move the last acoustic contour through the unaltered product symbol."""
from emboss import *
from dataclasses import dataclass

QUIET=2598

@dataclass(frozen=True)
class Landing:
    # First match on the symbol. Then let the word settle just in time for
    # the closing chord. Everything after 'quiet' is one static composition.
    begin:float=2437.
    recoil:float=2557.
    scale:float=12160.
    bias:float=.564
    exponent:float=2.12
    depart:float=2507.
    settle:float=2550.
    pace:float=.54
    rate:float=2.54
    field_in:float=2538.
    field_up:float=2556.
    rest:float=2568.
    margin:float=23.
    cover:float=.39
    aperture:float=.0
    shift:float=.0
    ease_out:float=.0

STYLE=Landing(depart=2521.,settle=2547.,pace=.504,rate=2.245,
              field_in=2541.,field_up=2555.,margin=28.,aperture=9.3,shift=4.7,ease_out=3.8)
EM=90.
STAR=96.
SPACE=24.
WEIGHT=490
KERN=-.042

def mark_size(t):
    if t>=QUIET:return STAR
    k=STYLE
    q=rounded(k.begin,k.recoil,t,k.bias,k.exponent,k.aperture)
    return exp(lerp(math.log(k.scale),math.log(STAR+2.),q))-2.*rounded(2555.,QUIET,t,.38,2.27,k.ease_out)
def center(w,t):
    k=STYLE
    r=rounded(k.depart,k.settle,t,k.pace,k.rate,k.shift)
    return X-(w+SPACE)*.5*r
def offset(t):
    k=STYLE
    return k.margin*(1.-fall(k.field_in-1.,k.rest,t,3.54))
def position(w,t):
    k=STYLE
    x=center(w,t)
    s=mark_size(t)
    labelX=X+.5*(STAR+SPACE)+offset(t)
    gain=ramp(k.field_in,k.field_up,t)
    return x,s,labelX,gain
def width(c):return c.atlas.text(LABEL,'sans',WEIGHT,KERN).metrics(EM)[0]
def finish(c,t):
    k=STYLE
    w=width(c)
    x,s,xword,alpha=position(w,t)
    through=1.-wind(2486.,2529.,t,.52,2.46)
    depth=visible(t,2443.,2497.,2536.,2572.)
    occlusion=.70*depth*(.41+.59*ramp(135.,780.,s))
    light=(through,occlusion,484.+847.*ramp(2460.,2548.,t),.48*depth)
    start,end=t-k.cover*.5,t+k.cover*.5
    movement=(center(w,start),mark_size(start),center(w,end),mark_size(end))
    if t>=QUIET:movement=None
    impression(c,logo=(x,Y,s,depth),light=light,shutter=movement)
    if alpha>.001:
        c.type(LABEL,xword,Y,EM,UI_BLACK,alpha,weight=WEIGHT,track=KERN,
               soft=1.6*offset(t)/k.margin,blur=(velocity(offset,t,k.cover),.0))

