"""The last few words take a real dot impression.

Start with cells at the cover’s cyan screen angle, under magnification.
A single wave of pressure travels along the line. Each cell enlarges until
its neighbours overlap. Printed silhouettes are the original glyph curves.
"""
from studio import *

@lru_cache(maxsize=42)
def cells(g,pitch,angle):
    co,si=cos(radians(angle)),sin(radians(angle))
    ext=np.array([[g.l,g.t],[g.r,g.t],[g.r,g.b],[g.l,g.b]])
    axis=np.array([[co,si],[-si,co]])
    limits=(ext@axis)/pitch
    (lx,ly),(rx,ry)=np.floor(limits.min(0)-1).astype(int),np.ceil(limits.max(0)+1).astype(int)
    a,b=np.meshgrid(np.arange(lx,rx+1),np.arange(ly,ry+1))
    xy=np.stack((a.ravel(),b.ravel()),axis=1)@axis.T*pitch
    x,y=xy.T
    retain=(x>g.l-pitch)&(x<g.r+pitch)&(y>g.t-pitch)&(y<g.b+pitch)
    x=x[retain];y=y[retain]
    u=(x-g.l+pitch)/(g.w+2.*pitch)
    v=(y-g.t+pitch)/(g.h+2.*pitch)
    return x,y,u,v

STATIONS=((2335.,2348.),(2340.,2353.),(2346.,2359.),(2351.44,2362.))
PITCH=8.95

@lru_cache(maxsize=42)
def run_data(line,g,pitch):
    x,y,u,v=cells(g,pitch,15.)
    pressure=.817*u+.143*(1.-v)+.021*(1.+np.sin(5.42*u+3.12*v))
    result=[]
    for m in g.marks:
        ch=line.span(m.start,m.end)
        active=(x>ch.l-pitch)&(x<ch.r+pitch)
        result.append((ch,x[active],y[active],pressure[active]))
    return tuple(result)

def turn(c,line,g,progress,ink,lead,bow=53.,pitch=PITCH):
    if progress>.999:
        mark(c,g.path,ink)
        return
    if progress<=.002:return
    q=progress*1.41
    for ch,x,y,pressure in run_data(line,g,pitch):
        force=np.clip((q-pressure)/.41,0.,1.)
        if force.max()<=.001:continue
        amount=(q-.817*(ch.cx-g.l)/g.w-.059)/.41
        if force.min()>=.997 and amount>=1.05:
            mark(c,ch.path,ink)
            continue
        r=swing(amount,-.28,1.05,.44,1.56,2.4)
        zy=1.-.44*(bow/53.)*(1.-r)
        dy=(1.-r)*bow
        coverage=force*force*(3.-2.*force)
        radius=.776*np.sqrt(coverage)*pitch
        paths=[sk.Path() for _ in range(7)]
        for xx,yy,rad,f in zip(x,y,radius,force):
            if rad<.21:continue
            k=min(6,int(f*6.86))
            paths[k].addCircle(float(xx),float(yy),float(rad))
        with save(c,ch.cx,ch.cy+dy,1.,0.,zy=zy,origin=(ch.cx,ch.cy)):
            c.clipPath(ch.path,doAntiAlias=True)
            for k,shape in enumerate(paths):
                if shape.isEmpty():continue
                shade=blend(lead,ink,ease(k,0.,6.))
                mark(c,shape,shade)

def matrix(c,t,x,z,line,parts,ink,lead,bow=53.,pitch=PITCH):
    with save(c,x,CY,z,origin=(line.l,line.cy)):
        for (start,end),g in zip(STATIONS,parts):
            turn(c,line,g,out(t,start,end,1.85),ink,lead,bow,pitch)
