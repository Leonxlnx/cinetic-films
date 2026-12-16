"""Two addresses in one sentence.

At the first change of register, press the ink of new client down to the
actual separator beneath the formality control. Keep the two small words
to a long enough to reveal the o and a already in formal.
"""
from registers import *
import front

def request():
 return T('Try formal.',143,488,508)

def rule_pos(t):
 # Matched to the live first_control and form_menu transforms. The flat
 # edge occupies the closing 1.9 source pixels of a paper rule.
 arrive=press(t,634,659)
 z=1.96
 cx=1709.-195*z
 y=284+151*(1-arrive)+53*z
 w=(205+34)*z
 return cx-w,y,cx+w,1.9*z,arrive

def rule_down(c,m,t,style=1,lock=False):
 if t<=620:m.draw(c,BLUE);return
 if t>=659:return
 l,y,r,thick,ready=rule_pos(t)
 if lock:l+=opening_rule_trim(t)
 end=633 if lock else 636
 opens=e(t,end-4.5,end)
 c0=mix(BLUE,BORDER,e(t,631,644))
 if opens>0:
  x0=lerp(m.box[0],l,opens);x1=lerp(m.box[2],r,opens)
  # Crossfade on the exact position of the receiving rule.
  opacity=opens**1.5*(1-e(t,645,659))
  rule(c,(x0,y),(x1,y),thick,alpha(c0,opacity),False)
 if t>=end:return
 travel=gentle(t,621,end)
 l0,t0,r0,b0=m.box
 l1=lerp(l0,l,travel**3);r1=lerp(r0,r,travel)
 cy=lerp(m.y,y,travel)
 def compress(x,y0):
  a=(x-l0)/m.w
  phase=1.9*(1-a) if style==1 else 2.7*a
  q=np.clip((t-620-phase)/(end-620-phase),0.,1.)
  turn=q*q*(3.-2*q)
  co=np.cos(.5*pi*turn)
  # Make the thin printed face take the height of the actual rule.
  co=np.maximum(thick/m.h,co)
  depth=(y0-m.y)*np.sin(.5*pi*turn)
  v=depth/1550.
  x1=l1+a*(r1-l1)
  pressure=19*np.sin(q*pi)**2
  py=cy+co*(y0-m.y)*(1+v)
  return x1+depth*.10*co,py+pressure
 k=bell(travel)
 pen=grad((0,cy-m.h*.5),(0,cy+m.h*.5),
          [mix(c0,SKY,.77*k),c0,mix(c0,DEEP,k)])
 draw(c,mapto(m,compress,step=2.6),ink(pen,1-e(t,end-4,end)))

def figures(c,a,b,p,base,face,tint=1,dir=1.):
 # Turn a printed face over a horizontal shaft. The toe of t is on
 # the same side as the hook of f, and turns into it at the horizon.
 l,t,r,d=tween(a.box,b.box,base)
 cx=(l+r)*.5;cy=(t+d)*.5
 co=cos(p*pi);sn=sin(p*pi)
 w=r-l;h0=d-t
 color=mix(NAVY,face,tint*e(p,.31,.89))
 if p<=0:a.fit(c,(l,t,r,d),color);return
 if p>=1:b.fit(c,(l,t,r,d),color);return
 m=a if p<.5 else b
 if abs(co)<.0008:return
 def face_pos(x,y):
  local=(y-m.y)*(h0/m.h)
  z=dir*(1 if p<.5 else -1)*local*sn
  k=1/(1+z/1410.)
  return cx+(x-m.x)*(w/m.w)*k,cy+local*abs(co)*k
 points=[face_pos(x,y) for x,y in [(m.box[0],m.box[1]),(m.box[2],m.box[1]),
     (m.box[2],m.box[3]),(m.box[0],m.box[3])]]
 mat=front.poly_to_quad(*m.box,points)
 if mat is None:return
 c.save();c.concat(mat)
 top=mix(color,SKY,.76*sn**4);toe=mix(color,BLUE,.76*sn**3)
 fill=grad((0,m.box[1]),(0,m.box[3]),[top,color,toe] if p<.5 else [toe,color,top])
 m.draw(c,fill);c.restore()

