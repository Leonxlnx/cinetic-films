"""The return of the choice, kept apart from the approved drawings.

From 2133 to 2314 only the action line and the freehand mark change.
At the moment of contact the blue travels through the actual letterforms.
The shape, motion and order of all of the original words remain intact.
"""
from inscribe import *
from inscribe import edit as plain_mark
from contact import split
from whatprint import roll_away
from handoff import caption
from duet import FELT
from shutter import exposure as base_exposure

FIRST = 2133
LAST = 2314

def exposure(f):
    # The upper scene is in its hold through these two brief intervals.
    # Integrate the tip's motion with the same short shutter as the wave.
    if 2178<=f<=2183 or 2255<=f<=2263:
        return ((f-56./1080.,1),(float(f),2),(f+56./1080.,1))
    return base_exposure(f)

def mark_tip(c,t):
    ink=pressure(t)
    if ink is not None:
        split(c,ink,swing(t,2270.,2292.6,.41,1.73,1.92),INK,TONE)
    if 2293.3<t<2295.:
        disc(c,*DOT,5.17,TONE,ease(t,2293.3,2294.3))
    if 2294.1<t<2303.:
        dx,dy=DOT
        hit=swing(t,2294.1,2296.9,.51,1.52,1.81)*ease(t,2303.,2296.9)
        rise=max(0.,hit*10.54-1.6)
        disc(c,dx,dy-rise,4.76+10.54*hit,TONE,ease(t,2294.1,2295.)*ease(t,2303.,2302.))

def receive(c,t):
    # Retain the original closing movement. Only the ink inside print
    # follows the new point of contact through its first few frames.
    if t<2305.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            caption(c,t)
    else:
        box(c,0.,0.,W,H,WHITE)
        if roll(t)>0.:box(c,0.,0.,W,roll(t),FELT)
    px,py,wi=keyword(t)
    x,y,z=written_pose(t)
    roll_away(c,t,x,y,z)
    if t<2305.:
        # Keep the original text at full contrast while the dye moves out
        # of its metered point. At this scale print is still the exact Lato.
        cx=x+(DOT[0]-X0)*z/Z0
        cy=y+(DOT[1]-Y0)*z/Z0
        r=mix(4.9,147.,swing(t,2294.6,2305.,.53,1.42,1.44))
        base=blend(UI,TONE,ease(t,2295.,2314.))
        ramp=grad_rad(cx,cy,r,[TONE,TONE,base],[0.,.78,1.])
        # Counterspace draws the unaltered Lato while the width begins
        # changing. The pressure field is circular in camera coordinates.
        with save(c):
            q=sk.Path()
            q.addPath(ACTION_PRINT.path)
            mat=sk.Matrix.Scale(wi/ACTION_PRINT.w,wi/ACTION_PRINT.w)
            mat.postTranslate(px-ACTION_PRINT.cx*wi/ACTION_PRINT.w,
                              py-ACTION_PRINT.cy*wi/ACTION_PRINT.w)
            q.transform(mat)
            mark(c,q,ramp)
    else:
        casting().draw(c,px,py,wi,TONE,ease(t,2305.,2330.))

def draw(c,t):
    if t<=2268.:return plain_mark(c,t)
    if t>=LAST:return approved(c,t)
    if t<2292.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
        sentence(c,t)
    elif t<2294.6:
        approved(c,t)
    else:
        receive(c,t)
    with paper(c,t):
        change_ink(c,t)
        mark_tip(c,t)
