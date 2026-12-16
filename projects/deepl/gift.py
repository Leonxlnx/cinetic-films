"""The borrowed n. Study the noun and its new article as a single piece of type."""
from crease import *
import smallprint,fount

SIZE=218
START=1744
LAND=1788
TURN=5.75
def close_a():
 return T('eine Minute',SIZE)
def close_b():
 return T('einen Moment',SIZE)
def question():
 return T('Hast du eine Minute?',142)
def answer():
 return T('Hast du einen Moment?',142)
def exact_n(x):
 # "Minute" has an n and the new article needs one. Same glyph, same size.
 return x.part(7 if x.txt=='eine Minute' else 4)
def route(t,a=None,b=None,arc=198,weight=1):
 a=a or exact_n(close_a());b=b or exact_n(close_b())
 r=u(t,START,LAND)
 return (lerp(a.x,b.x,e(t,START+TURN,LAND)),lerp(a.y,b.y,r)-arc*4*r*(1-r)*e(t,START,START+7))
def flying_n(c,t,a=None,b=None,arc=198,face=BLUE,curl=1):
 a=a or exact_n(close_a());b=b or exact_n(close_b())
 r=u(t,START,LAND)
 lift=bell(r);s=sin(pi*r)
 xx,yy=route(t,a,b,arc)
 toe=bump(t,START-15,START-3,START+6)
 crush=bump(t,LAND-.5,LAND+3,LAND+8)
 echo=bump(t,LAND+3,LAND+8,LAND+15)
 crown=bump(t,LAND+7,LAND+12,LAND+20)
 p=1-.079*toe-.106*crush+.029*echo-.008*crown
 if t<START-17:
  a.draw(c,face);return
 if t>LAND+20:
  b.draw(c,face);return
 # General shape is always the original HarfBuzz n, with an elastic shoulder
 # and a trailing right foot. Rotation never changes the reading direction.
 def deform(x,y):
  local=(x-a.x)/a.w
  up=(a.box[3]-y)/a.h
  delay=(.7*local+.21*up)*curl
  ry=np.clip((t-START-delay)/(LAND-START),0,1)
  # Launch straight between i and u. Only bank left once the i dot clears.
  rx=np.clip((t-START-delay-TURN)/(LAND-START-TURN),0.,1.)
  travel=rx*rx*(3-2*rx)
  cy=a.y+(b.y-a.y)*ry-arc*4*ry*(1-ry)*e(t,START,START+7)
  cx=a.x+(b.x-a.x)*travel
  fall=np.sin(pi*ry)
  scale=1+.205*fall
  # The left stroke presses first. Local energy travels over the shoulder.
  shift=curl*2*(local+.47)
  sl=np.clip((t-LAND-shift)/3,0,1)
  back=np.clip((t-LAND-3-shift)/6,0,1)
  pl=p-.045*np.sin(np.pi*sl)*up+.022*np.sin(np.pi*back)*up
  dx=(x-a.x)*(1+(1-pl)*.36)*scale
  dy=((y-a.y)*pl+(1-pl)*a.h/2)*scale
  bend=(.16*np.cos(pi*ry)-.035)*fall*curl
  # A local bend is confined to the shoulder. Both edges lose it at rest.
  dy+=8*curl*fall*up*(.25-local*local)
  shake=np.sin(np.clip((t-START)/11,0,1)*pi)*up*local*3.2*curl
  return cx+dx*np.cos(bend)-dy*np.sin(bend)+shake,cy+dy*np.cos(bend)+dx*np.sin(bend)
 shape=mapto(a,deform,step=2.15)
 if lift>.002:
  # Edge and penumbra both come from the flying face.
  depth=4.4*lift
  shadow=blur(alpha(NAVY,.106*lift),.8+9*lift)
  draw(c,shape,shadow,depth*1.6,depth*2.7)
  side=mix(face,DEEP,.8*lift)
  for i in [3,2,1]:
   draw(c,shape,side,.37*depth*i/3,depth*i/3)
  hitx=xx+a.w*(r*2.4-1.25)
  sh=rake(hitx,yy,58,face,mix(face,DEEP,.075*lift),mix(face,SKY,.86*lift),.42)
  draw(c,shape,sh)
 else:draw(c,shape,face)

