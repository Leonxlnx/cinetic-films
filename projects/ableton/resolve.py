"""Apply one registered gate to the particles, physical drum and printed mark."""
from finale import *
from carrier import camera as grain_camera
from identity import *

TRANSFER=91.74
FINISH_THREE=93.21
CENTER=Placement(960.,540.,DEST_WIDTH)

def image_gate(b):
    q=smooth(b,TRANSFER,93.46,1.81)
    # Geometric scaling avoids a late acceleration in perceived camera speed.
    return Placement(mix(CENTER.x,LOCKUP.x,q),mix(CENTER.y,LOCKUP.y,q),
                     CENTER.w*(LOCKUP.w/CENTER.w)**q)

def camera_gate(loc):
    scale=45.*.0295/loc.w
    aim=((960.-loc.x)*scale,(loc.y-540.)*scale,.0)
    distance=960.*scale/tan(radians(DEST_FOV*.5))
    return orbit(aim,distance,0.,89.999,0.,DEST_FOV,0.)

def result(b):
    if b<89.:return symphony(b)
    _,ex,s,items=symphony(b)
    if b<TRANSFER:return grain_camera(b),ex,s,items
    loc=image_gate(b)
    s.dust*=min(2.6,(CENTER.w/loc.w)**.84)
    if b>91.86:s.hit=.0;s.power=.0
    if b>=92.:items=[o for o in items if o.name!='dust']
    return camera_gate(loc),ex,s,items

def closing(c,b):
    loc=image_gate(b)
    matte=soft(b,92.26,FINISH_THREE)
    rr(c,0.,0.,1920.,1080.,0,BG,matte)
    drift=1.+.017*soft(b,94.1,100.)
    xf(c,960.,540.,drift)
    c.translate(-960.,-540.)
    mark(c,loc.x,loc.y,loc.w,YELLOW)
    reveal(c,b,93.17)
    c.restore()

