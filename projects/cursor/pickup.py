"""The return of the pointer disturbs the print and presses it to one line."""
from wetland import *
from spatter import Drop
@memo(None)
def collar():
    # A few much smaller, heavier beads in the colors of the right lip.
    rng=ran.Random(375)
    samples=[]
    for family,angle,velocity,total in (('lapis',323.,20.,11),('straw',281.,19.,7),('oxide',249.,18.,4)):
        for q in jet(1431.,631.,angle,velocity,11.,1.,family,rng,total,.1,.59):
            samples.append(q._replace(start=q.start*.38,life=rng.uniform(18.,31.),g=2.7*q.g))
    return tuple(samples)
class Fold:
    def __init__(self,f,ptr,front,row,columns=39):
        self.f=f
        self.t=f-2076.
        self.row=row
        self.columns=columns
        self.x=front
        self.y=ptr.y
        self.dent=smooth(self.t,0.,1.62)*exp(-.117*self.t)*(1.-smooth(self.t,12.,23.))
        self.distance=self.t*14.1+18.
        self.crest=smooth(self.t,0.,2.3)*exp(-.073*self.t)*(1.-smooth(self.t,17.,25.))
        self.pinch=smooth(f,2104.,2111.)*(1.-smooth(f,2125.,2131.))
        self.edge=self.plane() if self.pinch>.0001 else None
        self.bands={}
        for u in coords(columns):
            lag=(1.-u)*8.2
            k=ease(f,2081.+lag,2112.+lag,(.57,.013,.21,1.))
            self.bands[u]=k,sin(k*pi)
    def plane(self):
        # The blade touches the paper precisely at the pointer's tip.
        def x_at(y):
            d=y-self.y
            bias=1.-exp(-d*d/3000.)
            lag=-.156*d+24.*bias
            lip=(.98*sin(.15*d)+1.55*sin(.051*d)+.71*sin(.36*d))*bias
            return self.x+self.pinch*(lag+lip)
        e=sk.Path().moveTo(x_at(-1.),-1.)
        for y in range(int(self.row)-328,int(self.row)+329,4):e.lineTo(x_at(y),y)
        e.lineTo(x_at(H+2.),H+2.)
        e.lineTo(W+320.,H+2.).lineTo(W+320.,-2.)
        return e.close()
    def left(self,c):
        if self.edge is None:clip(c,0.,0.,self.x,H)
        else:c.clipPath(self.edge,sk.ClipOp.kDifference,doAntiAlias=True)
    def right(self,c):
        if self.edge is None:clip(c,self.x,0.,W-self.x,H)
        else:c.clipPath(self.edge,sk.ClipOp.kIntersect,doAntiAlias=True)
    def __call__(self,x,y,u,v):
        # First, a pressure depression followed by a diminishing curved wave.
        # The pigment texture carries this response even in the blue depths.
        if self.crest>.0001 and x>862.:
            dx=x-1431.-1.4*self.t
            dy=y-631.
            r=hypot(dx,.92*dy)+.01
            d=(r-self.distance)/51.
            a=29.*self.crest*exp(-.5*d*d)
            k=a/r
            x+=dx*k
            y+=dy*k+31.*self.dent*exp(-r*r/19726.)
        k,bend=self.bands[u]
        x=X+(x-X)*(1.+.33*k)+36.*bend*(.7-v)
        reserve=.143+.032*exp(-((x-X)/267.)**2)
        y=lerp(y,self.row+(y-Y)*reserve,k)
        y+=39.*bend*sin(6.7*u+v-1.6)+21.*bend*(u-.5)
        if self.pinch>.001:
            # Compression ahead of the blade, a slight increase in thickness.
            a=exp(-((x-self.x)/98.)**2)*self.pinch
            x-=24.*a
            y+=(y-self.row)*.205*a
        return x,y
