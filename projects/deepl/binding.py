"""Turn a word around the letters it already shares with the next word."""
from crease import *

def panel(c,a,b,q,sign=1,ca=NAVY,cb=BLUE,style=1):
 if q<=0:a.draw(c,ca);return
 if q>=1:b.draw(c,cb);return
 co=cos(pi*q);sn=sin(pi*q)
 cur,col=(a,ca) if co>=0 else (b,cb)
 # Two slightly different side bearings, with the print along the inside edge.
 margin=20
 w=cur.w+margin if style!=2 else max(a.w,b.w)+margin
 flex=sn**5
 if style==4:w=margin+lerp(cur.w,max(a.w,b.w),flex)
 def x_spine(m):return m.x+.5*sign*(w-margin-m.w)
 cx=x_spine(cur)
 x=lerp(x_spine(a),x_spine(b),q)+sign*sn*(14 if style==2 else 25)
 if style==4:
  peak=max(a.w,b.w)
  x=lerp(a.x,b.x,q)+sign*sn*16+sign*flex*(peak-(a.w+b.w)/2.)*.5
 y=lerp(a.y,b.y,q)-sn*18
 h0=max(a.h,b.h)+44
 left=x-w/2*abs(co);right=x+w/2*abs(co)
 tilt=sn*.13*sign*(1 if co>=0 else -1)
 h1=h0*(1+tilt);h2=h0*(1-tilt)
 pts=[(left,y-h1/2),(right,y-h2/2),(right,y+h2/2),(left,y+h1/2)]
 hot=sn*sn
 if style!=3:
  # Narrow rim kept visible while a face is edge-on.
  depth=2.1*sn
  edge=mix(WHITE,0xff6497bb,.85*hot)
  if style==4:edge=mix(WHITE,0xff85b0cc,hot)
  points=[(x0+(depth if i in (1,2) else -depth),y0+depth*.55) for i,(x0,y0) in enumerate(pts)]
  if hot>.02:
   p=path(points)
   draw(c,p,blur(alpha(NAVY,.106*hot),4.8*sn),4.2*hot,7.3*hot)
   draw(c,p,edge)
 if abs(co)<.006:return
 m=poly_to_quad(cx-w/2,cur.y-h0/2,cx+w/2,cur.y+h0/2,pts)
 if m is None:return
 c.save()
 if style!=3:
  where=(left,right) if tilt>0 else (right,left)
  col0=mix(WHITE,DEEP,.25*sn)
  col1=mix(WHITE,SKY,.08*sn)
  pale=mix(WHITE,ICE,.38*sn)
  face=grad((where[0],0),(where[1],0),[col0,col1,pale],[0,.66,1])
  poly(c,pts,face)
 c.concat(m)
 if style==3:
  under=mix(col,NAVY,.75*hot)
  if sn>.18:
   cur.draw(c,blur(alpha(NAVY,.14*hot),7*sn),dy=10*hot)
   for i in [3,2,1]:
    cur.draw(c,alpha(under,.86*hot),dx=(sign*sn*i*.35),dy=i*sn)
  shade=grad((cur.box[0],0),(cur.box[2],0),[mix(col,DEEP,.66*sn),col,mix(col,SKY,.76*sn)])
 else:
  shade=grad((cur.box[0],0),(cur.box[2],0),[col,mix(col,DEEP,.37*sn)] if tilt>0 else [mix(col,DEEP,.37*sn),col])
 cur.draw(c,shade);c.restore()

def trial(c,pose):
 import callback
 old=callback.leaf
 f,k=pose
 if k:callback.leaf=lambda *p:panel(*p,style=k)
 callback.fold(c,f,.39)
 callback.leaf=old
if __name__=='__main__':
 from studies import board
 from layout_checks import window
 window('binding2',[(f,k) for k in (1,4) for f in (2098,2106,2112,2118)],trial,(1008,350,1816,707),4,.473)
 board('the-friend2',[(f,4) for f in (2088,2094,2099,2103,2107,2111,2117,2123,2134)],trial,3,436)

