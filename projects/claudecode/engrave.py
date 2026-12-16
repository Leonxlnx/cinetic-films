"""The line below preview(x) opens at the insertion point into the actual audio data."""
from interface import *

def normal(camera):
    x,y,z,yaw,pitch,roll,f,ox,oy=camera
    u,v,w=map(radians,(yaw,pitch,roll))
    a=-sin(u)*cos(v)
    b=-sin(v)
    d=cos(u)*cos(v)*z/f
    return ((a*cos(w)-b*sin(w))*z+d*x,(a*sin(w)+b*cos(w))*z+d*y,d)

def interior(t,gap,x0):
    distance=min(22.,gap*.241)*visible(t,660.,682.,755.,829.)
    colour=wind(718.,746.,t,.471,2.38)
    release=wind(810.,846.,t,.49,2.32)
    open_=wind(662.,704.,t,.412,2.14)
    strike=lerp(x0,1674.,wind(685.,743.,t,.44,2.51))
    reach=1640.*wind(678.,712.,t,.374,2.43)
    pressure=wind(719.,744.,t,.48,2.70)
    glow=visible(t,679.,700.,730.,752.)
    lamp=-42.+2120.*wind(618.,770.,t,.432,2.33)
    arrival=visible(t,637.,669.,683.,717.)
    top=mix(mix('40180F','F17F59',colour),'D46A48',release)
    bottom=mix(mix('612417','FFB17C',colour),'F28C60',release)
    return {
        'uSlot':(gap,distance,open_,release),
        'uSweep':(strike,reach,pressure,glow),
        'uLight':(x0,lamp,arrival,colour),
        'uTop':top,'uBottom':bottom
    }

class Inset:
    def __init__(self,c,a):
        self.c=c
        self.tex=a.tex
        self.shader=program(c.gl,'flat','inset')
        self.surface=c.gl.vertex_array(self.shader,[])
    def draw(self,t,pl,camera,gap,point):
        c=self.c
        c.flush()
        self.tex.use(0)
        data=interior(t,gap,point)
        data.update(uOrigin=pl.p,uRight=pl.a,uDown=pl.b,uDepth=normal(camera),uWave=0)
        for k,r in data.items():self.shader[k]=r
        self.surface.render(gl.TRIANGLE_STRIP,vertices=4)

def inset(c,a,t,pl,camera,gap,point):
    if not hasattr(c,'trench'):c.trench=Inset(c,a)
    c.trench.draw(t,pl,camera,gap,point)

