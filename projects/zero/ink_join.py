"""Carry the real question mark's square and the stroke above it into 's.'."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from vector import *

SIZE=72.
WEIGHT=450
TRACK=-.035
INK=0x141414
# Measured on the same extracted Geist master as the rest of the line.
QUESTION=(
    (6.74,-10.9),
    (7.5,-19.8,13.,-24.3,21.,-24.1),
    (29.4,-24.,34.,-19.7,34.,-12.7),
    (34.,-7.3,30.9,-4.2,25.7,-1.47),
    (20.5,1.8,20.13,5.5,20.13,10.15))
S_L=(
    (19.42,6.21),
    (27.5,7.41,31.29,9.3,31.29,14.4),
    (31.29,19.6,26.8,22.64,19.9,22.64),
    (12.,22.64,6.9,19.1,6.62,12.67))
S_U=(
    (19.42,6.21),
    (11.68,4.7,8.2,2.1,8.2,-2.62),
    (8.2,-7.45,12.47,-11.2,19.34,-11.16),
    (25.67,-11.13,30.6,-7.8,31.39,-1.58))
def axis(points):
    q=sk.Path().moveTo(*points[0])
    for p in points[1:]:q.cubicTo(*p)
    return sk.PathMeasure(q,False)

@cache(1)
def guides():
    return axis(QUESTION),axis(S_L),axis(S_U)

def partial(c,shape,curves,x,y,keep_head,amount,width=10.4):
    if amount<.0005:return
    if amount>=.9999:
        label(c,shape,x,y,SIZE,INK,WEIGHT,TRACK,0)
        return
    tube=sk.Path()
    for path in curves:
        length=path.getLength()
        i=0. if keep_head else length*(1.-amount)
        j=length*amount if keep_head else length
        piece=sk.Path()
        path.getSegment(i,j,piece,True)
        tube.addPath(piece)
    scope=sk.Path()
    pen(INK,1.,width).getFillPath(tube,scope)
    with move(c,x,y):
        c.clipPath(scope,sk.ClipOp.kIntersect,True)
        label(c,shape,0.,0.,SIZE,INK,WEIGHT,TRACK,0)

def change(c,x,y,u,style=0):
    """x is the left origin of 's'. Both curves meet at about (20, 6)."""
    original,low,top=guides()
    a,b,d,e=((.035,.667,.278,.944),(.053,.619,.361,.962),(.16,.71,.253,.878))[style]
    upper=1.-smooth(a,b,u)
    lower=smooth(d,e,u)
    tx=interp(x-.576,x,u)
    with move(c):
        cut(c,tx-1.,y-36.,43.,48.)
        partial(c,'?',(original,),tx,y,False,upper)
    partial(c,'s',(low,top),tx,y,True,lower)
    # The dot has the same height and baseline on both glyphs. It moves
    # a fraction ahead of the lettering, leaving room for the lower bowl.
    attend=smooth(.0,.56,u)
    xdot=interp(x-.576+15.552,x+35.496+3.096,attend)
    ydot=y+16.272+2.55*math.sin(math.pi*attend)**2
    panel(c,xdot,ydot,interp(8.784,8.712,u),8.64,INK)
    
def study():
    import cv2 as cv
    cv.setNumThreads(1)
    w=1592;h=645
    board=sk.Surface(w,h)
    c=board.getCanvas();c.clear(color(WHITE))
    for row in range(3):
        y=114.+row*211.
        for j,t in enumerate([0.,.23,.33,.41,.5,.56,.63,.74,.84,1.]):
            with move(c,14.+j*159.,y,2.66):change(c,0.,0.,t,row)
        if row<2:segment(c,14.,y+105.,1578.,y+105.,EDGE,1.)
    pix=board.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)
    cv.imwrite(str(D/'review'/'ink-study.png'),pix)
if __name__=='__main__':study()
