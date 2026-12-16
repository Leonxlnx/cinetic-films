"""Temporal sampling for a 176.4° shutter at 60 fps.

The editor camera can move more than sixty pixels per exposure. Sample
density follows the measured travel of its corners, the pointer and the
leading edge of an opening menu. Other intervals respond to the angular
velocity of the actual articulated geometry.
"""
from editor import *
def moving_panel(t):
    dt=.5*SHUTTER_FRACTION/FPS
    opening=OPEN<=t<=OPEN+.128
    publishing=PRESENT<=t<=PRESENT+.141
    def where(clock):
        x,y,z=view(clock)
        u,v=pointer_pose(clock)
        px,py=(u-x)*z,(v-y)*z
        ax=ay=0.
        if opening:
            s=.948+.052*arrival(clock,OPEN,OPEN+.127)
            ax=(1330.-260.*s-x)*z
            ay=(330.+294.*s-y)*z
        if publishing:
            s=.933+.067*arrival(clock,PRESENT,PRESENT+.14)
            ax=(1590.-300.*s-x)*z
            ay=(58.+188.*s-y)*z
        return float(x),float(y),float(z),float(px),float(py),float(ax),float(ay)
    a,b,z,u,v,x,y=where(t-dt)
    c,d,s,k,l,p,q=where(t+dt)
    # A digital change of editor shot has its own separate exposure.
    if abs(t-SWAP)<dt:return 4.
    dx=max(abs((a-i)*z-(c-i)*s) for i in (a-960/z,a+960/z))
    dy=max(abs((b-j)*z-(d-j)*s) for j in (b-540/z,b+540/z))
    motion=hypot(dx,dy)
    if max(abs(x),abs(p))<1260 and max(abs(y),abs(q))<820:motion=max(motion,hypot(x-p,y-q))
    if 3.63<t and abs(u)<1210 and abs(v)<710:motion=max(motion,hypot(u-k,v-l)*.86)
    return motion
def resolution(t,q,base):
    if not q:return base
    f=round(t*FPS)
    want=base
    if 0<=f<128:
        if 2<=f<=29 or 41<=f<=83:want=14
    elif t<SWAP or ROLL_END<=t<GO:
        want=min(47,ceil(moving_panel(t)/1.52))
        if 873<=f<=902:want=max(15,want)
    elif SWAP<=t<ROLL_END:
        if f<=444:want=16
        elif f<=506:
            want=26
            if 451<=f<=458 or 470<=f<=497:want=34
        elif f<536:want=15
    elif GO<=t<ISSUE:
        want=20 if f<985 else 14
    elif 1104<=f<1183:
        want=25 if 1148<=f<=1169 else 14
    elif 1326<=f<=1359:want=16
    elif 1425<=f<=1458:want=21
    elif 1526<=f<=1601:want=15
    elif 1717<=f<=1750:want=12
    elif 1896<=f<1927:want=17
    elif 1931<=f<=1951:want=13
    elif 1965<=f<=1988:want=20
    elif 1998<=f<=2026:want=15
    elif 2096<=f<=2124:want=17
    elif 2262<=f<=2289:want=21
    if q==1:want=min(15,ceil(want*.429))
    return max(base,want)
