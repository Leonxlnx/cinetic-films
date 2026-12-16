"""The version is an opening movie credit under the hand-off to Layout.

The first composition is a true optical crop of Blender's Layout, centered
on the selected object. As it withdraws, the enclosing controls arrive in
their exact factory relationship to the pair of camera and light objects.
"""
from direction import *

def title(c,t,x=960.,y=733.,size=62.):
    opacity=1.-smooth(t,34.,42.)
    if opacity<.003:return
    alpha=f'{round(opacity*255):02X}'
    txt(c,'Blender 5.2 LTS',x,y-8.*(1.-opacity),size,alpha+'F3F4F6',510,.5,-.022)

def launch(f,t):
    slide=follow(t,-7.,34.,.42)
    q=soft(t,28.,45.)
    # The orange stroke is the normal object selection in Solid view.
    p=replace(LAUNCH,az=LAUNCH.az-27.*(1.-slide),el=LAUNCH.el-8.*(1.-slide),
              gridOpacity=.52+.48*smooth(t,28.,43.))
    mag=mix(2.31-.23*slide,1.,q)
    origin=np.asarray(p.dest)
    offset=blend(vec(960.,421.),origin,q)-origin*mag
    p=replace(p,span=p.span/mag,dest=tuple(origin*mag+offset),ui=mag)
    def gui(c):
        E.layout(c,p,offset,mag,helpers=f>=35)
        title(c,t)
        if f>=37:
            pt=curved(t,34,49,(1180.,705.),(1106.,558.),(870.,498.),(833.,520.),follow)
            E.pointer(c,*pt,1.36,contact(t,43))
    return Plan(p,gui,n=8 if 32<=f<=45 else 6,shutter=.29,graphics=4 if 32<=f<=45 else 1)

