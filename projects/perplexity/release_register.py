"""Visual space around the moving quote on either side of the liquid."""
from machine import *
from wetprint import *
import numpy as np
def check(f,outwards=True):
    p=composition(f)
    before,after=an.QUOTE.split(NEAR)
    xR=p.x+letter_x(an.QUOTE,after,p.sz,an.Q_WT,p.ls)
    qL=curve(f,639.,657.,(.54,.0,.42,1.))
    qR=curve(f,641.,659.,(.48,.0,.47,1.))
    left=p.dark_x-.5*p.dark_w
    right=p.dark_x+.5*p.dark_w
    L=p.x+127.*qL
    R=xR-156.*qR
    aL=smooth(qL,.88,.0)
    aR=smooth(qR,.83,.0)
    if outwards:
        u,v,aL,aR=release(f)
        L=p.x-u
        R=xR+v
    geom=wet_params(f,p)
    if f<642:wl,wr=left,right
    else:
        wl=geom['center'][0]-geom['radius']
        wr=geom['center'][0]+geom['radius']
    bl,_,br,_=ink_bounds(before,p.sz,an.Q_WT,p.ls)
    al,_,ar,_=ink_bounds(after,p.sz,an.Q_WT,p.ls)
    return [float(wl-br-L),float(al+R-wr),float(aL),float(aR),float(bl+L),float(1920.-ar-R)]
def audit():
    for k in range(639,657):
        a,b,c,d,_,_=check(k,False)
        x,y,z,t,l,r=check(k,True)
        print('%4d old %6.1f %6.1f %3.2f %3.2f | new %6.1f %6.1f %3.2f %3.2f | border %6.1f %6.1f' % (k,a,b,c,d,x,y,z,t,l,r))
    for mode in [False,True]:
        t=np.array([check(f,mode) for f in np.arange(639.,657.01,.125)])
        print('in hue',mode, 'min side clearances',[min(t[t[:,i+2]>.01,i]) for i in (0,1)])
if __name__=="__main__":audit()
