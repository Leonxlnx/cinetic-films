"""Stationary light sources in surface coordinates. The picture, texture and camera transform at 60 Hz."""
from ink import *

ACTIVE=True
# The full projected field was bounded numerically in cachetest. Keep generous room on either side.
TURN=(-1424.,-1192.,4736.,3504.)
HINGE=(-128.,-24.,2176.,1128.)
FASCIA=(292.,377.,1336.,326.)
TABLE=(0.,0.,1920.,1080.)
SPOT=(0.,0.,1364.,1364.)

@memo(20)
def prepare(fn,bounds,scale,params,bg):
 l,t,w,h=bounds
 layer=Desk(round(w*scale),round(h*scale),bg=bg,scale=scale)
 with layer.pose(-l,-t):fn(layer,*params)
 return layer.image()

def surface(d,fn,bounds=TABLE,params=(),alpha=1.,scale=1.,bg=TRANSPARENT):
 if alpha<.002:return
 if not ACTIVE:
  if alpha>.998:fn(d,*params)
  else:
   with d.layer(alpha):fn(d,*params)
  return
 d.bitmap(prepare(fn,bounds,scale,params,bg),*bounds,alpha)

@memo(32)
def lineimage(colors,n):
 p=Desk(n,2,bg=TRANSPARENT,scale=1.)
 p.box(0.,0.,n,2.,grad((0.,0.),(n,0.),*colors))
 return p.image()
def strip(d,x,y,w,h,colors,a):
 if a<.002:return
 if not ACTIVE:
  d.box(x,y,w,h,grad((x,0.),(x+w,0.),*colors),a=a)
 else:
  pic=lineimage(colors,max(32,round(w) if w>=100. else 72))
  d.bitmap(pic,x,y,w,h,a)

@memo(4)
def lampmap(shade):
 plate=Desk(1364,1364,bg=TRANSPARENT,scale=1.)
 plate.field(radial(682.,682.,677.,(0.,shade),(1.,alpha(0xFF0C1124,0.))))
 return plate.image()
def lamp(d,x,y,shade,a):
 if a<.002:return
 if ACTIVE:d.bitmap(lampmap(shade),x-682.,y-682.,1364.,1364.,a)
 else:d.field(radial(x,y,677.,(0.,shade),(1.,alpha(0xFF0C1124,0.))),a)