def collapse(c,a,t,q0,q1,incoming=False,slope=.16,light=BLUE):
 """Printed face bends toward its baseline and reopens into a different word."""
 if incoming:
  if t<=q0:return
  if t>=q1:a.draw(c,NAVY);return
 else:
  if t<=q0:a.draw(c,NAVY);return
  if t>=q1:return
 q=u(t,q0,q1)
 def plane(x,y):
  xx=(x-a.box[0])/a.w
  phase=np.clip((q-slope*(xx if incoming else abs(xx-.25)))/(1-abs(slope)),0,1)
  if incoming:phase=1-phase
  phase=phase*phase*(3-2*phase)
  sn=np.sin(phase*pi/2);co=np.cos(phase*pi/2)
  dy=a.box[3]-y
  z=dy*sn
  # Mild physical perspective of the far edge. The baseline stays put.
  X_=(x-a.x)*(1+(1 if incoming else -1)*z/1970)
  return a.x+X_+z*(.135 if incoming else -.138),a.box[3]-dy*co
 p=mapto(a,plane,step=3.)
 q_=1-q if incoming else q
 flare=sin(pi*q_)
 if flare>.001:
  draw(c,p,alpha(DEEP,.58*flare),0,2.4*flare)
 col=grad((0,a.box[1]),(0,a.box[3]),[
  mix(NAVY,SKY,flare*.6),mix(NAVY,light,flare),mix(NAVY,DEEP,.42*flare)],(0,.61,1))
 draw(c,p,col)

def twist(c,A,B,t,mode=3):
 # One leaf flexes along its length. Both prints occupy the same surface.
 # At the first exposure of the new noun the leading n is already airborne.
 fromleft = mode==3
 old=join((A.part('M'),A.part(6),A.range(8)))
 new=B.part('Moment')
 n=exact_n(A)
 l0,t0,r0,b0=old.box;l1,t1,r1,b1=new.box
 w0=r0-l0;w1=r1-l1
 top=min(t0,t1);base=max(b0,b1)
 cy=(top+base)/2
 hei=(base-top)/2+26
 q=e(t,START+1,LAND)
 w=lerp(w0,w1,q)
 origin=lerp(l0,l1,q)
 cn=(n.x-l0)/w0
 def turn(xx):
  if fromleft:
   dist=xx
   amount=(t-START-2-24*dist)/18
  else:
   dist=np.abs(xx-cn)/max(cn,1-cn)
   amount=(t-START+4-27*dist)/22
  z=np.clip(amount,0,1)
  a=np.pi*z*z*(3-2*z)
  return np.cos(a),np.sin(a)
 def coords(u,v,orig,wsrc,front):
  k=(u-orig)/wsrc
  tilt,edge=turn(k)
  z=(v-cy)*edge*(1 if front else -1)
  off=1+z*.0005
  scale=np.clip(tilt if front else -tilt,0,1)
  xy=origin+k*w
  return xy+.09*z*scale,cy+(v-cy)*scale*off+13*edge
 def corners(k):
  X_=origin+w*k
  cs,sn=turn(k)
  y=cy+13*sn
  return X_,y-hei*abs(cs),y+hei*abs(cs),cs,sn
 I=55
 xy=[corners(k) for k in np.linspace(0,1,I+1)]
 for (l,tl,bl,cl,sl),(r,tr,br,cr,sr) in zip(xy,xy[1:]):
  zen=(sl+sr)/2
  if zen<.001:continue
  # Tangent-lit underside of the actual twisting leaf.
  top=mix(WHITE,ICE,zen)
  bottom=mix(WHITE,DEEP,.255*zen)
  depth=4*zen
  poly(c,[(l,bl),(r,br),(r,br+depth),(l,bl+depth)],alpha(DEEP,.5*zen))
  poly(c,[(l-.32,tl),(r+.32,tr),(r+.32,br),(l-.32,bl)],
       grad((l,min(tl,tr)),(l,max(bl,br)+.1),[top,WHITE,bottom],[0,.63,1]))
 for ch,orig,wsrc,front in [(old,l0,w0,True),(new,l1,w1,False)]:
  line=mapto(ch,lambda x,y:coords(x,y,orig,wsrc,front),2.6)
  colors=[]
  for x0,y0,y1,cs,sn in xy:
   col=mix(NAVY,BLUE,float(sn))
   colors.append(col)
  draw(c,line,grad((origin,0),(origin+w,0),colors))
