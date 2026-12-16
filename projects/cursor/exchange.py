"""Carry the four-letter identifier through Inter, IBM Plex Mono and Onest.
Match shoulders, cuts, bowls, dots, terminals and counters explicitly. Split
quadratic Beziers at the intersections of the two arc knot sequences so all
intermediate letters have exact, smooth outlines even under enlargement.
There are no generated fonts or rasterized type effects here.
"""
from ink import *
import numpy as np
MONOTYPE=shape('jump',MONO,400,0,14.)
HEADLINE=shape('jump')
FILE=shape('jump.js',SMALL,472,-.018,14.)
# Endpoint indices in three faces. Every landmark is a real knot in one
# monospaced outline, one display outline and one filename outline. A
# repeated index in a row means a terminal deliberately draws to a point.
REGISTERS=(
# j tongue and dot
(
((0,1,1,2,3,4,5,6,8,9,10),
 (1,2,5,6,6,6,7,8,11,12,13),
 (7,8,10,11,11,11,12,13,16,17,18)),
((0,2,3,5,7,8,10),
 (0,2,2,4,6,6,8),
 (0,2,2,4,6,6,8))),
# u bowl and the short square terminal of the two editor faces
(
((0,1,5,7,8,9,10,12,16,17,18,19,20,21),
 (15,15,16,18,19,20,21,24,27,28,29,30,31,31),
 (16,17,19,22,23,24,25,27,30,31,32,33,34,35)),),
# m twin shoulders and the paired inside arches
(
((0,1,2,3,4,6,8,9,11,13,14,15,16,18,20,21,22,23,25,27,28,29),
 (0,1,2,3,3,6,8,8,11,14,15,16,17,21,25,26,27,28,32,35,36,37),
 (0,1,2,3,4,7,9,10,13,16,17,18,19,21,24,25,26,27,29,32,33,34)),),
# p outer shoulder, descender, counter
(
((0,1,2,3,4,6,8,9,10,11,12,13),
 (1,2,3,3,5,8,11,14,14,15,16,17),
 (1,2,3,4,7,10,13,16,17,18,19,20)),
((0,2,3,5,9,10,14),
 (0,3,3,6,9,9,12),
 (0,3,3,6,9,9,12))),
)
def outlines(shape_obj,i):
    g=shape_obj.glyph[i]
    q=shape_obj.part(0,4)
    loops=[]
    for action,pts in g.path:
        if action==sk.Path.kMove_Verb:
            loops.append([])
            continue
        if action==sk.Path.kClose_Verb:continue
        w=np.array([tuple(p) for p in pts])
        if action==sk.Path.kLine_Verb:w=np.stack([w[0],.5*(w[0]+w[1]),w[1]])
        assert w.shape==(3,2)
        loops[-1].append((w-np.array([q.cx,q.cy]))/q.w)
    return tuple(np.stack(a) for a in loops)
def arc(sequence,a,b):
    if b==a:return np.tile(sequence[a%len(sequence),0],(1,3,1)),np.array([.0,1.])
    item=sequence[np.arange(a,b)%len(sequence)]
    if b==a+1:return item,np.array([.0,1.])
    # Three-point Gauss-Legendre on the speed of a quadratic. The lengths
    # only set correspondence. Splitting below is exact in parameter space.
    ta=(1.+np.array([-.7745966692,.0,.7745966692]))[None,:,None]*.5
    ds=(1.-ta)*(item[:,1]-item[:,0])[:,None]+ta*(item[:,2]-item[:,1])[:,None]
    length=np.linalg.norm(ds,axis=-1)@np.array([5/9,8/9,5/9])
    times=np.cumsum(np.maximum(length,1.e-8))
    return item,np.r_[.0,times/times[-1]]
def split(arc_data,common):
    item,ts=arc_data
    mid=(common[1:]+common[:-1])*.5
    ix=np.clip(np.searchsorted(ts,mid,side='right')-1,0,len(item)-1)
    t0,t1=ts[ix],ts[ix+1]
    ta=((common[:-1]-t0)/(t1-t0))[:,None]
    tb=((common[1:]-t0)/(t1-t0))[:,None]
    start,ctrl,stop=np.swapaxes(item[ix],0,1)
    def mix(a,b):return start*(1.-a)*(1.-b)+ctrl*(a+b-2.*a*b)+stop*a*b
    return np.stack((mix(ta,ta),mix(ta,tb),mix(tb,tb)),axis=1)
