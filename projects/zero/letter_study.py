"""Punctuation study in real Geist outlines. Each row is a type specimen."""
from pathlib import Path
import math,sys,functools
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from vector import *

SIZE=72.
WEIGHT=450
TRACK=-.035
INK=0x141414
def trace(ch,n=144):
    shape,_,em=shaping(ch,WEIGHT,TRACK,False)
    points=[]
    for _,q in shape:
        if len(q)==1 and points:break
        v=np.asarray([(pt.x(),pt.y()) for pt in q],np.float64)/em*SIZE
        v[:,1]+=SIZE*.346
        if len(v)==1:points.extend(v)
        elif len(v)==2:points.append(v[1])
        elif len(v)==3:
            u=np.arange(1,17,dtype=np.float64)[:,None]/16.
            points.extend((1.-u)**2*v[0]+2.*(1.-u)*u*v[1]+u*u*v[2])
        else:raise ValueError((ch,q))
    raw=np.vstack((points,points[0]))
    length=np.linalg.norm(np.diff(raw,axis=0),axis=-1).cumsum()
    step=np.arange(n)*length[-1]/n
    run=np.r_[0.,length]
    return np.column_stack([np.interp(step,run,x) for x in raw.T])

def area(p):
    x,y=np.moveaxis(p,-1,0)
    return .5*(x*np.roll(y,-1,-1)-y*np.roll(x,-1,-1)).sum(axis=-1)

def crossing(p):
    # Number of links whose strict interior intersects another link.
    d=np.roll(p,-1,axis=0)-p
    def orientation(p):
        return d[:,0,None]*(p[None,:,1]-p[:,None,1])-d[:,1,None]*(p[None,:,0]-p[:,None,0])
    q=orientation(p)
    span=(q*np.roll(q,-1,axis=1))< -1.e-7
    return np.count_nonzero(span&span.T)//2

@cache(1)
def proposals():
    q=trace('?');s=trace('s')
    if area(q)*area(s)<0:s=s[::-1]
    matches=[]
    for offset in range(0,len(q),2):
        candidate=np.roll(s,offset,axis=0)
        cost=float(np.mean(np.sum((q-candidate)**2,axis=1)))
        center=.5*(q+candidate)
        matches.append((cost,offset,float(area(center)),candidate))
    samples=[]
    for cost,k,a,target in sorted(matches,key=lambda k:k[0])[:16]:
        overlaps=[crossing((1.-t)*q+t*target) for t in [.18,.36,.5,.64,.82]]
        samples.append((cost+sum(overlaps)*55.,k,a,overlaps,target))
    for loss,k,a,overlaps,_ in sorted(samples)[:5]:
        print('shift',k,'cost',round(loss),'area',round(a),'crossings',overlaps,flush=True)
    best=min(samples,key=lambda item:item[0])
    return q,best[-1]

def blend_mark(c,x,y,u,style=0):
    """x and y are the optical origin of the final lower-case s."""
    tx=interp(x-.576,x,u)
    if style==0:
        q,s=proposals()
        p=q+(s-q)*u
        shape=sk.Path().moveTo(float(p[0,0]),float(p[0,1]))
        for point in p[1:]:shape.lineTo(float(point[0]),float(point[1]))
        with move(c,tx,y):c.drawPath(shape.close(),pen(INK))
    elif style==1:
        # Keep the older body until the new bowl meets it.
        mark=interp(12.,-29.,u)
        with move(c):
            cut(c,tx-1.,y-36.,44.,mark+36.)
            label(c,'?',tx,y,SIZE,INK,WEIGHT,TRACK,0)
        with move(c):
            cut(c,tx-1.,y+mark,44.,31.-mark)
            label(c,'s',tx,y,SIZE,INK,WEIGHT,TRACK,0)
    else:
        if u<.43:
            with move(c):
                cut(c,tx-1.,y-35.,44.,48.)
                label(c,'?',tx,y,SIZE,INK,WEIGHT,TRACK,0)
        else:label(c,'s',tx,y,SIZE,INK,WEIGHT,TRACK,0)
    # The original square interpolates to the measured period.
    xdot=interp(x-.576+15.552,x+35.496+3.096,smooth(.0,.733,u))
    ydot=y+16.272-5.3*math.sin(math.pi*u)**2
    panel(c,xdot,ydot,interp(8.784,8.712,u),8.64,INK)
    
def study():
    q,s=proposals()
    print('area endpoints',area(q),area(s),flush=True)
    w=1512;h=747
    board=sk.Surface(w,h)
    c=board.getCanvas();c.clear(color(WHITE))
    for row in range(3):
        y=131.+row*240.
        for j,t in enumerate([0.,.20,.36,.5,.64,.81,1.]):
            with move(c,36.+j*211.,y,3.1):blend_mark(c,0.,0.,t,row)
        if row<2:segment(c,36.,y+117.,1476.,y+117.,EDGE,1.)
    pix=board.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)
    cv.imwrite(str(Z/'review'/'letter-study.png'),pix)
if __name__=='__main__':study()
