"""The contact geometry of the two editorial letter transfers.

The two successive letters in invite become it. On the reprise, the middle e
of new becomes the final e of Same. Both finish at measured wooden contacts.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


from ink import *
from bisect import bisect_left


def first_join(t,method="press"):
    if method=="long":
        move=spine(t,1150,1166,.44,2.23,2.81)
        h=math.sin(PI*spine(t,1145,1170,.47,2.43,2.75))
        scale=1+.17*h**1.39
        return move,-130*h,scale,scale
    move=spine(t,1149,1164,.46,2.17,2.56)
    if t<1156:
        p=spine(t,1145,1156,.59,2.23,1.26)
        arc=math.sin(.5*PI*p)
    else:
        p=phase(t,1156,1164)
        arc=max(0.,1-p*p*(2.47-1.47*p))
    press=math.sin(PI*phase(t,1164,1169))**2 if method=="press" else 0
    sy=1+.133*arc**1.28-.038*press
    sx=1+.133*arc**1.28+.021*press
    return move,-130*arc+1.94*press,sx,sy


def distance_fraction(t):
    # The e covers almost a thousand native pixels. Give its speed a short
    # plateau around the middle of the arc so the bowl stays trackable.
    u=phase(t,2241,2266)
    if u==0 or u==1:return u
    rise=.40
    fall=.455
    total=1-(rise+fall)*.5
    def wave(d,k):
        return .5*(d-k*math.sin(PI*d/k)/PI)
    if u<rise:dist=wave(u,rise)
    elif u>1-fall:dist=total-wave(1-u,fall)
    else:dist=u-.5*rise
    return .65*dist/total+.35*u*u*(3-2*u)


def arc_location(x,y,xx,yy,p):
    from again import cubic
    return cubic(x,x+26,xx+102,xx,p),cubic(y,yy-185,yy-12,yy,p)


@lru_cache(1)
def distance_table():
    from again import second_script,same
    x,y=second_script(1).part("new").part("e").center
    xx,yy=same().part("Same").part("e").center
    pts=[arc_location(x,y,xx,yy,j/256.) for j in range(257)]
    dist=[0.]
    for start,end in zip(pts,pts[1:]):dist.append(dist[-1]+math.dist(start,end))
    return tuple(dist)


def reprise(t,method="press"):
    if method=="long":return spine(t,2241,2273,.45,2.44,3.83)
    if method=="sweep":
        advance=7*smooth(t,2258,2266)**1.39
        return spine(t+advance,2241,2273,.45,2.44,3.83)
    s=distance_fraction(t)
    if s==0 or s==1:return s
    table=distance_table()
    d=s*table[-1]
    i=bisect_left(table,d)
    return (i-1+(d-table[i-1])/(table[i]-table[i-1]))/(len(table)-1)


def test(c,t,method):
    from memory import write_once
    from again import shift_stage
    if t<1200:
        c.clear(argb(PAPER))
        write_once(c,t,method)
    else:shift_stage(c,t,method)


def tolerance():
    from memory import once_text,save_text
    from again import second_script,same,cubic
    src=once_text().part("invite").part("it")
    dst=save_text().part("it")
    q0=second_script(1).part("new").part("e")
    q1=same().part("Same").part("e")
    x,y=q0.center
    xx,yy=q1.center
    for method in ("long","press"):
        p,e,sx,sy=first_join(1164,method)
        before=src.toward(dst,p).moved(0,e)
        d=math.dist(before.center,dst.center)
        r=reprise(2266,method)
        position=cubic(x,x+26,xx+102,xx,r),cubic(y,yy-185,yy-12,yy,r)
        d2=math.dist(position,(xx,yy))
        print(method,"remaining px",round(d,4),round(d2,4),flush=True)
        if method=="press":
            assert d<.01 and d2<.01


if __name__=="__main__":
    from proofplates import compact
    tolerance()
    compact("contact",["long","press"],[1150,1154,1157,1161,1163,1164,1166,1170],
            test,(272,301,1507,739),218,focus=[1164])
    compact("contact-e",["long","press"],[2253,2257,2260,2262,2264,2266],
            test,(262,3,1118,373),278,focus=[2264])
