"""A change in focus made directly in the outlines of the two lines.

The paper rotates across one common cylinder. A traveling, localized change
in optical scale then passes through its exact letterforms and reaches 'eye'.
Only type receives the mapping. The camera, paper and pointer stay flat.
"""
from ink import *
import numpy as np
from itertools import chain
K=sk.Path
def around(path,standoff):
    """Split at exact Bézier boundaries before a smooth nonlinear map.
    Arc-length polygonalization alone can round the corners of a tiny i.
    """
    loops=[]
    pts=None
    for cmd,values in path:
        raw=[tuple(x) for x in values]
        if cmd==K.kMove_Verb:
            if pts:loops.append(pts)
            pts=raw
            continue
        if cmd==K.kClose_Verb:
            if pts:loops.append(pts)
            pts=None
            continue
        typ={K.kLine_Verb:1,K.kQuad_Verb:2,K.kCubic_Verb:3}.get(cmd)
        if typ is None:raise ValueError((cmd,values))
        distance=sum(hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(raw,raw[1:]))
        m=max(1,int(ceil(distance*standoff/(5.2 if typ==1 else 2.95))))
        for j in range(1,m+1):
            t=j/m
            run=raw
            while len(run)>1:
                run=[(lerp(a[0],b[0],t),lerp(a[1],b[1],t)) for a,b in zip(run,run[1:])]
            pts.append(run[0])
    if pts:loops.append(pts)
    return loops
@memo(None)
def outline(sh,scale):
    o=sh.locate(scale)
    contours=[]
    letters=[]
    coordinates=[]
    for g in sh.glyph:
        if g.w<=0 or g.h<=0:continue
        indices=[]
        for loop in around(g.path,scale):
            i=len(coordinates)
            coordinates.extend(loop)
            j=len(coordinates)
            indices.append((i,j))
            contours.append((i,j))
        letters.append((o[0]+g.cx*scale,indices))
    v=np.asarray(coordinates,dtype=np.float64)*scale+np.asarray(o)
    return v[:,0].copy(),v[:,1].copy(),contours,letters
def build(x,y,contours):
    p=sk.Path()
    p.setFillType(sk.PathFillType.kEvenOdd)
    # Duplicate last point is harmless. Preserve separate contours.
    for i,j in contours:p.addPoly(list(zip(x[i:j],y[i:j])),True)
    return p
def pulse_time(x):
    return 1308.7+9.4*np.abs((x-X-27.)/825.)**.96
def cylinder(c,f,sentences,old=DARK,new=DARK,r=121.,step=1.255):
    for side,(shape,size) in enumerate(sentences):
        xs,ys,contours,letters=outline(shape,size)
        q=np.clip((f-pulse_time(xs))/15.85,0.,1.)
        k=q*q*q*(10.+q*(-15.+6.*q))
        theta=(side-k)*step
        alpha=np.arcsin((ys-Y)/r)
        yy=Y+r*np.sin(alpha+theta)
        # A slight movement toward the point of contact. The two sides
        # of the paper share this displacement exactly.
        xx=X+(xs-X)*(1.-.025*np.sin(k*pi)**2)
        for cx,ranges in letters:
            turn=quint(f,pulse_time(cx),pulse_time(cx)+15.85)
            t=(1.-turn if side else turn)
            if t>.998:continue
            local=1.-smooth(t,.39,.994)
            pigment=combine(new if side else old,0x2A4B7D,sin(t*pi)**1.56)
            p=build(xx,yy,ranges)
            c.drawPath(p,pig(pigment,local))
def bow(x,y,probe,amount,spread=185.,maximum=.656):
    u=x-probe
    v=y-(Y+4.)
    a=np.exp(-.5*((u/spread)**2+(v/145.)**2))*amount
    xx=x+.89*maximum*a*u
    yy=y+maximum*a*v-23.*a
    recenter=X-.5*(xx.min()+xx.max())
    return xx+recenter,yy,recenter
def lens(c,shape,size,probe,amount,y,spread=185.,strength=.656):
    if amount<.0005:
        shape.stamp(c,shape.locate(size,X,y),size,DARK)
        return
    xs,ys,contours,letters=outline(shape,size)
    xx,yy,move=bow(xs,ys,probe,amount,spread,strength)
    p=build(xx,yy+y-Y,contours)
    # One low-saturation local shift within the glyphs. No colored
    # afterimage. The shadow remains on the pointer alone.
    ramp=[.0,.07,.30,.67,.91,1.,.91,.67,.30,.07,.0]
    colors=[color(combine(DARK,0x2E5793,amount*k)) for k in ramp]
    w=spread*2.39
    x=probe+move
    shader=sk.GradientShader.MakeLinear([(x-w,y),(x+w,y)],colors)
    c.drawPath(p,sk.Paint(Shader=shader,AntiAlias=True))

if __name__=="__main__":
    from design import EYE,EYE_SIZE,D,SIZE
    for sh,sz in ((D,SIZE),(EYE,EYE_SIZE)):
        xs,ys,loops,letters=outline(sh,sz)
        print(sh.text,round(sz,3),len(xs),len(loops),len(letters),
             (xs.min(),ys.min(),xs.max(),ys.max()))
    b=Board(1080)
    lens(b.c,EYE,EYE_SIZE,1049.,1.,Y)
    b.save('proofs/focus.jpg')
