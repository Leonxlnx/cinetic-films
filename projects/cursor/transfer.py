"""Typesetting a sentence continuously into its text field.

The editorial line and UI line are different font shapes. Keep every knot,
including the true corners, as the glyph advances and outlines change. Work
in the letter's own coordinate system, then reset at the reference baseline.
"""
from ink import *
import numpy as np
from dataclasses import dataclass

def triangles(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-7)
def outline(g,n=156):
    # The e and k use different overlap conventions in these two faces.
    # Boolean normalization exposes the true outer loop and counter.
    q=sk.Simplify(g.path)
    loops=[]
    for op,pts in q:
        if op==sk.Path.kMove_Verb:
            loops.append([])
            continue
        if op==sk.Path.kClose_Verb:continue
        p=np.asarray([tuple(v) for v in pts])
        if op==sk.Path.kLine_Verb:p=np.stack((p[0],p.mean(axis=0),p[1]))
        assert p.shape==(3,2),op
        if np.max(np.ptp(p,axis=0))>1.e-7:loops[-1].append(p)
    pairs=[]
    for loop in loops:
        p=np.stack(loop)
        length=np.linalg.norm(np.diff(p,axis=1),axis=2).sum(axis=1)
        counts=np.maximum(1,np.rint(length*n/length.sum()).astype(int))
        pieces=[]
        for (start,control,end),m in zip(p,counts):
            u=np.arange(m)[:,None]/m
            pieces.append(start*(1.-u)**2+control*2.*u*(1.-u)+end*u*u)
        xy=np.concatenate(pieces,axis=0)
        step=np.linalg.norm(xy-np.roll(xy,1,axis=0),axis=1)
        xy=xy[step>1.e-7]
        signed=.5*triangles(xy,np.roll(xy,-1,axis=0)).sum()
        if abs(signed)>1.e-6:pairs.append((abs(signed),xy if signed>=0. else xy[::-1]))
    return tuple(q for _,q in sorted(pairs,key=lambda a:-a[0]))

def descriptors(loop):
    extent=np.maximum(np.ptp(loop,axis=0),.04)
    xy=(loop-loop.min(axis=0))/extent
    behind=unit(xy-np.roll(xy,1,axis=0))
    ahead=unit(np.roll(xy,-1,axis=0)-xy)
    bend=np.linalg.norm(ahead-behind,axis=1)
    return xy,behind,ahead,bend
def correspondence(a,b):
    # Align a pair of distinctive bends. For smooth loops, choose their
    # uppermost point. The diagonal alignment then minimizes corner, tangent
    # and coordinate displacement, with a small cost for straying off tempo.
    x,in_a,out_a,bend_a=descriptors(a)
    y,in_b,out_b,bend_b=descriptors(b)
    def norm(m,n):
        return np.maximum(0.,np.sum(m*m,axis=1)[:,None]+np.sum(n*n,axis=1)[None,:]-2.*m@n.T)
    cost=norm(x,y)+.016*(norm(in_a,in_b)+norm(out_a,out_b))
    if min(bend_a.max(),bend_b.max())>.65:
        aim=cost-.018*np.minimum(bend_a[:,None],bend_b[None,:])
        i,j=np.unravel_index(aim.argmin(),aim.shape)
    else:
        i=np.argmin(x[:,1]+.00001*x[:,0])
        j=np.argmin(cost[i])
    n,m=cost.shape
    xi=(np.arange(n+1)+i)%n
    yi=(np.arange(m+1)+j)%m
    cost=cost[np.ix_(xi,yi)]
    offset=np.abs(np.arange(n+1)[:,None]/n-np.arange(m+1)[None,:]/m)
    cost+=.011*offset
    dist=np.full((n+2,m+2),1.e8)
    dist[0,0]=.0
    father=np.zeros_like(cost,dtype=np.int8)
    penalty=.00082
    # An antidiagonal is independent, which keeps this small on one CPU.
    for s in range(n+m+1):
        p=np.arange(max(0,s-m),min(n,s)+1)
        q=s-p
        candidates=np.vstack((dist[p,q],dist[p+1,q]+penalty,dist[p,q+1]+penalty))
        father[p,q]=np.argmin(candidates,axis=0)
        dist[p+1,q+1]=cost[p,q]+np.min(candidates,axis=0)
    p,q=n,m
    tab=[]
    while p or q:
        direction=father[p,q]
        if direction!=1:p-=1
        if direction!=2:q-=1
        assert p>=0 and q>=0
        tab.append((xi[p],yi[q]))
    ia,ib=np.asarray(tab[::-1]).T
    return a[ia],b[ib]
@memo(None)
def match(letter,weight):
    one=shape(letter).glyph[0]
    two=shape(letter,SMALL,weight,-.018,14.).glyph[0]
    a,b=outline(one),outline(two)
    assert len(a)==len(b),(letter,len(a),len(b))
    return tuple(correspondence(x,y) for x,y in zip(a,b))

@dataclass(frozen=True)
class Group:
    char:str
    a:np.ndarray
    delta:np.ndarray
    position:float

@memo(8)
def typeset(editorial,field,weight):
    assert editorial.text==field.text and len(editorial.glyph)==len(field.glyph)
    result=[]
    for p,q in zip(editorial.glyph,field.glyph):
        letter=editorial.text[p.start:p.end]
        if letter.isspace():continue
        assert len(letter)==1 and letter==field.text[q.start:q.end]
        for x,y in match(letter,weight):
            a=(x+np.array((p.x-editorial.ink[0],-editorial.cy)))/editorial.width
            b=(y+np.array((q.x-field.ink[0],-field.cy)))/field.width
            center=(p.cx-editorial.ink[0])/editorial.width
            result.append(Group(letter,a,b-a,center))
    return tuple(result)
def tune(t,position):
    # The intervening positions change a little sooner at the leading end.
    q=sat((t-.155*position)/.845)
    return q*q*(3.-2.*q)
def transfer(c,editorial,field,t,x,y,width,col,opacity=1.,weight=440):
    if opacity<.002:return
    if t<=0. or t>=1.:
        v=editorial if t<=0. else field
        size=width/v.width
        v.stamp(c,v.locate(size,x,y,'l'),size,col,opacity)
        return
    path=sk.Path()
    path.setFillType(sk.PathFillType.kEvenOdd)
    for loop in typeset(editorial,field,weight):
        s=tune(t,loop.position)
        raw=loop.a+loop.delta*s
        path.addPoly(list(map(tuple,raw.tolist())),True)
    paint(c,path,x,y,col,opacity,width,width)
def test():
    # One still. Oversize to reveal corners, constrictions and dark spots.
    b=Board(1410,1.05,bg=PAPER)
    groups=('Make the words jump','over the cursor.','Add a splash of paint','when it lands. Agent')
    for n,line in enumerate(groups):
        top=37.+n*492.
        for r,t in enumerate([0.,.5,1.]):
            a=shape(line)
            d=shape(line,SMALL,440,-.018,14.)
            w=min(1662.,a.width*131.)
            transfer(b.c,a,d,t,X-w*.5,top+63.+r*143.,w,[DARK,BLUE,INK][r])
    b.save('proofs/forms.jpg')
if __name__=='__main__':test()
