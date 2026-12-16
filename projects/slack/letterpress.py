"""The o in notes opens into the next e.

For these two Plus Jakarta Sans outlines the o has two loops. The e is
one loop with a cross stroke. Cut the o through at three o'clock and walk
the inner contour backwards around the counter, then follow the outer lip
to the foot. This closed path still has the original outline and winding.
Exact quadratic subdivisions give each corresponding arc the same number
of controls. Only then can we separate the ends and unroll the cross stroke.
"""
from studio import *

def half(a,b,c):
    p=.5*(a+b)
    q=.5*(b+c)
    return [p,.5*(p+q),q,c]

def geometry(g):
    v=np.asarray([tuple(q) for q in g.path.getPoints(g.path.countPoints())],dtype=float)
    return (v-[g.cx,0.])/g.size

@lru_cache(maxsize=3)
def correspondence(circle,mouth):
    a=geometry(circle)
    b=geometry(mouth)
    if a.shape!=(50,2) or b.shape!=(58,2):
        raise ValueError('Re-register the chosen round letter before changing its typeface')
    src=[*a[:13]]
    for i in [12,14,16]:
        src.extend(half(*a[i:i+3]))
    src.extend([a[31],a[31],a[31],a[31]])
    src.extend(a[32:50])
    src.extend(a[26:32])
    src.extend(a[18:25])
    dst=[*b[:49],*half(*b[48:51]),*b[51:]]
    return np.asarray(src),np.asarray(dst),a[43]

def stretch(circle,mouth,v,style=1):
    a,b,left=correspondence(circle,mouth)
    out=a+(b-a)*v
    if style==1:
        # Draw the cross-stroke after the first opening of the mouth.
        out[25:27,0]=mix(a[25,0],b[25,0],ease(v,.13,.79))
    if style==2:
        out[25:27]=left+(b[25:27]-left)*v
    if style==3:
        # Extend the bridge as the lower lip breaks free.
        out[25:27,0]=mix(a[25,0],b[25,0],ease(v,.0,.62))
        out[25:27,1]=a[25:27,1]+(b[25:27,1]-a[25:27,1])*ease(v,.0,.8)
    return out

def glyphpath(circle,mouth,v,style=1,scale=1.):
    pts=stretch(circle,mouth,v,style)*scale
    p=sk.Path()
    p.moveTo(*pts[0])
    for i in range(1,25,2):p.quadTo(*pts[i],*pts[i+1])
    for i in range(25,29):p.lineTo(*pts[i])
    for i in range(29,53,2):p.quadTo(*pts[i],*pts[i+1])
    p.lineTo(*pts[53])
    for i in range(54,60,2):p.quadTo(*pts[i],*pts[i+1])
    p.close()
    return p

def print_e(c,a,b,x,baseline,size,amount,ink,style=1):
    with save(c,x,baseline):
        mark(c,glyphpath(a,b,amount,style,size),ink)
