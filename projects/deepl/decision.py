"""Facing pages. Fold the two readings into the same English word."""
from callback import polite,familiar,answer,seam
from crease import *
from overture import capital
import glaze

def common():return T('You',258)
TILT=.20
LAND=2589
WIDTH=459
def chosen_words():
 # Give the opening quotation mark and the descending arm of y a little
 # more optical room under foreshortening. Preserve the word and seam axes.
 s=Type('You decide   which “you”.',144)
 k=s.txt.index('“')
 adjust=-3.75
 s.chars=[(i,mark(moved(m.path,adjust,0)),x+adjust) if i==k else (i,m,x)
          for i,m,x in s.chars]
 s.stops[k]+=adjust
 s.all=join(m for _,m,_ in s.chars)
 s.path=s.all.path
 return s
TITLE=chosen_words()
BEGIN=TITLE.txt.index('you')
LEFT=TITLE.before('   ')
RIGHT=TITLE.after('   ')
AXIS=(LEFT.box[2]+RIGHT.box[0])*.5
def projected(c,x,side,q,bend=.20,depth=1,span=912,shift=0):
 # The hinge runs along x + bend * (y - Y) = x0. Project single printed plane.
 # q = cos of the rotation. The axis has zero disparity for both eyes.
 if q<=.00008:return False
 d=depth*sqrt(max(0.,1-q*q))/1738.
 def p(a,b):
  v=b-Y
  u=side*(a+bend*v-x)
  z=1./(1.+d*u)
  return x+z*(side*q*u-bend*v)-shift,(v*z)+Y
 a=x if side>0 else x-span
 b=a+span
 points=[p(a,235),p(b,235),p(b,845),p(a,845)]
 M=poly_to_quad(a,235,b,845,points)
 if M is None:return False
 c.concat(M)
 return True
def paper_light(c,x,side,q,bend=TILT,w=890):
 # Local reflection of the edge as the paper inclines. It travels with the ink.
 if q<=0 or q>=1:return
 k=sqrt(1-q*q)
 ground=NAVY if side<0 else WHITE
 bright=0xff0f5a9a if side<0 else 0xffc7dff5
 shadow=mix(ground,NAVY,.24)
 cur=alpha(bright,.38*k)
 f=1/(1.+w*k/1738)
 radius=q*w*f
 if radius<=1:return
 glaze.light(c,x,Y,bend,0,side*radius,[alpha(bright,0),cur,alpha(shadow,.15*k),alpha(shadow,0)],[0,.068,.36,1])
def opening(c,t):
 # One side moves ahead of its answer. The held seam never crosses a glyph.
 a=gentle(t,2296,2359)
 x=lerp(X,AXIS,a)
 seam(c,x,TILT,.58*bell(a))
 for side,old,on,land in [(-1,polite(),2293,2355),(1,familiar(),2304,2367)]:
  split=on+26
  front=t<split
  if front:q=cos(pi*.5*e(t,on,split))
  else:q=sin(pi*.5*roll(t,split,land))
  paper_light(c,x,side,q)
  if q<1.e-5:continue
  c.save()
  edge(c,x,Y,TILT,side,(-500,-600,2470,1760))
  if projected(c,x,side,q,depth=.68):
   color=WHITE if side<0 else BLUE
   if front:old.draw(c,mix(color,SKY,.48*(1-q)))
   else:
    c.translate(x-AXIS,0)
    if side<0:LEFT.draw(c,mix(WHITE,SKY,.38*(1-q)))
    else:
     TITLE.words[2].draw(c,mix(NAVY,BLUE,.8*(1-q)))
     TITLE.words[3].draw(c,mix(BLUE,SKY,.76*(1-q)))
  c.restore()
def read(c,t):
 seam(c,AXIS,TILT,0)
 A,B,C,D=TITLE.words
 # The writer’s “You” picks up a little extra light inside its ink.
 t0=bump(t,2385,2437,2475)
 A.draw(c,mix(WHITE,0xffa4ddff,t0))
 B.draw(c,WHITE)
 C.draw(c,NAVY)
 D.draw(c,BLUE)

