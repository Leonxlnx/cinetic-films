"""An ordinary editorial title in the house face. No logo or lockup.

The camera carries the printed lowercase h to the h in huddles. An exposure
change reveals the complete sentence at the same view. There is one finish,
followed by a stationary plate and the score's natural release.
"""
from studio import *
from voice import HOME
from duet import FELT,edition,CW,CH,NAVY
from pressroom import job,SHOWN
from opening import PULP,VIOLET
from registration_type import Transfer
import recall

MAST=title('hum',200,536,'hankengrotesk',-.059)
# Let the k and h open into a readable word space in the smallest crop.
MARK=shape('Slack huddles',204.,533,HOME,-.033,36,.090)
PARTS=MARK.parts('Slack','h','uddles')
LETTER=MAST.pick('h')
A=(33.-MAST.l+LETTER.cx,33.-MAST.t+LETTER.cy)
FIRST=(CX+SHOWN*(A[0]-CW*.5),CY+SHOWN*(A[1]-CH*.5))
LAST=(CX+PARTS[1].cx-MARK.cx,CY+PARTS[1].cy-MARK.cy)
GO=2548.
STRIKE=2567.
STOP=2583.
FIELD=FELT

@lru_cache(maxsize=1)
def match():
    return Transfer(MAST,MARK,'h')

def location(t):
    q=swing(t,GO,STOP,.402,2.138,2.89)
    x,y=vblend(FIRST,LAST,q)
    z=mix(SHOWN,PARTS[1].h/LETTER.h,q)
    return x,y,z

def offset(c,t,variant=0):
    x,y,z=location(t)
    h=PARTS[1]
    dark=variant!=1
    field=FIELD if dark else PULP
    ink=PULP if dark else VIOLET
    box(c,0.,0.,W,H,field)
    if t>=STOP-.001:
        MARK.draw(c,CX,CY,ink)
        return
    p=out(t,STRIKE,STOP,2.43)
    wi=mix(LETTER.w*z,h.w,p)
    ratio=mix(z/(h.h/LETTER.h),1.,p)
    for j in (0,2):
        g=PARTS[j]
        dx=(g.cx-h.cx)*ratio
        dy=(g.cy-h.cy)*ratio
        if variant==2:
            reach=out(t,STRIKE-.85,STOP,3.3)
            with save(c):
                left=x+dx-ratio*g.w*.5-2.
                top=y+dy-ratio*g.h*.5-2.
                crop(c,left,top,g.w*ratio+4.,g.h*ratio+4.,0,False)
                printline(c,g,x+dx,y+dy+(1.-reach)*(g.h+15.),ink,z=ratio)
        else:
            printline(c,g,x+dx,y+dy,ink,z=ratio)
    match().draw(c,x,y,wi,ink,p)

def plate(c,t,variant=0):
    x,y,z=location(t)
    box(c,0.,0.,W,H,PULP)
    with save(c,x,y,z,origin=A):
        edition(c,1)

def finish(c,t,variant=0):
    if recall.FIRST<=t<recall.LAST:return recall.draw(c,t)
    if t<GO:return job(c,t)
    if t<STRIKE:return plate(c,t,variant)
    offset(c,t,variant)

def test():
    moments=(2543.,2557.,2564.,2566.,2567.,2570.,2577.,2583.,2650.)
    s,c=page(W*3,3*H,.245,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            finish(c,t)
    export(s,D/'cache'/'end-A.png')
    s,c=page(W*2,3*H,.247,PULP)
    for j in range(3):
        for i,t in enumerate((2568.,2585.)):
            with save(c,W*i,H*j):
                crop(c,0,0,W,H,0,False)
                finish(c,t,j)
    export(s,D/'cache'/'end-choices.png')
    print('registration',FIRST,location(STRIKE),LAST)
if __name__=='__main__':test()
