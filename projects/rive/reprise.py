"""An exit for button. Let "play" and pause share one position first."""
from motion import *
def lift(c,f,run,both,x_screen,y_screen,k,actor):
    if f<=1197:
        run.draw(c,INK)
        fill(c,both,linear((1288,457),(1350,592),['#ED5219','#E92836','#B00746']))
        return
    _,xx,_,h=actor
    t=smooth(f,1202,1228)
    sx=mix(20.8/276,k*h/960,t)
    xc=mix(1282.6,x_screen+xx*k-212*k*h/960,t)
    yc=mix(513.55,y_screen,t)+105*bump(f,1197,1235)
    left=xc-138*sx
    shift=smooth(f,1197,1208)
    fade=s(f,1197,1202)
    leave=s(f,1208,1215)
    take=run.part('play')
    right=bounds(take)[2]
    dx=mix(right,left-66+62*leave,shift)-right
    dy=yc-513.55-shift*(26.45+17*leave)
    if fade<1:
        remainder=run.part((4,11))
        l,_,r,_=bounds(remainder)
        sw=max(.1,(r-l-dx)/(r-l))
        sh=1-.29*fade
        stretch(c,remainder,INK,r,520,sw,sh,dy=dy-135*fade,a=1-fade)
        last=run.part((13,16));head=bounds(last)[0]
        stretch(c,last,INK,head,520,1-.13*fade,sh,dx=83*fade,dy=dy-124*fade,a=1-fade)
    sc=1-.29*shift-.41*leave
    stretch(c,take,INK,right,CY,sc,sc,dx=dx,dy=dy,a=1-leave)

