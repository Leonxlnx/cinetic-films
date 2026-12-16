"""Contour interpolation between properly shaped cuts of the same words.

Roboto and Google Sans variable outlines contain overlapping stems and
bowls. Resolve these per-glyph before matching the rings. Kerning, tracking,
optical size and slant remain properties of the actual source lettering.
"""
from typecase import *
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

@cache
def outlines(text,family,weight,width,tracking):
    face,font,em=typeface(family,weight,width,0)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    hb.shape(face,b,{'kern':True,'liga':True})
    ids=[g.codepoint for g in b.glyph_infos]
    if 0 in ids:raise ValueError('Missing glyph in '+family+' '+text)
    whole=shape(text,family,weight,tracking,width)[0]
    bounds=whole.computeTightBounds()
    x=.0;glyphs=[]
    for p,q in zip(font.getPaths(ids),b.glyph_positions):
        if p is not None:
            clean=sk.Simplify(p)
            loops=list(contours(clean))
            center=np.array((bounds.centerX()-x-q.x_offset,bounds.centerY()+q.y_offset))
            scale=np.array((bounds.width(),bounds.height()))
            glyphs.append(tuple((p-center)/scale for p in loops))
        x+=q.x_advance+tracking*em
    return tuple(glyphs)

@cache
def curve_table(v):
    count=9 if v==2 else 13
    t=np.linspace(0.,1.,count+1)[1:,None]
    if v==2:return np.hstack(((1.-t)**2,2.*t*(1.-t),t*t))
    if v==4:return np.hstack(((1.-t)**3,3.*t*(1.-t)**2,3.*t*t*(1.-t),t**3))
    raise ValueError(f'Unexpected path command {v}')

def contours(path):
    points=[]
    for cmd,raw in path:
        v=int(cmd)
        if v==0:
            points=[(raw[0].x(),raw[0].y())]
        elif v==1:
            points.append((raw[-1].x(),raw[-1].y()))
        elif v in {2,4}:
            points.extend((curve_table(v)@np.array([(p.x(),p.y()) for p in raw])).tolist())
        elif v==5:
            u=np.array(points);p=u[np.linalg.norm(u-np.roll(u,1,axis=0),axis=1)>.0001]
            if len(p)>=3 and abs(cv.contourArea(a(p),oriented=True))>.013:yield p
        else:raise ValueError('Only quadratic and cubic outlines are supported.')

def registration(text,x,y,size,weight,track,family,align=.0,width=100):
    p,em,advance=shape(text,family,weight,track,width)
    b=p.computeTightBounds()
    return (x+size*(b.centerX()/em-advance*align),y,b.width()*size/em,b.height()*size/em)

def unit(p):
    lo=p.min(axis=0);hi=p.max(axis=0)
    return (p-lo)/np.maximum(.00001,hi-lo)
def area(p):
    return cv.contourArea(a(p),oriented=True)
def contour_tag(p):
    lo=p.min(axis=0);hi=p.max(axis=0)
    return np.array([*np.mean((lo,hi),axis=0),*(hi-lo)*.31,abs(area(p))])

def density(u):
    v=np.diff(np.vstack((u,u[:1])),axis=0)
    return np.sqrt(np.sum(v*v,axis=1))

def rings(u,period=106):
    # A closed arc-length frame chooses the counter's starting point
    # without privileging where a type designer began the contour.
    steps=density(u)
    d=np.cumsum(np.hstack((0.,steps)));d/=d[-1]
    knots=np.arange(period,dtype=float)/period
    values=np.vstack((u,u[0]))
    q=np.stack([np.interp(knots,d,values[:,j]) for j in (0,1)],axis=1)
    return q,d

def vectors(x):
    direction=np.roll(x,-1,axis=0)-np.roll(x,1,axis=0)
    return direction/np.maximum(np.linalg.norm(direction,axis=1,keepdims=True),.0000001)