HORIZON=11.5
def turning_ink(y,R,bright,edge):
 # Near the tangents the last visible slivers of a letter are almost
 # parallel to the view. Lose density just at that edge, while keeping
 # the same shade away from the two tangents. This avoids a dotted
 # stripe under the airborne n.
 rim=mix(NAVY,SKY,bright)
 blue=mix(NAVY,BLUE,bright)
 if edge<=0:
  return grad((0,y-R),(0,y+R),[rim,blue,NAVY,NAVY,blue,rim],
      [0,.105,.27,.73,.895,1])
 # R is .609 of the deepest word. At rest the nearest ink is 8.95%
 # of a diameter from this edge, safely beyond the whole ramp.
 low=min(.016,2.9/(2*R))
 high=min(.083,(edge+2.9)/(2*R))
 x=[lerp(low,high,v) for v in (0.,.26,.74,1.)]
 levels=[alpha(mix(rim,blue,q/.105),h((q-low)/(high-low))) for q in x]
 return grad((0,y-R),(0,y+R),levels+[blue,NAVY,NAVY,blue]+levels[::-1],
      x+[.105,.27,.73,.895]+[1.-q for q in x[::-1]])
def roller(c,A,B,t,mode=5):
 a=join((A.part('M'),A.part(6),A.range(8)))
 b=B.part('Moment')
 lo=START-3;hi=LAND+2
 if t<=lo:a.draw(c,NAVY);return
 if t>=hi:b.draw(c,NAVY);return
 q=e(t,lo,hi);n=exact_n(A)
 l=lerp(a.box[0],b.box[0],q);r=lerp(a.box[2],b.box[2],q)
 center=(l+r)/2;y=lerp(a.y,b.y,q);width=r-l
 dmax=max(a.h,b.h)
 key=2.59
 R=dmax*.609
 def calc(a,isold,x,y0):
  xp=(x-a.x)/a.w
  yp=(y0-a.y)/R
  # The angular offset reaches a click at the trailing edge.
  k=abs(x-(a.box[0]+a.w*(n.x-A.part('Minute').box[0])/A.part('Minute').w))/a.w
  dt=.39*k if mode!=6 else .22*xp+.11
  # The receiving noun reaches the roller's horizon only after the
  # departing n clears it. Preserve exposure of both end faces.
  extra=0.
  if not isold:
   if mode==7:extra=.152
   if mode==8:extra=.16*np.exp(-np.power(k/.23,4))
   if mode==9:extra=.141*np.maximum(0.,1.-k/.57)
  z=np.clip((u(t,lo,hi)-dt-extra)/(1-.31-extra),0,1)
  z=z*z*(3-2*z)
  oldphase=z if isold else z-1
  angle=np.arcsin(yp)+key*oldphase
  v=np.sin(np.clip(angle,-pi/2,pi/2))*R
  p=np.cos(np.clip(angle,-pi/2,pi/2))
  delta=p*(1-p)*.08*np.abs(np.sin(pi*z))
  return center+xp*width*(1+delta),y+v
 for m,old in [(a,True),(b,False)]:
  c.save()
  if mode>=7:clip(c,l-80,y-R+1.5,r+80,y+R-1.5,True)
  p=mapto(m,lambda x,y0:calc(m,old,x,y0),2.6)
  if q>.995 or q<.005:draw(c,p,NAVY)
  else:draw(c,p,turning_ink(y,R,bell(q)**.54,HORIZON))
  c.restore()
