"""An ink note pressed out of the typeset contours.

The near face is the original HarfBuzz path. Each quadratic edge produces
a strip of side faces. A common projected bend deforms the whole section,
including the counters. The legs remain solid when two letters clap.
"""
from song import *

@dataclass(frozen=True)
class Topology:
    p:np.ndarray
    n:np.ndarray
    edge:np.ndarray

def section(path):
    # Evaluate quadratic contours in true font coordinates. At hard
    # corners both tangents survive, with their own normal and shade.
    points=[];normals=[];edges=[]
    for verb,v in path:
        if verb in (sk.Path.kMove_Verb,sk.Path.kClose_Verb): continue
        x=np.array([(e.x(),e.y())for e in v],np.float64)
        if len(x)==2:
            p=x
            d=np.tile(x[1]-x[0],(2,1))
        elif len(x)==3:
            delta=np.max(abs(x[0]-2*x[1]+x[2]))
            count=max(3,min(19,ceil(sqrt(delta/.57))))
            r=np.linspace(0,1,count+1)[:,None]
            p=(1-r)**2*x[0]+2*r*(1-r)*x[1]+r*r*x[2]
            d=(1-r)*(x[1]-x[0])+r*(x[2]-x[1])
        else: raise ValueError(f'Unexpected edge with {len(x)} points')
        n=d[:,[1,0]]*[1,-1]
        n/=np.maximum(.00001,np.linalg.norm(n,axis=1)[:,None])
        j=len(points)
        edges.extend((j+i,j+i+1)for i in range(len(p)-1))
        points.extend(p)
        normals.extend(n)
    return Topology(np.asarray(points),np.asarray(normals),np.asarray(edges,np.int32))

@lru_cache(maxsize=24)
def facets(n,points,edges):
    links=np.frombuffer(edges,dtype=np.int32).reshape(-1,2)
    a=links[:,0];b=links[:,1];k=points
    one=np.array([a,a+k,b,b,a+k,b+k]).T
    return (one[None,:,:]+np.arange(n)[:,None,None]*k).reshape(-1,3)

def surface(c,path,geo,dx,dy,arc,sway,tint,sheen=0,light=0,tight=False):
    D=hypot(dx,dy)
    if D<.48:return
    g=geo
    count=len(g.p)
    n=min(64,60000//count-1,max(3,round((D+.5*abs(arc))/10)))
    u=np.linspace(1,0,n+1)[:,None]
    xgate=dx*u+arc*np.sin(pi*u)*(1-.32*u)+sway*np.sin(2*pi*u)*np.sin(pi*u)
    ygate=dy*u
    # No resampling of the front cap. The mesh contains only its sides.
    with local(c,float(xgate[0,0]),float(ygate[0,0])):
        paint(c,path,blend(tint,INK,.21))
    pos=np.empty((n+1,len(g.p),2),np.float32)
    pos[:,:,0]=xgate+g.p[:,0]
    pos[:,:,1]=ygate+g.p[:,1]
    # The rail's changing incidence controls both local shade and
    # occlusion. Draw back to front and discard inward-facing triangles.
    tx=-np.gradient(xgate,axis=0)
    ty=dy/n
    motion=np.sqrt(tx**2+ty**2)
    ax=tx/motion
    ay=ty/motion
    nn=g.n[:,0]*ax+g.n[:,1]*ay
    other=g.n[:,1]*ax-g.n[:,0]*ay
    orientation=np.maximum(0,(nn[1:]+nn[:-1])*.5)
    coverage=orientation[:,g.edge].max(-1)
    connections=facets(n,count,g.edge.tobytes())
    ids=connections[np.repeat(coverage.reshape(-1)>1e-5,2)].reshape(-1)
    if not len(ids):return
    # Grazing highlights stay restrained. A narrow thread of reflection
    # passes down the outer surface in synchrony with the held vowel.
    bright=.33*nn+.27*other+.13*np.cos(pi*1.7*u+light)
    shine=.27*np.exp(-((u-.35-.23*sin(sheen))/.125)**2)
    amount=np.clip(bright+shine-.405-.11*u,-.48,.65)
    if tight:
        amount=np.clip(.52*amount+.08*np.tanh(other*8.6),-.38,.35)
    a=np.asarray(rgb(tint),float)[None,None,:]
    diff=(np.maximum(0,amount)[:,:,None]*(np.asarray(rgb(SNOW))-a)
        +np.maximum(0,-amount)[:,:,None]*(np.asarray(rgb(INK))-a))
    col=np.asarray(np.clip(a+diff,0,255),np.uint32)
    argb=0xff000000+(col[:,:,0]<<16)+(col[:,:,1]<<8)+col[:,:,2]
    vertices=list(zip(pos[:,:,0].ravel().tolist(),pos[:,:,1].ravel().tolist()))
    try:
        msh=sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode,
            vertices,None,argb.reshape(-1).tolist(),ids.tolist())
    except TypeError as exc:
        raise ValueError(str(exc)[:280]) from None
    c.drawVertices(msh,ink(SNOW),sk.BlendMode.kModulate)

@lru_cache(maxsize=30)
def typographic_topology(first,last,size,i):
    a=bar(first,last,size)
    z=a.pieces[i]
    return z.path,section(z.path)

def study(c):
    wash(c,PAPER)
    L=bar('Play','louder',222).line
    x,y=L.origin()
    parameters=[(-85,-321,61,24,YOLK),(83,242,-54,16,LILAC),
                (49,-151,37,8,YOLK),(110,399,48,-31,LILAC)]
    with local(c,x,y):
        for i,k in enumerate(parameters):
            p,g=typographic_topology('Play','louder',222,i)
            surface(c,p,g,*k,.84,.12)
        paint(c,L.full,INK)

if __name__=='__main__':still(study,'emboss.png')