def align(a0,b0):
    # Same winding, then maximize coordinate and tangent correlation.
    if area(a0)*area(b0)<.0:b0=b0[::-1]
    A=unit(a0);B=unit(b0)
    p,d=rings(A);q,e=rings(B)
    x=np.hstack((p,.181*vectors(p)))
    y=np.hstack((q,.181*vectors(q)))
    corr=np.fft.ifft(np.fft.fft(x,axis=0).conj()*np.fft.fft(y,axis=0),axis=0).real
    k=int(np.argmax(corr.sum(axis=1)))
    # Pick a matching point in the interior of a long smooth edge,
    # leaving corners free to meet during transport.
    j=np.argmin(((x-np.roll(y,-k,axis=0))**2).sum(axis=1))
    first=float(j)/len(p);second=float((j+k)%len(p))/len(p)
    def split(u,d,z):
        j=min(len(u)-1,np.searchsorted(d,z,side='right')-1)
        w=(z-d[j])/max(1.e-9,d[j+1]-d[j])
        if w<.06:return np.roll(u,-j,axis=0)
        if w>.94:return np.roll(u,-j-1,axis=0)
        origin=(1.-w)*u[j]+w*u[(j+1)%len(u)]
        return np.vstack((origin,np.roll(u,-j-1,axis=0)))
    return split(a0,d,first),split(b0,e,second)

def detail(u):
    # Keep every corner and quadratic sample. Add intermediate points to
    # long straight edges so their corners meet exactly rather than slide.
    n=np.ceil(density(unit(u))*17.).astype('i4').clip(1,23)
    i=np.repeat(np.arange(len(u)),n)
    f=(np.arange(len(i))-np.repeat(np.cumsum(n)-n,n))/n[i]
    return (1.-f[:,None])*u[i]+f[:,None]*u[(i+1)%len(u)]
def transport(x,y):
    # Dynamic monotone correspondence on the two closed outline signals.
    # Moving by one edge on only one side has a light elastic cost.
    p,q=align(x,y);p,q=detail(p),detail(q)
    X,Y=unit(p),unit(q)
    A=np.hstack((X,.163*vectors(X)));B=np.hstack((Y,.163*vectors(Y)))
    cost=cdist(A,B,'sqeuclidean')
    n,m=cost.shape
    d=np.full((n+1,m+1),np.inf);d[0,0]=.0
    trace=np.zeros((n,m),dtype='i1')
    for k in range(n+m-1):
        i=np.arange(max(0,k+1-m),min(n,k+1))
        j=k-i
        t=np.stack((d[i,j],d[i,j+1]+.0024,d[i+1,j]+.0024),axis=0)
        d[i+1,j+1]=t.min(axis=0)+cost[i,j]
        trace[i,j]=t.argmin(axis=0)
    i=n-1;j=m-1;pairs=[]
    while i>=0 and j>=0:
        pairs.append((i,j))
        advance=trace[i,j]
        i-=int(advance!=2);j-=int(advance!=1)
    ids=np.asarray(pairs[::-1])
    return p[ids[:,0]],q[ids[:,1]]

@cache
def match(text,source,target):
    left=outlines(text,*source);right=outlines(text,*target)
    if len(left)!=len(right):raise ValueError('Glyph count differs in '+text)
    P=[];Q=[];ends=[]
    for original,final in zip(left,right):
        if len(original)!=len(final):
            raise ValueError(f'{text} contour counts {len(original)} and {len(final)}')
        if not original:continue
        if len(original)==1:pairs=[(0,0)]
        else:
            d=cdist([contour_tag(p) for p in original],[contour_tag(q) for q in final])
            pairs=list(zip(*linear_sum_assignment(d)))
        for i,j in pairs:
            p,q=transport(original[i],final[j]);P.extend(p);Q.extend(q);ends.append(len(P))
    return a(P),a(Q)-a(P),ends
def ink_at(c,text,source,target,position,amount,ink,lean=.0,o=1.):
    if o<=.001:return
    p,v,stops=match(text,source,target)
    coords=(p+v*amount).tolist();start=0
    loop=sk.Path()
    for stop in stops:
        loop.addPoly(list(map(tuple,coords[start:stop])),True)
        start=stop
    loop.setFillType(sk.PathFillType.kEvenOdd)
    x,y,w,h=position
    c.save();c.translate(x,y);c.skew(lean,.0);c.scale(w,h)
    c.drawPath(loop,paint(ink,o));c.restore()