def choice(c,t,mode=0):
 A=TITLE;B=common()
 if t<=2449:read(c,t);return
 if t>=2517:
  single(c);return
 q=gentle(t,2457,2517)
 x=lerp(AXIS,X,q)
 tilt=TILT+.044*bell(q)
 seam(c,x,tilt,.75*bell(q))
 color=mix(WHITE,0xffa4ddff,bump(t,2385,2437,2475))
 # Send the middle words back to the crease.
 for m,side,a0,a1 in [(A.words[1],-1,2449,2490),(A.words[2],1,2455,2493)]:
  k=cos(pi/2*e(t,a0,a1))
  if k>.00001:
   paper_light(c,x,side,k,tilt,435)
   if k>.016:
    c.save()
    edge(c,x,Y,tilt,side,(-500,-600,2470,1760),aa=False)
    if projected(c,x,side,k,bend=tilt,depth=1.15,span=525):
     c.translate(x-AXIS,0)
     m.draw(c,mix(WHITE,SKY,.48*(1-k)) if side<0 else mix(NAVY,BLUE,.66*(1-k)))
    c.restore()
 # The two original parties contribute different letters to the shared word.
 # The writer keeps the capital. The addressee supplies its lower-case ending.
 y0=A.part('Y');ou0=A.part('ou')
 y1=A.part(BEGIN);ou1=A.part('ou',BEGIN)
 end_y=B.part('Y');end_ou=B.part('ou')
 pair_a=tween(y0.box,end_y.box,q)
 pair_b=tween(ou1.box,end_ou.box,q)
 warm=mix(BLUE,NAVY,e(t,2489,2512))
 if t<2479:
  r=A.part('you')
  l,y,h,d=tween(r.box,B.box,q)
  c.save();c.translate((l+h)/2,(y+d)/2)
  c.scale((h-l)/r.w,(d-y)/r.h);c.translate(-r.x,-r.y)
  fade=1-e(t,2449,2476)
  A.part(BEGIN-1).draw(c,warm,opacity=fade)
  A.range(BEGIN+3).draw(c,warm,opacity=fade)
  c.restore()
 # Turn the duplicate strokes out of sight before the final two approach.
 take=e(t,2478,2499)
 incl=cos(pi*.5*take)
 flare=sin(pi*take)
 if incl>.0001:
  py=tween(y1.box,end_y.box,q)
  po=tween(ou0.box,end_ou.box,q)
  # Full-size kerning allows the Y to overhang. Release that overhang
  # as the duplicate strokes narrow, or its arm would touch a departing o.
  kl=lerp(ou0.box[0]-y0.box[2],end_ou.box[0]-end_y.box[2],q)
  kr=lerp(ou1.box[0]-y1.box[2],end_ou.box[0]-end_y.box[2],q)
  pos_left=pair_a[2]+lerp(kl,6.,take)
  pos_right=pair_b[0]-lerp(kr,6.,take)
  ly=(po[1]+po[3])*.5
  ry=(py[1]+py[3])*.5
  h1=(po[3]-po[1])*.5*(1-.07*flare)
  h2=(py[3]-py[1])*.5*(1-.07*flare)
  ou0.fit(c,(pos_left,ly-h1,pos_left+(po[2]-po[0])*incl,ly+h1),mix(color,SKY,.86*flare))
  capital(c,(pos_right-(py[2]-py[0])*incl,ry-h2,pos_right,ry+h2),
          gentle(t,2467,2499),mix(warm,SKY,.71*flare))
 # As "ou" crosses the gutter, the two halves become one printed word.
 for side,col in [(-1,color),(1,warm)]:
  c.save();edge(c,x,Y,tilt,side,(-500,-600,2470,1760),aa=False)
  y0.fit(c,pair_a,col);ou1.fit(c,pair_b,col)
  c.restore()
def single(c,x=X,y=Y,tilt=TILT):
 seam(c,x,tilt,0)
 m=common()
 for side,col in [(-1,WHITE),(1,NAVY)]:
  c.save();edge(c,x,y,tilt,side,(-620,-400,2540,1460),aa=False)
  m.draw(c,col)
  c.restore()

