"""A change of language and a change of recipient.

Keep the in of In German when Writing appears around it. The upper-case
letter already contains the stem and dot of the receiving lower-case i.
"""
from controls import *
from permutation import bits,whole_shape
import front,registers
import overture as old

def lower_i(c,a,b,p,dy,color):
 if p<=0:a.draw(c,color,dy=dy);return
 if p>=1:b.draw(c,color);return
 tip,stem=sorted(bits(b,True),key=lambda z:z.y)
 l,t,r,d=tween(a.box,b.box,p)
 y=t+dy
 half=(r-l)*.5
 center=(l+r)*.5
 upper=e(p,.13,.77)
 h0=lerp(a.w,stem.w,p)*.5
 # The dot takes a small section of the original stroke. Register the
 # lower end, then open the aperture without a separate punctuation cue.
 z=y+lerp(a.w,stem.box[1]-b.box[1],upper)-.35*(1-upper)
 tipbottom=y+lerp(a.w,tip.h,upper)
 joined=sk.Path()
 joined.addRoundRect(sk.Rect.MakeLTRB(l,y,r,tipbottom),half*upper,half*upper)
 joined.addRect(sk.Rect.MakeLTRB(center-h0,z,center+h0,d+dy))
 joined.setFillType(sk.PathFillType.kWinding)
 draw(c,joined,color)

def change_register(c,t,mode=2):
 A=old.german();B=registers.client()
 if mode==0:
  registers.client_entry(c,t)
  return
 off=e(t,521,543)
 if off<1:
  c.save()
  c.translate(-8,665+48*off)
  header_pair(c,t,1,opacity=1-off)
  c.restore()
  # Make room on the right before the capital I travels into Writing.
  if mode==1:
   for part,inkcol in ((A.words[1],BLUE),(A.after('German,'),NAVY)):
    part.draw(c,inkcol,dx=62*off,dy=-113-73*off,sy=1-.23*off,opacity=1-off)
  elif mode==2:
   c.save();c.translate(92*off,-113-73*off)
   c.translate(0,Y);c.scale(1,1-.34*off);c.translate(0,-Y)
   A.words[1].draw(c,BLUE,opacity=1-off)
   A.after('German,').draw(c,NAVY,opacity=1-off)
   c.restore()
  else:
   c.save();c.translate(84*off,-113)
   for i,(piece,col) in enumerate(((A.words[1],BLUE),(A.words[2],NAVY),(A.words[3],NAVY))):
    v=e(t,521+i*2,538+i*2)
    piece.draw(c,col,dy=-62*v,sy=1-v,opacity=1-v)
   c.restore()
 # Every new neighbour is registered to the two letters in flight.
 p=gentle(t,524,553)
 dy=-113*(1-p)+10*bell(p)
 a=A.part(0);b=B.part(4)
 n=A.part(1);m=B.part(5)
 z=bell(p)
 shade=mix(NAVY,BLUE,.8*z)
 lower_i(c,a,b,p,dy,shade)
 bridge(c,n,m,p,shade,dy=dy)
 if t>532:
  left=B.range(0,4);right=B.part('g')
  xx=lerp(a.box[0],b.box[0],p)-b.box[0]
  xy=lerp(n.box[2],m.box[2],p)-m.box[2]
  c.save();c.translate(xx,dy)
  if mode==1:
   left.grow(c,NAVY,roll(t,532,554),-1)
  elif mode==2:
   front.page(c,left,roll(t,533,554),left.box[2],-1,NAVY,SKY,lift=-26,slant=.08,depth=.88)
  else:
   old.opening_edge(c,left,roll(t,532,555),NAVY,56,True)
  c.restore()
  c.save();c.translate(xy,dy)
  if mode==1:right.grow(c,NAVY,roll(t,537,554))
  elif mode==2:front.page(c,right,roll(t,537,555),right.box[0],1,NAVY,SKY,lift=-15,slant=.03,depth=.49)
  else:old.opening_edge(c,right,roll(t,537,554),NAVY,56)
  c.restore()
 for m,start,col in zip(B.words[1:],[535,538,540,541],[NAVY,NAVY,BLUE,BLUE]):
  reveal(c,m,t,start,start+20,col,85,.4)
def reprint(c,A,B,q,offset,opacity,tint):
 for (_,a,_),(_,b,_) in zip(A,B.chars):
  x=lerp(a.x,b.x,q);y=lerp(a.y+offset,b.y,q)+18*bell(q)
  w,h=tween([a.w,a.h],[b.w,b.h],q)
  whole_shape(c,a,b,q,(x,y,w,h),alpha(tint,opacity))
def heading(c,t,mode=0):
 A=old.german()
 if mode==0:
  old.language(c,t);return
 arm=press(t,461,505)
 dy=-113*arm
 A.accent(c,'German,',dy=dy)
 if t<=455:return
 english=press(t,466,488)
 arrow_up=press(t,473,490)
 dx=-45*(1-english)
 tag(c,'English',539+dx,665,59,INK,opacity=english)
 icon(c,'SwitchHorizontal',952,665,76,alpha(INK,arrow_up))
 B=U('German',59,1109,665,500,align=0)
 xx=1109+B.w+.98*59
 pq=gentle(t,449,484)
 if pq>=.9999:B.draw(c,INK)
 else:
  c.save()
  clip(c,0,A.box[3]+dy+19,W,H,True)
  m=A.txt.index('German')
  src=[z for z in A.chars if m<=z[0]<m+6]
  reprint(c,src,B,pq,dy,e(t,456,471),mix(BLUE,INK,e(t,466,483)))
  c.restore()
 arrow(c,xx,665,59*1.72,alpha(INK,press(t,473,490)))
def trial(c,pose):
 f,style=pose
 if f<=520:heading(c,f,style)
 else:change_register(c,f,style)
if __name__=='__main__':
 from studies import board
 for label,points,modes in [('impression-heading',[463,469,475,481],[0,1]),
                            ('writing-in',[530,538,544,553],[0,1,2,3])]:
  board(label,[(f,k) for k in modes for f in points],trial,4,392)
 from layout_checks import window
 window('writing-face',[(f,k) for k in (2,3) for f in (533,538,542,546)],trial,(186,300,783,645),4,.62)
 # Keep the new typography boards together in a single short job.
 import runpy
 for scene in ['presswork','smallprint','fount','readtest']:
  guard.budget(ROOT,10)
  runpy.run_module(scene,run_name='__main__')

