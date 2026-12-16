"""The earned nine-second film. Register cuts through measured points on real envelopes."""
from edit import *
import optics,dawn
from math import hypot
from dataclasses import dataclass

# All coordinates are in the same 330-unit source reference plane used on set.
# (center x, center y, field width). No frame alters any supplied image.
@dataclass(frozen=True)
class Framing:
    x:float
    y:float
    width:float
    @property
    def height(self):return self.width*9/16
    @property
    def left(self):return self.x-self.width*.5
    @property
    def top(self):return self.y-self.height*.5
    def point(self,u,v):
        return (u-self.left)*1920/self.width,(v-self.top)*1920/self.width

def anchor(uv,xy,width):
    """Match one stitch, mouth or crown to a particular spot in the film gate."""
    return Framing(uv[0]+width*(.5-xy[0]/1920),uv[1]+width*(540-xy[1])/1920,width)
def slide(a,b,p,arc=0):
    return Framing(lerp(a.x,b.x,p),lerp(a.y,b.y,p)+arc*sin(pi*p),lerp(a.width,b.width,p))

# Measured features, fractions of source width. Several shots end well before the basket.
EYE107=(196.,200.)
EYE108=(160.,168.)
# Center of the wicker base under the lit yellow envelope.
YELLOW109=(166.25,208.8)
YELLOW112=(268.6,125.1)
STRIPE112=(231.5,110.)
STRIPE115=(71.5,96.0)
STRIPE117=(99.8,334.)
LOW124=(88.5,149.5)
LOW125=(106.5,51.25)
HIGH125=(244.5,34.5)
HIGH130=(294.5,107.)
FRAMES={
 107:(Framing(165.,304.,330.),Framing(196.,200.,211.)),
 108:(Framing(160.,168.,314.),Framing(165.,173.,259.)),
 109:(Framing(164.,165.,174.),Framing(130.,166.,180.)),
 112:(Framing(207.4,68.9625,245.2),Framing(251.,111.,157.8)),
 115:(Framing(95.,97.2,190.),Framing(165.,114.8,330.)),
 117:(Framing(159.7,346.,211.),Framing(165.,286.,328.8)),
 124:(Framing(145.5,103.7,290.),Framing(163.,106.7,322.)),
 # Stay in the same reconstruction band as the 10,959 px panorama opens.
 # Anchor the final crown without crossing a mip level on the last beat.
 125:(Framing(127.9,43.2,92.4),anchor(HIGH125,(1714.615384615385,396.461538461538),162.)),
 130:(Framing(165.,130.7,329.),Framing(162.,119.8,319.)),
}
# Sub-pixel registration of the paired instants, before motion blur.
for key,end,pointa,next_key,begin,pointb in [
    (107,1,EYE107,108,0,EYE108),
    (109,1,YELLOW109,112,0,YELLOW112),
    (112,1,STRIPE112,115,0,STRIPE115),
    (115,1,STRIPE115,117,0,STRIPE117),
    (117,1,STRIPE117,124,0,LOW124),
    (124,1,LOW124,125,0,LOW125),
    (125,1,HIGH125,130,0,HIGH130)]:
    A,B=FRAMES[key][end],FRAMES[next_key][begin]
    if next_key in (112,115,124):
        FRAMES[key]=(FRAMES[key][0],anchor(pointa,B.point(*pointb),A.width))
    else:
        FRAMES[next_key]=(anchor(pointb,A.point(*pointa),B.width),FRAMES[next_key][1])
def frame_for(k,u):
    a,b=FRAMES[k]
    if k==107:
        # Tilt out of the hanging wicker to meet the flash of the burner.
        t=.19*u+.81*u**1.53
        return Framing(lerp(a.x,b.x,t),lerp(a.y,b.y,t)-9*sin(pi*u),lerp(a.width,b.width,t))
    if k==108:return slide(a,b,1-(1-u)**1.56)
    if k==109:return slide(a,b,.41*u+.59*smooth(u),-3.1)
    if k==112:
        # Slip along the same yellow check, then follow the striped flight.
        t=.37*u+.63*smooth(u)
        return Framing(lerp(a.x,b.x,t)-6.6*sin(pi*u),lerp(a.y,b.y,t)+8.7*sin(pi*u),lerp(a.width,b.width,t))
    if k==115:return slide(a,b,1-(1-u)**1.81)
    if k==117:return slide(a,b,.16*u+.84*smooth(u),-8.5)
    if k==124:return slide(a,b,.5*u+.5*smooth(u),-2.6)
    if k==125:
        t=.29*u+.71*smooth(u)
        return Framing(lerp(a.x,b.x,t)+3.6*sin(pi*u),lerp(a.y,b.y,t)-1.9*sin(pi*u),lerp(a.width,b.width,t))
    return slide(a,b,.49*u+.51*smooth(u),.5)
def uv_for(f):
    i=clip_at(f)
    u=linear(f,FENCES[i],FENCES[i+1]-1)
    k=ORDER[i]
    if k==105:return k,None
    return k,frame_for(k,u)
def print_matches():
    for k,(a,b) in FRAMES.items():
        print(k,'start',a,'end',b)
    for k,a,n,b in [(107,EYE107,108,EYE108),(109,YELLOW109,112,YELLOW112),(112,STRIPE112,115,STRIPE115),
                  (115,STRIPE115,117,STRIPE117),(117,STRIPE117,124,LOW124),
                  (124,LOW124,125,LOW125),(125,HIGH125,130,HIGH130)]:
        print(k,n,np.round(FRAMES[k][1].point(*a),2),np.round(FRAMES[n][0].point(*b),2))
def image(p,k,v,x=0,y=0,w=1920,h=1080):
    im=thumb(k) if optics.PRELIGHT else original(k)
    factor=im.width()/330
    left=clamp(v.left*factor,0,im.width()-v.width*factor)
    top=clamp(v.top*factor,0,im.height()-v.height*factor)
    area=R(left,top,v.width*factor,v.height*factor)
    sample=MIP if not optics.PRELIGHT and (k in (124,125,130) or p.w<1500) else LINEAR
    p.c.drawImageRect(im,area,R(x,y,w,h),sample,None,FAST)
def scene(p,f):
    p.clear()
    k,v=uv_for(f)
    if k==105:
        im=thumb(105) if optics.PRELIGHT else original(105)
        dawn.depth(p,.43+.53*linear(f,1693,1747),im)
    else:image(p,k,v)
if __name__=='__main__':print_matches()

