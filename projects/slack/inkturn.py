"""Lay type down as if it were coming over the nip of a printing drum.

The surface is cylindrical in the direction across the axis. Once a point has
passed the tangent, it goes flat and stays at the shaped outline's exact place.
All visible strokes retain a continuous first derivative through that join.
"""
from studio import *

@lru_cache(maxsize=256)
def outline(data):
    # Decompose each contour only once. Using the source's quadratic controls
    # here retains the counters and the original nonzero winding rule.
    groups=[]
    source=sk.Path()
    source.readFromMemory(data)
    for verb,v in source:
        if verb==sk.Path.kMove_Verb:
            groups.append([tuple(v[0])])
        elif verb!=sk.Path.kClose_Verb:
            xy=np.asarray([tuple(q) for q in v],dtype=float)
            n=max(1,int(np.ceil(np.linalg.norm(np.diff(xy,axis=0),axis=-1).sum()*0.76)))
            a=np.arange(1,n+1,dtype=float)/n
            p=[]
            for j in range(len(xy)):
                p.append(comb(len(xy)-1,j)*(1.-a)**(len(xy)-1-j)*a**j)
            groups[-1].extend(np.stack(p,axis=1)@xy)
    return tuple(np.asarray(z,dtype=float) for z in groups if z)

def project(c,part,x,base,advance,tint,front,radius=54.,axis=.105):
    if advance<=.001:return
    if advance>=.999:
        part.draw(c,x,base,tint,'origin','baseline')
        return
    co,si=cos(axis),sin(axis)
    s0=min(co*part.l,co*part.r)+min(si*part.t,si*part.b)
    s1=max(co*part.l,co*part.r)+max(si*part.t,si*part.b)
    edge=mix(s0-radius*(pi*.5-1.),s1+radius,advance)
    r=edge-radius
    final=edge+radius*(pi*.5-1.)
    # Register the nearest ink edge, including the oblique projection.
    # x' is monotone in x. Its largest shift at the near edge is therefore
    # at the y extreme farthest around the drum. Hold that point clear
    # of the preceding word until the tangent has passed it.
    corner=min(co*part.l,co*part.r)+max(si*part.t,si*part.b)
    reach=max(0.,corner-r)
    x+=co*(reach-radius*sin(min(reach/radius,pi*.5)))
    run=sk.Path()
    for g in part.marks:
        left,top,right,bottom=ink_bounds(g.path)
        if min(left*co,right*co)+min(si*top,si*bottom)>=final:continue
        if max(left*co,right*co)+max(si*top,si*bottom)<=r:
            run.addPath(g.path)
            continue
        for pts in outline(bytes(g.path.serialize())):
            u=co*pts[:,0]+si*pts[:,1]
            amount=np.maximum(u-r,0.)
            shift=amount-radius*np.sin(np.minimum(amount/radius,pi*.5))
            shown=pts-shift[:,None]*np.array([[co,si]])
            run.addPoly([sk.Point(*pair) for pair in shown.tolist()],True)
    rim=blend(front,FELT,.42)
    p=linear(((r-9.)*co,(r-9.)*si),(edge*co,edge*si),
             [tint,tint,blend(front,tint,.58),front,rim],[0.,.21,.56,.88,1.])
    with save(c,x,base):
        mark(c,run,p)

FELT=0x311134
