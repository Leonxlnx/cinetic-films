"""The original Anthesis controls, using the same breakpoints as site.html."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from dataclasses import dataclass
from vector import *

def limit(x,lo,hi):return min(hi,max(lo,x))
def transfer(a,b,t):return a+(b-a)*t

@dataclass(frozen=True)
class View:
    w:float
    h:float
    widening:float|None=None

    @property
    def mobile(self):return self.w/self.h<=1.

    @property
    def head(self):
        if self.widening is not None:return self.h*transfer(.085,.078,self.widening)
        if self.h<=460:return 34.
        return max(56.,self.h*.085) if self.mobile else limit(self.h*.078,44.,119.)

    @property
    def base(self):
        if self.widening is not None:return self.h*(1.-transfer(.132,.0925,self.widening))
        if self.h<=460:return self.h-32.
        distance=max(75.,.132*self.h) if self.mobile else limit(.0925*self.h,49.,138.)
        return self.h-distance

    @property
    def side(self):return 13. if self.w<=339. else (16. if self.w<=380 else limit(.046*self.w,23.,124.))

    @property
    def knob(self):return 21. if self.h<=460 else limit(.0177*self.w,25.,50.)

    @property
    def rail(self):
        if self.widening is not None:
            # At either end these equal the site's own CSS measurements.
            # The film interpolates the reflow during the editorial crossing.
            return transfer(390.*.60,1440.*.302,self.widening)-self.knob
        if self.w<=280:return .53*self.w-self.knob
        if self.h<=460:return .32*self.w-self.knob
        e=.60*self.w if self.mobile else limit(.302*self.w,168.,860.)
        return e-self.knob

    def dot(self,t):return self.w*.5+(t-.5)*self.rail

    @property
    def icon_distance(self):
        gap=.017*self.w if self.mobile else limit(.0146*self.w,12.,42.)
        if self.w<=280.:gap=.01*self.w
        if self.widening is not None:gap=transfer(390.*.017,1440.*.0146,self.widening)
        button=limit(.024*self.w,40.,70.)
        return .5*(self.rail+self.knob+button)+gap

    def play_bounds(self):
        return self.w*.5-57.,self.base-21.,114.,42.

def intro(c,v,spinning=True,amount=1.):
    if amount<.002:return
    size=20. if v.w<=380. or v.h<=460. else limit(.016*v.w,22.,44.)
    if v.w<=339.:size=18.
    x=v.side;y=v.head
    if v.w>280.:
        stamp(c,'BRAND',x+size*.64,y,size*1.28,ROSE,amount)
        x+=size*1.67
    label(c,"Anthesis",x,y,size,MIST,500,-.043,0,amount)
    nav=14. if v.w<=380 else limit(.0114*v.w,15.,31.)
    if v.w<=339.:nav=13.
    x=v.w-v.side
    stamp(c,'EXPAND',x-.47*nav,y,.94*nav,MIST,amount)
    label(c,'Field notes',x-1.46*nav,y,nav,MIST,400,-.022,1,amount)
    gap=8. if v.mobile else limit(.0155*v.w,18.,42.)
    if v.w<=339.:gap=2.
    if v.widening is not None:gap=transfer(8.,1440.*.0155,v.widening)
    x-=1.46*nav+advance('Field notes',nav,400,-.022)+gap
    stamp(c,'PAUSE' if spinning else 'START',x-1.134*nav,y,1.447*nav,MIST,amount)

def shade(c,v,a=1.):
    ramp(c,0.,v.h*.65,v.w,v.h*.35,0x04110d,0x04110d,0.,.71*a)

def play_control(c,v,playing=False,hot=0.,tap=0.,amount=1.):
    if amount<.002:return
    x,y,w,h=v.play_bounds()
    with move(c,x+w*.5,y+h*.5,1.-.048*tap,alpha=amount,bounds=rect(x-9,y-9,w+18,h+18)):
        panel(c,-57,-20.,114.,42.,0x020705,22.,.19,sigma=5.1)
        panel(c,-57,-21.,114.,42.,blend(MIST,ROSE,.71*hot),21.)
        if playing:
            for d in (-30.8,-25.5):segment(c,d,-4.58,d,4.58,BARK,2.38)
            label(c,'Pause',9.,0.,16.,BARK,500,-.02)
        else:
            play(c,-23.,0.,7.53,BARK)
            label(c,'Play',9.5,0.,16.,BARK,500,-.02)

def grip(c,x,y,knob=25.,hover=0.,tap=0.,a=1.,lines=1.):
    if a<.002:return
    n=knob*(1.-.06*tap)
    circle(c,x,y+knob*.093,n*.5,0x08130b,.28*a,sigma=knob*.131)
    if hover>.001:circle(c,x,y,n*.5+7.,ROSE,.16*hover*a)
    circle(c,x,y,n*.5,ROSE,a)
    for d in (-1.,1.):
        q=x+d*n*.085
        segment(c,q,y-.116*n,q,y+.116*n,BARK,max(1.3,n*.048),lines*a)

def readout(c,v,x,t,a=1.):
    y=v.base-.86*v.knob
    size=14. if v.h<=460 else limit(.0109*v.w,16.,30.)
    total=f'{int(.5+t*100.)}%'
    label(c,total,x,y-size*.56,size,MIST,450,-.024,.5,a,True)

def slider(c,v,t,hover=0.,tap=0.,amount=1.,number=1.,icons=1.,griplines=1.,value=None):
    if amount<.002:return
    start=v.dot(0.);end=v.dot(1.)
    x=v.dot(t);y=v.base
    icon=limit(.0198*v.w,28.,58.)
    stamp(c,'BUD',v.w*.5-v.icon_distance,y,icon,MIST,amount*icons)
    stamp(c,'OPEN',v.w*.5+v.icon_distance,y,icon,ROSE,amount*icons)
    segment(c,start,y,end,y,MIST,3.,.32*amount)
    if t>.001:segment(c,start,y,x,y,ROSE,3.,amount)
    grip(c,x,y,v.knob,hover,tap,amount,griplines)
    readout(c,v,x,t if value is None else value,amount*number)

def hud(c,v,t,*,version='slider',spinning=True,hot=0.,tap=0.,amount=1.,playing=False,value=None,shading=True):
    if amount<.002:return
    if shading:shade(c,v,amount)
    intro(c,v,spinning,amount)
    if version=='play':play_control(c,v,playing,hot,tap,amount)
    elif version=='slider':slider(c,v,t,hot,tap,amount,value=value)
