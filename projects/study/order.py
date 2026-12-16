"""Let the spoken dimensions establish the frame, one side per seven."""
from conversation import (STAGE_A,STAGE_B,TYPE_SIZE,LEFT,X7,Y7,WIDTH7,Y1,Y2,
                          PREFIX,SUFFIX,GRID,WHY,split,KERN,DELIVERY,grid_bounds)
from ledger import *
import chat
DROP=12.8
ELSEWHERE=12.562
SCALE=548.
RULING=tuple(13.174+.049*j for j in range(7))
UPRIGHT=RULING[0]+.009
SLIT=DROP+.218
GAP_ORDER=((0,2,4,6),(1,3,5,6))
SHARED=.211
GATE=(960.,548.,SCALE)
GATE_X=X7+WIDTH7*.5
def radius(t):
    return hermite(t,[
        (STAGE_A,*grid_bounds()),
        (11.939,1278.,454.,118.54),
        (12.125,1202.,486.,157.),
        (12.352,1028.,543.,391.),
        (12.479,972.,549.,513.),
        (ELSEWHERE,*GATE)])
def dimension(i):
    # Return the exact centre and height of a subpath in the response.
    h=TYPE_SIZE
    ink=in_context(GRID,i)
    x,y,a,b=boxshape(ink)
    off=split(GRID[:i]) if i else 0.
    return ((off-.5*WIDTH7)/h+(x+.5*a)/2048.,.349+(y+.5*b)/2048.,b/2048.)
DIMS=[dimension(i) for i in [0,2,4]]
def seven(c,t,u=118.):
    # The left dimension remains left of the construction. The right
    # dimension follows the rim and settles at the top.
    left=ease(t,DROP-.035,DROP+.79,1.76)
    right=ease(t,DROP-.011,DROP+.548,1.562)
    for i,p in [(0,left),(2,right)]:
        fx,fy,fs=DIMS[i]
        a,b=fx*SCALE,8.+fy*SCALE
        dx,dy=((-4.079*u,0.) if not i else (0.,-4.079*u))
        x=mix(a,dx,p)+(-92. if not i else 73.)*sin(pi*p)
        y=mix(b,dy,p)-(31. if not i else 67.)*sin(pi*p)
        h=mix(fs*SCALE,.704*u,p)
        text(c,'7',x,y,h,BLACK,'Text',KERN,.5,.5)
def armature(c,t):
    fx,fy,fs=DIMS[1]
    a=ease(t,DROP+.081,UPRIGHT,1.529)
    xf(c,fx*SCALE*(1.-a),(8.+fy*SCALE)*(1.-a),1.,45.*(a-1.))
def cross(c,t):
    fs=DIMS[1][2]
    armature(c,t)
    if t<=DROP+.081:
        c.rotate(45.)
        text(c,'×',0.,0.,fs*SCALE,BLACK,'Text',KERN,.5,.5)
    else:
        # The real glyph has two slightly different flat ends. Bring
        # the eight measured vertices onto equal lengths before slicing
        # each stroke. The first ruled frame already has the same outline.
        original=in_context(GRID,2)
        x,y,w,h=boxshape(original)
        factor=SCALE/sqrt(2.)/2048.
        amount=ramp(t,DROP+.081,SLIT)
        def exact(r):
            v=826.5 if abs(r)>200. else 120.5
            return factor*mix(r,v if r>0. else -v,amount)
        corners=[]
        for vertex in original.getPoints():
            u=vertex.x()-x-.5*w
            v=vertex.y()-y-.5*h
            corners.append((exact(u-v),exact(u+v)))
        if len(corners)!=8:raise ValueError('The multiplication outline has changed.')
        for i in [0,4]:c.drawPath(polygon(corners[i:i+4]),paint(BLACK))
    c.restore()
def rules(t,u,side):
    # Inter's turned multiplication stroke spans ±826.5 projected units
    # at a width of 241 units. Slit each of its arms into equal eighths.
    # The seven spaces unzip in pairs from the centre. Both axes receive
    # the outer pair on the seventh tick of the sound cue.
    factor=SCALE/sqrt(2.)/2048.
    half=826.5*factor
    strip=241.*factor/8.
    travel=ease(t,SLIT+.042*side,13.553+.022*side,1.654)
    gaps=[]
    openings=[]
    for i in range(-3,4):
        clock=RULING[GAP_ORDER[side][abs(i)]]
        half_beat=min(.145,clock-SLIT)
        p=ease(t,clock-half_beat,clock+half_beat,1.619)
        p=mix(p,travel,SHARED)
        gaps.append(mix(strip,u,p))
        openings.append(p)
    x=-.5*sum(gaps)
    for j in range(8):
        edge=j in (0,7)
        l=max(0,j-1);r=min(6,j)
        p=.5*(openings[l]+openings[r])
        extent=mix(half,3.5*u,mix(p,travel,.858))
        # A passing weight follows the new line. Adjacent strips always
        # remain distinct.
        limit=min(gaps[l],gaps[r])
        weight=mix(strip,(.026 if edge else .016)*u,p)
        weight+=(9.5 if edge else 4.)*sin(pi*p)
        weight=min(weight,limit)
        yield x,extent,weight,(0. if edge else ramp(p,.42,.992))
        if j<7:x+=gaps[j]
def ruler(c,t,u=118.,grid=1.):
    if t<SLIT:
        cross(c,t)
        return
    armature(c,t)
    for side in range(2):
        xf(c,0.,0.,1.,90.*side)
        together=sk.Path()
        for x,h,weight,phase in rules(t,u,side):
            if phase<=.00001:
                # Rasterise touching strips as one surface until they part.
                together.addRect(rect(x-.5*weight,-h,weight,2.*h))
            else:
                line0(c,(x,-h),(x,h),weight,BLACK,mix(1.,.45*grid,phase))
        c.drawPath(together,paint(BLACK))
        c.restore()
    c.restore()
def floorplan(c,t):
    c.clear(color(PAPER))
    xf(c,960.,540.)
    seven(c,t)
    ruler(c,t)
    c.restore()
def departure(c,t):
    paper=tint(chat.WEB,PAPER,ramp(t,11.878,12.554))
    c.clear(color(paper))
    x,y,em=radius(t)
    z=em/TYPE_SIZE
    leave=ease(t,11.967,12.538,1.747)
    lower=ease(t,11.842,12.455,1.766)
    frame(c,x,y,z,(GATE_X,Y1))
    if leave<1.:
        chat.symbol(c,171.-208.*leave,Y1,207.)
        txt(c,PREFIX,LEFT-208.*leave,Y1,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
        txt(c,SUFFIX,X7+split(GRID)+208.*leave,Y1,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
    if lower<1.:
        txt(c,WHY,LEFT,Y2+188.*lower,TYPE_SIZE,chat.TYPE,'Text',KERN,0.)
    txt(c,GRID,X7,Y1,TYPE_SIZE,tint(chat.TYPE,BLACK,leave),'Text',KERN,0.)
    c.restore()
