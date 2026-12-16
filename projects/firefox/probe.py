"""Measure movement of important, visible features in native pixels per frame.
This is a loupe for setting temporal samples, not a reconstruction of motion.
"""
from render import *
import opening,lift,lookup,pair,capture
import entry,lower,buttons
@memo(1)
def tracer():
    return canvas(1,1)
def trace(rail,t,*points):
    _,c=tracer()
    with local(c):
        mount(c,rail(t))
        return [project(c,x,y) for x,y in points]
def tabs(t):
    # Three centers that move independently of the camera in the vertical turn.
    x=lerp(226,12,ease(t,601,629,1.69,2.2))
    y=lerp(10,100,ease(t,587,611,1.7,1.9))
    group=(x+48,y+13)
    x=lerp(327,8,ease(t,606,637,1.69,2.09))
    y=lerp(6,135,ease(t,590,614,1.78,1.89))
    notes=(x+29,y+17)
    x=lerp(516,25,ease(t,612,645,1.71,2.13))
    y=lerp(23,189,ease(t,593,617,1.78,1.91))
    return trace(lift.turn,t,group,notes,(x,y),(132,74),(21,113))
def positions(t):
    f=round(t)
    if f<88:return trace(opening.home_lens,t,(133,303),(590,260),(730,352),(1005,436))
    if f<110:return trace(opening.favicon,t,(8,6),(26,23),(126,23),(353,76),(524,76),(54,121))
    if f<218:return trace(opening.challenge,t,(8,6),(960,354))
    if f<298:return []
    if f<384:return trace(lift.eye,t,(1056,521),(1092,543),(1195,559),(1249,534),(1275,698))
    if f<573:
        pts=trace(lift.eye,t,(0,0),(0,91),(27,23),(382,23),(694,76),(643,445),(1100,37),(1277,714),(614,146),(718,285))
        return pts
    if f<749:return tabs(t)
    if f<782:return trace(lift.soundings,t,(276,341),(622,355))
    if f<828:return trace(lift.survey,t,(348,329),(652,381))
    if f<1262:return trace(lookup.tabs,t,(945,25),(642,57),(783,74),(921,271),(716,271),(939,181),(807,25),(1106,25),(1264,25))
    if f<1429:return trace(lookup.mezzanine,t,(0,0),(490,0),(490,271),(252,124))
    if f<1627:return trace(pair.restored,t,(24,23),(25,73),(151,96),(281,27),(194,238),(266,382),(440,26))
    if f<1722:
        u=ease(t,1627,1654,1.52,2.06)
        x=pair.RIGHT+pair.SPLIT_W*(1-u)
        return trace(pair.choice,t,(52,25),(1087,25),(x+50,322),(x+159,305),(x+304,311),(x+410,144))
    if f<1830:
        edge=pair.SPLIT_W-divider_at(t)
        return trace(pair.real,t,(24,25),(577,262),(663-edge,373),(353,237),(975-edge/2,275),(970-edge/2,526))
    if f<1883:return trace(pair.ink_lens,t,(853,254),(1141,243))
    if f<2114:
        gesture=handmove(t,1946,2010,pair.TOUCH,(275,531),(808,640),pair.REVEAL,1.39,1.63)
        path=lower.track if lower.CUT_IN<=f<lower.RESOLVE else pair.paired
        return trace(path,t,(82,664),(328,561),(606,677),(663,605),(972,665),(894,622),(1126,462),gesture)
    if f<2155:return trace(capture.tool,t,(1000,25),(918,25),(1276,23),(847,25))
    if f<buttons.CORNER:return trace(buttons.toward_menu,t,(972,98),(1000,25),(1045,56),(1111,68),(1201,72),(1261,132),buttons.pointing(t))
    if f<2367:
        pt,(x,y,w,h),*_=capture.region_drag(t,buttons.CORNER)
        a,b=capture.GRAB
        return trace(capture.drag,t,(670,54),(916,25),(1021,25),(971,100),(975,225),(975,595),capture.CMD,capture.DONE,pt,(a+w/2,b+h/2))
    if f<2406:
        x=lerp(48,capture.OPEN_RAIL,ease(t,2368,2388,1.58,2.25))
        return trace(capture.notebook,t,(26,305),(101,305),(193,305),(x,340))
    if f<entry.SIGN_CHORD:
        w=entry.FORM
        x,y,d,h=entry.shape(w,HEIGHT-NBAR,t)
        x+=entry.MARGIN+entry.X_START*.475;y+=NBAR
        a,b=entry.transfer(t)
        return trace(entry.route_cam,t,(110,120),(456,358),(x,y),(x+d+44,y+h),(x+22+d*a,y+69+d*b))
    return []
def divider_at(t):return pair.divider(t)
def speed(f):
    a=positions(f-.14)
    b=positions(f+.14)
    active=[math.dist(v,w)/.28 for v,w in zip(a,b) if min(v[0],w[0])<W+18 and max(v[0],w[0])>-18 and min(v[1],w[1])<H+18 and max(v[1],w[1])>-18]
    return round(max(active,default=0),2)
def proposal(f):
    n,angle=shutter(f,'fixed')
    if f in CUTS or f+1 in CUTS:return 1,0
    v=speed(f)
    if v>=7 and not angle:angle=.19
    angle=min(angle,.25) if v>=80 else angle
    return max(n,min(25,math.ceil(v*angle/1.2))),angle
def report():
    from master import REELS
    tally=0
    for name,a,b in REELS:
        planned=[proposal(f) for f in range(a,b)]
        total=sum(v[0] for v in planned)
        tally+=total
        initial=sum(shutter(f,'fixed')[0] for f in range(a,b))
        print(f'{name} {a}–{b} samples {initial} to {total}')
        for lo in range(a,b,8):
            values=[speed(f) for f in range(lo,min(lo+8,b))]
            high=max(values);frame=lo+values.index(high)
            if high>=14:print(f' {frame}={high:.0f} ({proposal(frame)[0]})',end='')
        print()
    print('Total',tally)
if __name__=='__main__':report()