@memo(None)
def align(target='headline',round_u=False):
    other=HEADLINE if target=='headline' else FILE
    which=1 if target=='headline' else 2
    pairs=[]
    for i,landmarks in enumerate(REGISTERS):
        l,r=outlines(MONOTYPE,i),outlines(other,i)
        if round_u and i==1:
            # Remove the source's short vertical u terminal early. A late
            # collapse leaves a little spike two pixels wide in the bowl.
            # Keep the same quadratic knots and roll the outside to meet
            # its new tangent. The exposed face never changes its own ink.
            p=l[0]
            scale=MONOTYPE.width
            def pt(x,y):return np.array([x*.001+.6-MONOTYPE.cx,-y*.001-MONOTYPE.cy])/scale
            def setq(i,a,b):p[i]=[p[i-1,2],pt(*a),pt(*b)]
            p[-1,2]=pt(438,40)
            setq(0,(438,40),(438,40))
            setq(1,(420,23),(394,11))
            setq(2,(375,2),(353,-3))
            setq(3,(327,-9),(306,-11))
            setq(4,(292,-12),(271,-12))
            setq(18,(502,347),(502,178))
            setq(19,(502,94),(438,40))
            setq(20,(438,40),(438,40))
        assert len(l)==len(r)==len(landmarks)
        for lines,start,end in zip(landmarks,l,r):
            u,v=lines[0],lines[which]
            assert u[-1]-u[0]==len(start) and v[-1]-v[0]==len(end),(i,u,v)
            cells=[]
            for ia,ib,ic,id0 in zip(u,u[1:],v,v[1:]):
                left,right=arc(start,ia,ib),arc(end,ic,id0)
                all_knots=np.union1d(left[1],right[1])
                cells.append(np.stack((split(left,all_knots),split(right,all_knots))))
            a,b=np.concatenate(cells,axis=1)
            assert max(np.abs(np.roll(loop[:,-1],1,axis=0)-loop[:,0]).max() for loop in [a,b])<1.e-6
            pairs.append((a,b-a))
    return tuple(pairs)
def outline(t,target='headline'):
    path=sk.Path()
    path.setFillType(sk.PathFillType.kEvenOdd)
    # The additional u master uses the source knots. Convert only those
    # right-hand quadratic segments so the rest of the bowl stays aligned.
    for i,(start,delta) in enumerate(align(target)):
        raw=start+t*delta
        if target=='headline' and i==2:
            alt=align(target,True)[i][0]
            assert alt.shape==start.shape
            raw+=(alt-start)*((1.-t)*smooth(t,0.,.61))
        path.moveTo(*raw[0,0])
        for a,b,c,d in raw[:,1:].reshape(-1,4).tolist():path.quadTo(a,b,c,d)
        path.close()
    return path
def word(c,t,x,y,width,col,target='headline'):
    if t<=0. or t>=1.:
        phrase=MONOTYPE if t<=0. else (HEADLINE if target=='headline' else FILE)
        p=phrase.part(0,4)
        scale=width/p.w
        phrase.stamp(c,(x-p.cx*scale,y-p.cy*scale),scale,col,1.,p)
        return
    path=outline(t,target)
    l,u,r,v=tuple(path.computeTightBounds())
    scale=width/(r-l)
    paint(c,path,x-(l+r)*scale*.5,y-(u+v)*scale*.5,col,1.,scale,scale)
def check():
    for name in ['headline','filename']:
        ranges=[tuple(outline(t,name).computeTightBounds()) for t in np.linspace(0,1,41)]
        print(name,np.round(np.ptp(ranges,axis=0),7),ranges[0],ranges[-1],len(align(name)))
if __name__=="__main__":
    check()
    b=Board(1410,1.,bg=INK)
    for row in range(7):
        t=row/6.
        for col,target in enumerate(['headline','filename']):
            word(b.c,t,484.+953.*col,(row+.5)*(1920/7),555.,LITE if col==0 else HIGHLIGHT,target)
    b.save('proofs/registration.jpg')