def root(c,t,A,B,p):
 # Fold the W down on the left of the quiet r. The word loses its
 # other five characters in one turn, bringing up a single y.
 a=A.part(1);b=B.part(1)
 for m,n,side,start in [(A.part(0),B.part(0),-1,619),(A.range(2,7),B.part(2),1,621)]:
  turn=e(t,start,start+23)
  l,y,r,d=tween(m.box,n.box,p)
  k=cos(turn*pi)
  if abs(k)<.0001:continue
  roll=sin(pi*turn)
  m0=m if k>0 else n
  x=r if side<0 else l
  w=(r-l)*abs(k)
  ext=(x-w,x) if side<0 else (x,x+w)
  dy=side*roll*17
  tint=mix(NAVY,BLUE,.76*roll)
  m0.fit(c,(ext[0],y+dy,ext[1],d+dy),tint)
 bridge(c,a,b,p,NAVY)

def nearby(c,t,A,B,p):
 # to a -> fo    a. The gap between o and a grows from 40 px to 178 px.
 # Set rm between those two live bearings as soon as the room is available.
 col=mix(NAVY,BLUE,e(t,622,642))
 o=A.part(9);u=B.part(5)
 a=A.part(11);v=B.part(8)
 figures(c,A.part(8),B.part(4),e(t,621,643),p,BLUE)
 bridge(c,o,u,p,col)
 bridge(c,a,v,p,col)
 left=lerp(o.box[2],u.box[2],p);right=lerp(a.box[0],v.box[0],p)
 m=B.part('rm')
 edge=m.box[0]-u.box[2]
 gap=v.box[0]-m.box[2]
 k=min(roll(t,628,643),max(0.,(right-left-edge-gap)/m.w))
 if k>0:
  x=.5*(left+edge+right-gap)
  mid=lerp(o.y,u.y,p)
  y=mid-(u.y-m.y)-4*bell(k)
  m.draw(c,mix(SKY,BLUE,k),dx=x-m.x,dy=y-m.y,sx=k,sy=.84+.16*k)
 tail=B.part('l.')
 z=roll(t,631,648)
 if z>0:
  shift=lerp(a.box[2],v.box[2],p)-v.box[2]
  c.save();c.translate(shift,0)
  front.page(c,tail,z,tail.box[0],1,BLUE,SKY,lift=18,slant=.04,depth=.6)
  c.restore()

def lateral(c,t,A,B,p):
 bridge(c,A.part(1),B.part(1),p,NAVY)
 k=e(t,620,642)
 for a,b in [(A.part(0),B.part(0)),(A.range(2,7),B.part(2))]:
  figures(c,a,b,k,p,NAVY,dir=-1)

def version(c,t,mode=3):
 from preferences import hand,slide_roll
 A=client();B=request()
 if mode==0 or t<616 or t>=659:
  hand(c,t)
  return
 p=gentle(t,618,646)
 rule_down(c,A.part('new client?'),t,lock=mode==6)
 if mode in (1,6):
  for i,(a,b,into) in enumerate([(A.part('Writing'),B.part('Try'),NAVY),
                                 (A.part('to a'),B.part('formal.'),BLUE)]):
   # Both readings cross the tangent on the same half frame. The
   # slower approach of the small words lets the rest of the line
   # land first without ever spelling “Try to a new client”.
   q=e(t,621-i*3,642+i*3) if mode==6 else e(t,619+i*1.6,644+i*1.6)
   c.save()
   if mode==6 and i==0:c.translate(-11*bump(t,620,627,631.5),0)
   hinge(c,a,b,q,NAVY,into,'mid',SKY)
   c.restore()
 elif mode==2:
  z=u(t,617,646)
  for a,b,k in [(A.part('Writing'),B.part('Try'),NAVY),(A.part('to a'),B.part('formal.'),BLUE)]:
   slide_roll(c,a,b,z,NAVY,k,.23)
 else:
  if mode==3:root(c,t,A,B,p)
  elif mode==4:figures(c,A.part('Writing'),B.part('Try'),e(t,620,642),p,NAVY,dir=-1)
  elif mode==5:lateral(c,t,A,B,p)
  else:raise ValueError(mode)
  nearby(c,t,A,B,p)
def trial(c,pose):
 f,k=pose
 version(c,f,k)
 if f>=633:first_control(c,f)
if __name__=='__main__':
 from studies import board
 from layout_checks import window
 starts=[623,629,635,641]
 for i,modes in enumerate([[0,1,2],[3,4,5]]):
  board('argument'+str(i),[(f,k) for k in modes for f in starts],trial,4,389)
 window('reader-rule',[(f,3) for f in [626,630,634,638,642,646]],trial,(802,281,1844,615),2,.714)
 window('left-verb',[(f,k) for k in [3,4,5] for f in [626,630,633,637,642]],
        trial,(125,372,955,619),3,.58)

