from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from edge import *
from centering import regions,optical
import openbook,json

def hull(rectangle):
    x,y,a,b=rectangle
    return np.array([[x,y],[x+a,y],[x+a,y+b],[x,y+b]])
def gaps(a,b):
    # For each of the two convex ink enclosures, check every edge normal.
    # A positive separating projection is a lower bound on true clearance.
    out=-1.e6
    for ring in [a,b]:
        d=np.roll(ring,1,axis=0)-ring
        normal=np.column_stack((-d[:,1],d[:,0]))/np.sqrt((d*d).sum(axis=1))[:,None]
        one=a@normal.T;two=b@normal.T
        out=max(out,max(two.min(axis=0)-one.max(axis=0)),max(one.min(axis=0)-two.max(axis=0)))
    return float(out)
def token_hulls(t):
    x,y,theta,h,u,v=token(t)
    rr=ease(t,38.163,CONFIRM,1.492)
    left=mix(-u,CARET-ZX-2.5*U_A,rr)
    right=mix(u,CARET-ZX+2.5*U_A,rr)
    a=hull((left,rr*(540.-ZY)-v,right-left,2.*v))
    start,end=figures();q=sk.Path()
    assert start.interpolate(end,1.-ease(t,37.128,38.163,1.792),q)
    b=h*hull(boxshape(q))
    k=radians(theta)
    turn=np.array([[cos(k),sin(k)],[-sin(k),cos(k)]])
    return [ring@turn+[x,y] for ring in (a,b)]
def ink_hull(caption,scale=U_A):
    p=shape(caption,'Text',SP_A)[0]
    return hull(boxshape(transform(p,960.+scale*(X_A-MID),540.+.367*EM_A*scale,scale*EM_A/2048.)))
def report():
    best={}
    def add(k,t,d):
        if k not in best or best[k]['distance']>d:best[k]=dict(time=t,distance=d)
    study=shape('Study','Book',-.017)[0]
    for t in np.linspace(36.404,38.4,1997):
        f=hit(t)
        if f>=2304:continue
        one,two=token_hulls(t)
        if t>=37.348:
            caption=BEGIN+text_at(f,KEYS)
            end=ink_hull(caption)
            add('Answer to strip',t,gaps(end,one))
            add('Answer to length',t,gaps(end,two))
            add('Right margin during entry',t,1920.-one[:,0].max())
        else:
            p,q=[hull(boxshape(k)) for k in phrases(t)]
            add('I see to it',t,gaps(p,q))
            add('I see to strip',t,gaps(p,one))
            add('it to strip',t,gaps(q,one))
            if t>=36.671:
                scale=entry(t)
                study_box=hull(boxshape(transform(study,960.+scale*(390.-MID),540.+.367*EM_A*scale,scale*EM_A/2048.)))
                add('Label to reply',t,gaps(study_box,p))
    for t in np.linspace(40.2,42.19,400):
        g=regions(None,t)
        add('Study to mode',t,g['gap_next'])
        add('Book to Study',t,g['gap_first'])
    surface,c=sheet(768)
    openbook.colophon(c,43.)
    best['Title']=optical(cv.resize(pixels(surface),(384,216),interpolation=cv.INTER_AREA))
    print(json.dumps(best,indent=2))
    (S/'labels.json').write_text(json.dumps(best,indent=2))
if __name__=='__main__':report()
