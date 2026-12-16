"""Follow the motion inside one shutter sample during the fastest UI pushes.

The opening and closing transforms are evaluated from the same camera as the
retained vector drawing. The four edges of the sent prompt also move relative
to the camera. Include the difference in the two control anchors as they meet.
"""
from instrument import *
from timing import PRESS

def project(s,t,jitter,draw,travel):
    # The larger drawing surface captures the next few pixels outside the
    # image, including the entrance of the first word on a fast return.
    if 'bleed' not in s.bank:
        p,c=sheet(2280.,1320.,s.w/1920.)
        image=s.texture(pixels(p),mip=False)
        s.bank['bleed']=p,c,image
    page,c,tex=s.bank['bleed']
    s.start(t,jitter);s.grain=.0
    c.save();c.translate(1140.+1920.*s.jitter[0],660.+1080.*s.jitter[1]);draw(c,t);c.restore()
    tex.write(pixels(page).tobytes())
    dt=.5*s.temporal
    s.screen(s.color,'gate.glsl',dict(canvas=tex),centerTime=travel(t),early=travel(t-dt),late=travel(t+dt))

def sent(t):
    return ee(PRESS+.062,PRESS+.294,t)

def question(camera,t):
    return (*camera(t).tolist(),sent(t))

def table(camera,t):
    return (*camera(t).tolist(),.0)
