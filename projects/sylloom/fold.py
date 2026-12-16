"""A moving fold travels through live type. Width, weight and the cut are
driven independently. Both surfaces come from two compatible masters of the
same shaped run, never from a raster character or a second painted text.
"""
from emboss import Topology,surface
from song import *
from editor import HONEY

@dataclass(frozen=True)
class Master:
    p:np.ndarray
    n:np.ndarray

@dataclass(frozen=True)
class Form:
    light:Master
    heavy:Master
    edges:np.ndarray
    contours:list
    bounds:tuple
    raw:sk.Path

def samples(points,steps):
    x=np.array([(e.x(),e.y())for e in points])
    t=np.linspace(0,1,steps+1)[:,None]
    if len(points)==2:
        p=(1-t)*x[0]+t*x[1]
        d=np.tile(x[1]-x[0],(len(t),1))
    else:
        p=(1-t)**2*x[0]+2*t*(1-t)*x[1]+t*t*x[2]
        d=(1-t)*(x[1]-x[0])+t*(x[2]-x[1])
    n=d[:,[1,0]]*[1,-1]
    n/=np.maximum(.00001,np.linalg.norm(n,axis=1)[:,None])
    return p,n

def form(light,dark):
    b=light.computeTightBounds()
    heavy=place(dark,b.centerX(),b.centerY())
    assert light.isInterpolatable(heavy)
    loops=[]
    edges=[]
    v=[[],[]]
    count=0
    start=0
    for (a,p),(b,q) in zip(light,heavy):
        assert a==b
        if a==sk.Path.kMove_Verb:
            start=count
            continue
        if a==sk.Path.kClose_Verb:
            loops.append(slice(start,count))
            continue
        span=sum(hypot(j.x()-i.x(),j.y()-i.y())for i,j in zip(p,p[1:]))
        m=ceil(span/4.7)
        if len(p)==3:
            delta=max(abs(p[0].x()+p[2].x()-2*p[1].x()),abs(p[0].y()+p[2].y()-2*p[1].y()))
            m=max(m,ceil(sqrt(delta/.205)))
        m=max(m,1)
        for k,r in enumerate((p,q)):
            v[k].append(samples(r,m))
        edges.extend((j,j+1)for j in range(count,count+m))
        count+=m+1
    masters=[]
    for letter in v:
        masters.append(Master(*(np.vstack(z)for z in zip(*letter))))
    return Form(*masters,np.asarray(edges,np.int32),loops,box(light),light)

@lru_cache(maxsize=48)
def voice_form(first,last,size,i,j):
    A=bar(first,last,size).line
    B=bar(first,last,size,556).line
    return form(A.slice(i,j),B.slice(i,j))

def loop_path(points,contours):
    p=sk.Path()
    for s in contours:
        z=points[s]
        p.addPoly(list(zip(z[:,0].tolist(),z[:,1].tolist())),True)
    return p

def crease(g,mass,direction,amount,travel,span,shear):
    # The paper moves in the direction of the normal to its fold.
    # An analytic displacement with bounded slope preserves counter shape.
    pos=g.light.p+(g.heavy.p-g.light.p)*mass
    norm=g.light.n+(g.heavy.n-g.light.n)*mass
    axis=np.asarray(direction,float)
    axis/=np.linalg.norm(axis)
    along=pos@axis
    orth=np.array([-axis[1],axis[0]])
    lo,hi=float(along.min()),float(along.max())
    center=lerp(lo-span*.97,hi+span*.97,travel)
    r=np.clip((along-center)/span*.5+.5,0,1)
    smooth=r*r*(3-2*r)
    bias=clamp((center-lo)/max(1,hi-lo))
    loss=.70*span*amount
    bulge=shear*amount
    # Hold the outside silhouette in register before and after the crease.
    flat=smooth-1+bias
    t=np.sin(pi*smooth)
    deformed=pos-loss*flat[:,None]*axis+bulge*t[:,None]*orth
    slope=3*r*(1-r)/span
    n0=norm@axis
    n1=norm@orth
    # Inverse transpose of the local contour Jacobian.
    v0=(n0-n1*bulge*slope*pi*np.cos(pi*smooth))/np.maximum(.1,1-loss*slope)
    normal=axis*v0[:,None]+orth*n1[:,None]
    normal/=np.maximum(.00001,np.linalg.norm(normal,axis=1)[:,None])
    cp=center-loss*(bias-.5)
    half=span-.5*loss
    return Topology(deformed,normal,g.edges),cp,axis,orth,half

def pressing(c,g,force,travel,direction,lip,tint,front,mass=None,span=29,shear=4,sign=1,body=INK):
    if force<.001:
        paint(c,g.raw,body)
        return
    if mass is None:mass=force
    changes=crease(g,mass,direction,force,travel,span,shear)
    data,center,n,n1,h=changes
    cap=loop_path(data.p,g.contours)
    x,y=lip
    # Keep the thickest part of the projection within two real strokes.
    surface(c,cap,data,x*force,y*force,4*sign*force,0,tint,travel,0,True)
    shade=blend(body,front,force)
    paint(c,cap,shade)
    if -.015<travel<1.015 and force>.024:
        # A pair of lit facets on the face travels with the fold.
        local_x,local_y=n*center
        angle=atan2(n[1],n[0])*180/pi
        with mask(c,cap):
            with local(c,local_x,local_y,1,1,angle):
                a=blend(shade,tint,.66*force)
                b=blend(shade,tint,.15*force)
                gleam=blend(a,SNOW,.26*force)
                c.drawRect(sk.Rect.MakeLTRB(-h,-2200,h,2200),
                    grad(c,(-h,0),(h,0),[shade,b,a,gleam,b,shade],[0,.25,.46,.51,.525,1]))

def foldtest(c):
    wash(c,PAPER)
    L=bar('Play','louder',238).line
    with local(c,*L.origin()):
        for i,j,travel,axis,lip,tint,front in (
                (0,2,.63,(1,.29),(-19,-24),YOLK,HONEY),
                (2,4,.63,(-1,.29),(19,-24),YOLK,HONEY),
                (5,7,.54,(0,-1),(-7,33),LILAC,PURPLE),
                (8,12,.73,(1,.36),(-12,-19),YOLK,HONEY),
                (12,14,.32,(1,-.38),(22,31),LILAC,PURPLE)):
            g=voice_form('Play','louder',238,i,j)
            pressing(c,g,.91,travel,axis,lip,tint,front,span=31,shear=3)

if __name__=='__main__':still(foldtest,'folded.png')
