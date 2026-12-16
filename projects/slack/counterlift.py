"""Lift the upper bowl of the two speaking letters during their release.
The stem and foot stay on the original baseline. The static path is the
actual outline supplied by the house font.
"""
from studio import *

def stroke(glyph,origin,dt,weight):
    def rise(a,b):
        return sin(pi*ease(dt,a,b)) if a<dt<b else 0.
    gain=rise(0.,6.05)-.186*rise(4.63,7.23)
    if abs(gain)<.00015:return glyph
    def move(pt):
        x=pt.x();y=pt.y()
        dx=x-origin
        # Translate the complete upper arc, keeping the inside and outside
        # curvature together. The terminal slides on the straight stem.
        if y<=-110. or dx>=31.:return x,y
        bend=gain*weight*ease(y,-8.,-63.)
        return x-2.8*bend*ease(dx,22.,-18.),y-21.1*bend
    wrapped=sk.Path()
    for verb,p in glyph:
        if verb==sk.Path.kMove_Verb:wrapped.moveTo(*move(p[-1]))
        elif verb==sk.Path.kLine_Verb:wrapped.lineTo(*move(p[-1]))
        elif verb==sk.Path.kQuad_Verb:wrapped.quadTo(*move(p[-2]),*move(p[-1]))
        elif verb==sk.Path.kCubic_Verb:wrapped.cubicTo(*move(p[-3]),*move(p[-2]),*move(p[-1]))
        elif verb==sk.Path.kClose_Verb:wrapped.close()
        else:raise ValueError(verb)
    return wrapped

def lift(c,t,line,pockets,x,y,ink,gain=1.):
    # Reuse the exact shaped positions including the sidebearings either
    # side of the two ds. Only the two contours in each d can move.
    dd=line.text.index('dd')
    end=line.span(line.text.index('huddle'))
    with save(c,x,y):
        for gr in end.marks:
            j=gr.start-dd
            if j in (0,1):
                origin=pockets[j][0]-CX+line.cx
                mark(c,stroke(gr.path,origin,t-199.-4.*j,gain),ink)
            else:
                mark(c,gr.path,ink)
