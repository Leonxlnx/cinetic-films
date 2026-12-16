"""Explore the multiplication sign in the second between chat and diagram."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import order
from order import *
SAVED=order.ruler
HALF=156.38
DEPTH=45.60
BEGIN=13.079
def slit(c,t,u,grid,side,mode):
    for i in range(8):
        k=i-3.5
        edge=abs(k)==3.5
        delta=.012*(3.5-abs(k))+.076*side
        a=ease(t,BEGIN+delta,13.553+delta,1.654)
        swell=sin(pi*a)
        finish=(.026 if edge else .016)*u
        length=mix(HALF,3.5*u,ramp(t,BEGIN+delta,13.486+delta))
        h=mix(DEPTH*.125,finish,a)
        pulse=.5*(1.-cos(2.*pi*a))
        h+=pulse*(6.35 if edge else 2.45)
        if a<.02:h+=.5*(1.-a/.02)
        x=k*mix(DEPTH*.125,u,a)
        fade=mix(1.,1. if edge else .45*grid,ramp(a,.42,.992))
        line0(c,(x,-length),(x,length),h,BLACK,fade)
def comb(c,t,u,grid,side,mode):
    d=.112*side
    a=ease(t,BEGIN+d,13.535+d,1.658)
    width=mix(.5*DEPTH,3.5*u,.956*a+.044*ramp(a,.0,.22))
    length=mix(HALF,3.5*u,ramp(t,BEGIN+d,13.473+d))
    h=.5*DEPTH*(1.-a)**1.5+.026*u*a
    if mode==3:
        width=mix(.5*DEPTH,3.5*u,a)
    for sign in (-1,1):
        for j in [0,1,2]:
            strike=(j+.5)*u
            if width<strike:break
            gap=(width-strike)/u
            charge=arrival(gap,0.,.425,1.697)
            peak=exp(-((gap-.183)*3.1)**2)
            v=.016*u+(h*.67)*peak
            f=(.45*grid+.55*peak)*charge
            x=sign*strike
            line0(c,(x,-length),(x,length),v,BLACK,f)
        x=sign*(width-.5*h*(1.-a))
        line0(c,(x,-length),(x,length),h,BLACK)
def guides(c,t,u,grid,side,mode):
    d=.102*side
    a=ease(t,BEGIN+d,13.535+d,1.665)
    x=mix(DEPTH*.25,3.5*u,a)
    width=mix(.5*DEPTH,.026*u,a**.697)
    lead=pulse(a,.346,.215)
    length=mix(HALF,3.5*u,ramp(t,BEGIN+d,13.511+d))
    for sign in (-1,1):
        for j in range(4):
            edge=j==3
            k=(j+.5)/3.5
            v=width if edge else mix(.083*u,.016*u,ramp(a,k*.328,.903))
            v+=lead*(.031*u if edge else .009*u)
            span=length if edge else mix(.0,length,arrival(a,.082,k*.175+.414,1.997))
            phase=.0 if edge else ramp(a,.086,.237)
            f=1. if edge else phase*mix(1.,.45*grid,a)
            position=sign*x*k
            line0(c,(position,-span),(position,span),v,BLACK,f)
def notes(c,t,u,grid,side,mode):
    # Each gap has one speed peak, the same clock as its corresponding tick.
    # At the end we recover eight physical lines and exactly seven units.
    a=ease(t,BEGIN+.042*side,13.553+.022*side,1.654)
    if mode==4:
        stagger=.049
    elif mode==5:
        stagger=.029
    else:
        stagger=.012
    starts=[13.321+stagger*(j-3)+.042*side for j in range(7)]
    if mode in (7,8,9):
        beats=[0,2,4,6] if mode!=9 else [6,4,2,0]
        if side:beats=[1,3,5,6] if mode!=9 else [6,5,3,1]
        starts=[13.174+.049*beats[abs(j-3)] for j in range(7)]
    openings=[]
    for k in starts:
        lo=max(BEGIN,k-.145)
        hi=k+.145
        if mode in (7,8,9):
            part=(t-k)/(k-lo if t<=k else hi-k)
            p=ease(.5+.5*part,0.,1.,1.619)
        else:
            p=ease(t,lo,hi,1.69)
        openings.append(p)
    if side:openings.reverse()
    z=.48 if mode==8 else (.211 if mode in (7,9) else .0)
    if z:openings=[mix(p,a,z) for p in openings]
    gaps=[mix(DEPTH*.125,u,p) for p in openings]
    x=-.5*sum(gaps)
    for j in range(8):
        edge=j in (0,7)
        p=openings[max(0,j-1)] if j==7 else (openings[0] if j==0 else .5*(openings[j-1]+openings[j]))
        q=(.32*p+.68*a) if mode<7 else (.142*p+.858*a)
        half=mix(HALF,3.5*u,q)
        h=mix(DEPTH*.125,(.026 if edge else .016)*u,p)
        h+=(9.5 if edge else 4.)*sin(pi*p)+.48*(1.-ramp(p,.0,.015))
        fade=1. if edge else mix(1.,.45*grid,ramp(p,.42,.992))
        line0(c,(x,-half),(x,half),h,BLACK,fade)
        if j<7:x+=gaps[j]
def rulings(c,t,u=118.,grid=1.,mode=1):
    if mode==0:return SAVED(c,t,u,grid)
    if t<BEGIN:return cross(c,t)
    for side in range(2):
        xf(c,0.,0.,1.,90.*side)
        (None,slit,comb,guides,notes,notes,notes,notes,notes,notes)[mode](c,t,u,grid,side,mode)
        c.restore()
def render(c,value):
    mode,t=value
    if t>100.:t=t/60.
    c.clear(color(PAPER))
    xf(c,960.,540.)
    seven(c,t)
    rulings(c,t,mode=mode)
    c.restore()
if __name__=='__main__':
    times=[13.083,13.187,13.246,13.307,13.405,13.493]
    rows=[]
    for mode in [1,7,8,9]:
        frames=[]
        for t in times:
            guard.budget(PROJECT)
            surface,c=sheet(640)
            render(c,(mode,t))
            image=pixels(surface)
            short=cv.resize(image,(512,288),interpolation=cv.INTER_AREA)[:,108:404,:]
            frames.append(cv.copyMakeBorder(short,1,1,1,1,cv.BORDER_CONSTANT,value=(53,53,52)))
        rows.append(np.hstack(frames))
    encode(S/'ruler-c.png',np.vstack(rows))