def part(c,t,take=0):
 q=e(t,2528,2569)
 k=bell(q)
 if q==0:single(c);return
 width=WIDTH-21*(1-out(t,2549,LAND))-7*(1-e(t,2560,LAND))
 logo(c,width=width)
 for side in (-1,1):
  x=X+side*1185*q
  c.save()
  edge(c,x,Y,TILT,side,(-1520,-400,3430,1460))
  c.drawPaint(paint(NAVY if side<0 else WHITE))
  if q<.99:
   # The two folds share the same vanishing point.
   c.translate(x-X,0)
   if take==0:
    common().draw(c,WHITE if side<0 else NAVY,dx=-side*92*k,dy=12*k)
   elif take==1:
    if projected(c,X,side,1-q,bend=TILT,depth=3.0):
     common().draw(c,WHITE if side<0 else NAVY)
   c.translate(X-x,0)
  c.restore()
  # A single contact shadow where each fold clears the mark.
  if k>.001 and 0<x<W:
   radius=79*(.4+.6*k)
   col=alpha(NAVY,.142*k)
   g=grad((x,Y),(x-side*radius,Y-side*radius*TILT),[alpha(NAVY,0),col,alpha(NAVY,0)],[0,.05,1])
   rect(c,0,0,W,H,g)
def close(c,t):
 q=gentle(t,2527,2557)
 opening=roll(t,2556,LAND)
 if q==0:single(c);return
 if q>=1:
  logo(c,width=WIDTH*(.923+.077*opening))
  return
 # A precise book-close. Carry both readings to the central axis.
 extension=1260*(1-q)
 z=cos(pi*q/2)
 for side in (-1,1):
  c.save();edge(c,X,Y,TILT,side,(-800,-630,2720,1710),aa=False)
  edge(c,X+side*extension,Y,TILT,-side,(-800,-630,2720,1710))
  c.drawPaint(paint(NAVY if side<0 else WHITE))
  if projected(c,X,side,z,bend=TILT,depth=1.8):
   common().draw(c,WHITE if side<0 else NAVY)
  c.restore()
def throw(c,t):
 # The complete signed page slides out from behind one deep-blue edge.
 q=gentle(t,2524,2567)
 if q<=0:single(c);return
 adj=1-gentle(t,2543,LAND)
 mark_x=X+54*adj
 logo(c,width=WIDTH,x=mark_x)
 x=X-1185*q
 c.save()
 edge(c,x,Y,TILT,-1,(-1290,-500,3210,1570))
 c.drawPaint(paint(NAVY))
 common().draw(c,WHITE,dx=x-X)
 c.restore()
 c.save()
 edge(c,x,Y,TILT,1,(-1290,-500,3210,1570))
 edge(c,x+1185*(1-q),Y,TILT,-1,(-1290,-500,3210,1570))
 c.drawPaint(paint(WHITE))
 common().draw(c,NAVY,dx=x-X)
 c.restore()
def punch(c,t,mode=4):
 # The closing band phrase. One word. Clear ground. One whole signature.
 if t<2559:
  q=gentle(t,2536,2559)
  x=lerp(X,-225,q)
  if q<=0:single(c);return
  slope=TILT+.036*bell(q)
  if mode==5:
   t0=e(t,2547,2559)
   c.save();scale_at(c,X,Y,1,1-t0*.91)
  single(c,x=x,tilt=slope)
  glaze.standard(c,x,Y,slope,190,[alpha(NAVY,0),alpha(BLUE,.59*bell(q)),alpha(BLUE,0),
    alpha(NAVY,.106*bell(q)),alpha(NAVY,0)],[0,.481,.501,.514,1])
  if mode==5:c.restore()
  return
 size=1-.078*(1-roll(t,2559,LAND))
 logo(c,width=WIDTH*size)
def frame(c,t,take=4):
 if t<2293:
  from callback import frame as prev
  prev(c,t)
 elif t<2367:opening(c,t)
 elif t<2449:read(c,t)
 elif t<2517:choice(c,t)
 elif t<LAND:
  if take<=1:part(c,t,take)
  elif take==2:close(c,t)
  elif take==3:throw(c,t)
  else:punch(c,t,take)
 else:logo(c,width=WIDTH)

