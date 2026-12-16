"""Alternative punctuation studies. Diagnostic frames only."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from rally import closing,spin
from controls import Cam,cursor,select
from poster import shade
from render import Stage
A='Two frames'
Bword='One rally'
font='Display'
szA=210.
szB=239.
sp=-.055
wA=width(A,szA,font,sp)
wB=width(Bword,szB,font,sp)
xA=(1920.-wA-157.)*.5
xB=(1920.-wB-56.)*.5
home=(xA+wA+92.,604.-65.)
target=(xB+wB+32.,604.-24.)
ink=0x09090B

def glyph(c,x0,y0,j,o=1.):
    s=[A,Bword][j]
    txt(c,s,x0,y0,[szA,szB][j],ink,font,sp,0,o=o,base=0.)
def line_start(g,b):
    if 80.03<b<82.68:
        q=ramp(b,80.04,81.57)
        cx=mix(2033.,xA+wA+119.,q)
        cy=mix(981.,559.,q)-sin(q*pi)*53.
        cursor(g.fg,cx,cy,1.16,b,[81.62],opacity=1-ramp(b,81.76,82.08))

def sheet(g,b,dark=False):
    c=g.c
    tone=0xCCCCCE if dark else PAPER
    c.clear(color(tone))
    visible=ramp(b,81.42,82.37)
    go=ramp(b,81.48,83.66)
    track=ramp(b,82.21,83.46)
    leave=ramp(b,83.15,84.36)
    y=.0 if dark else 552.
    z=zoom(1.,.381,glide(b,81.44,82.48))
    z=zoom(z,1.,glide(b,83.06,84.22))
    cam=Cam(960.+2550.*go,540.+y*go,z)
    a=1.-ramp(b,84.86,85.73)
    for i,(l,t) in enumerate([(0.,0.),(2550.,y)]):
        X,Y=cam.at(l,t)
        if X>1940 or X+1920.*z<-20.:continue
        ww,hh=1920.*z,1080.*z
        u=4.8*z
        rr(c,X,Y+4.*u,ww,hh,i=TEXT,o=.12,blur=4.*u)
        rr(c,X,Y,ww,hh,i=W)
        txt(c,['Start','End'][i],X,Y-10*u,11.5*u,SEL,'Text',-.015,0.)
        rr(c,X,Y,ww,hh,0,SEL,1.,1.4*u)
        cam.to(c)
        glyph(c,l+[xA,xB][i],t+604.,i)
        if i==0:disk(c,*home,24,ink,track)
        if i==1:disk(c,l+target[0],t+target[1],24,ink,1.-track)
        c.restore()
    view=g.fg
    bx,by=cam.at(*home)
    scale=65.*z
    select(view,bx,by,scale,3.8*z,b,False,True,visible)
    x=bx+scale
    x2,y2=cam.at(2550.,y+540.)
    u=5.1*z;d=.48*(x2-x)
    if 81.51<b<84.28:
        path(view,[(x,by),(x+d,by,x2-d,y2,x2,y2)],2.*u,SEL,visible)
        disk(view,x,by,5.6*u,W)
        disk(view,x,by,5.6*u,SEL,visible,2.*u)
        path(view,[(x2-8*u,y2-7*u),(x2,y2),(x2-8*u,y2+7*u)],2.2*u,SEL,visible)
    xx=mix(home[0],2550.+target[0],track)
    yy=mix(home[1],y+target[1],track)-sin(pi*track)*184.
    x,y=cam.at(xx,yy)
    r=mix(mix(65.,141.,sin(pi*track)),24.,leave)*z
    fade=1-ramp(b,83.74,84.33)
    shade(c,x,y,r,1.,.5*fade)
    if fade>.001:
        ax,ay,az=spin(b)
        g.ball(x,y,r,ax=ax,ay=ay,az=az)
    disk(view,x,y,r+1.6,ink,1.-fade)
    line_start(g,b)

def stack(g,b):
    c=g.c
    c.clear(color(W))
    go=out(b,81.62,83.54)
    drop=ramp(b,81.91,83.4)
    layer(c,1.)
    glyph(c,xA,604.-139.*go,0)
    disk(c,home[0]-46.,604.-139.*go-19.,21.5,ink,drop)
    box(c,0.,516.,1920.,323.)
    glyph(c,xB,743.+266.*(1-go),1,go)
    c.restore()
    x=mix(home[0],target[0],drop)+75.*sin(pi*drop)
    y=mix(home[1],743.-24.,drop)-214.*sin(pi*drop)
    r=mix(65.,24.,drop)
    alpha=ramp(drop,.72,.99)
    shade(c,x,y,r,1.,.5*(1.-alpha))
    if alpha<1.:
        ax,ay,az=spin(b)
        g.ball(x,y,r,ax=ax,ay=ay,az=az)
    disk(g.fg,x,y,r+1.6,ink,alpha)
    line_start(g,b)
def compare():
    w=448;h=w*9//16
    stage=Stage(w,0)
    strips=[]
    for j,f in enumerate([closing,stack,sheet]):
        row=[]
        for beat in [81.7,82.58,83.26,84.39]:
            guard.budget(ROOT)
            src=np.frombuffer(stage.photo(f,beat),np.uint8).reshape((h,w,3))
            row.append(cv.copyMakeBorder(src,1,1,1,1,cv.BORDER_CONSTANT,value=(222,222,222)))
        strips.append(np.hstack(row))
    cv.imwrite(str(S/'choice.jpg'),cv.cvtColor(np.vstack(strips),cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
compare()