def borrowing(c,t,arc=198,style=0):
 A=close_a();B=close_b()
 L=A.part('eine');R=B.part('eine')
 m=A.part('M');m2=B.part('M')
 n=exact_n(A);n2=exact_n(B)
 new=B.after('M')
 old=join((A.part(6),A.range(8)))
 spread=e(t,START-14,START+39)
 glint=lerp(n.x-440,n.x+220,e(t,START-30,START-4))
 # The Alternatives selection has just contracted to this letter.
 ncolor=BLUE
 # Leave the M on the sheet as a stable hinge. Left word makes space for n.
 bridge(c,L,R,spread,mix(NAVY,BLUE,.14*pulse(t,LAND,LAND+25)))
 if style<3:bridge(c,m,m2,e(t,START+3,LAND-2),NAVY)
 if style==0:
  collapse(c,old,t,START-2,START+24,False,.3)
  collapse(c,new,t,START+23,LAND+4,True,.18)
 elif style==1:
  # A second trial uses a narrow vertical turn, chiefly to compare legibility.
  turn_ink(c,old,new,e(t,START-1,LAND+5),radius=127,skew=.28,height=-9)
 elif style==2:
  hinge(c,old,new,e(t,START+1,LAND+4),NAVY,NAVY,pivot='bottom')
 elif 3<=style<=4:twist(c,A,B,t,style)
 else:roller(c,A,B,t,style)
 if START-14<=t<START-6:
  glint=lerp(n.x-237,n.x+237,e(t,START-14,START-6))
  flying_n(c,t,n,n2,arc,rake(glint,n.y,125,ncolor,ncolor,0xff289bf1,.36))
 else:flying_n(c,t,n,n2,arc,ncolor)
def approach(c,t):
 # A phrase is taken from the translation. Everything inside retains its spacing.
 A=question();B=close_a();focus=A.part('eine Minute')
 q=roll(t,1701,1730)
 retain=1-gentle(t,1702,1719)
 if retain>0:
  # Leave a consistent breathing space on both sides while the live
  # article grows. The receding prefix never runs off the frame.
  l,top,r,b=tween(focus.box,B.box,q)
  pre=A.before('eine Minute');tail=A.part('?')
  k0=1-.48*(1-retain)
  gap=focus.box[0]-pre.box[2]
  right=l-gap
  size=min(k0,(right-89)/pre.w)
  pre.draw(c,NAVY,dx=right-pre.box[2],sx=size,opacity=retain,anchor=(pre.box[2],pre.y))
  tail.draw(c,NAVY,dx=r-focus.box[2],sx=k0,opacity=retain,anchor=(tail.box[0],tail.y))
 fount.phrase(c,t,4,A,B,q)
def settle(c,t,showline=True,mode=6):
 c.save()
 c.translate(smallprint.registration(t,mode),0)
 A=close_b();B=answer()
 pre=B.before('einen Moment')
 txt='einen Moment'
 q=gentle(t,1814,1857)
 r=e(t,1844,1883)
 # Match the shot into editorial type with no camera onto a UI.
 dy=112*r
 tint=e(t,1888,1915)
 for old,new,k in [(A.part('eine'),B.part('eine'),mix(NAVY,BLUE,tint)),
                   (A.part(4),B.part(B.txt.index('einen')+4),BLUE),
                   (A.part('Moment'),B.part('Moment'),NAVY)]:
  bridge(c,old,new,q,k,dy=dy)
 if t>1819:
  line=B.part(txt);k=roll(t,1829,1858)
  c.save();c.translate(0,dy)
  if k>0:
   tracking=lerp(A.box[0],line.box[0],q)-line.box[0]
   trackingR=lerp(A.box[2],line.box[2],q)-line.box[2]
   pre.draw(c,NAVY,dx=tracking-16*(1-k),opacity=e(t,1837,1852))
   B.part('?').draw(c,NAVY,dx=trackingR,opacity=e(t,1837,1852))
  c.restore()
 if showline and t>=1846:
  smallprint.forms(c,t,mode)
 c.restore()
def frame(c,t,style=8,arc=269):
 if t<1730:approach(c,t)
 elif t<1814:borrowing(c,t,arc,style)
 else:settle(c,t)
if __name__=='__main__':
 for a in (close_a(),close_b(),question(),answer()):
  print(a.txt,a.box,[(p.x,p.w) for p in a.words])
 print('change',exact_n(close_a()).box,exact_n(close_b()).box)
 s,c=canvas(1280);frame(c,1765)
 save(s,'review/arc.png')

