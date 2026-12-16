"""An address to a person is also an address to the tone control."""
from registers import *
import front,address,presswork,recipient,answerback

def try_it():return T('Try formal.',143,488,508)

def slide_roll(c,old,new,q,c0,c1,phase=.14):
 # A few letters of available depth separate the moving lines on this face.
 # Projection is cylindrical, anchor is the live centre of the type.
 if q<=0:old.draw(c,c0);return
 if q>=1:new.draw(c,c1);return
 R=max(old.h,new.h)*.81
 alpha0=2.07
 mid=lerp(old.y,new.y,h(q));cx=lerp(old.x,new.x,h(q))
 width=lerp(old.w,new.w,h(q))
 for m,side,color in [(old,0,c0),(new,1,c1)]:
  def coords(x,y):
   local=(x-m.x)/m.w
   z=np.clip((q-phase*(local+.5))/(1-phase),0,1)
   z=z*z*(3-2*z)
   theta=np.arcsin((y-m.y)/R)+alpha0*(z-side)
   p=np.clip(theta,-pi*.5,pi*.5)
   yy=np.sin(p)
   xx=local*width
   return cx+xx,mid+yy*R
  p=mapto(m,coords,step=3.)
  rim=mix(color,BLUE,.8*bell(q))
  gloss=mix(color,SKY,.86*bell(q))
  g=grad((0,mid-R),(0,mid+R),[gloss,rim,color,color,rim,gloss],[0,.14,.27,.73,.86,1])
  draw(c,p,g)

def hand(c,t,variant=0):
 A=client();B=try_it()
 if t<658:
  L=A.before('new client?');R=A.part('new client?')
  out=e(t,620,642)
  u0=u(t,616,651)
  # Clear the area reserved for the real choice. The title now sits
  # at the height of the actual first option.
  R.draw(c,BLUE,dy=78*out,sy=1-out,opacity=1-out**4)
  if variant==0:
   # The two folds share the same base but the verb lands a little earlier.
   for i,(a,b,into) in enumerate([(A.part('Writing'),B.part('Try'),NAVY),
                                 (A.part('to a'),B.part('formal.'),BLUE)]):
    q=e(t,616+i*8,644+i*8)
    hinge(c,a,b,q,NAVY,into,'mid',SKY)
  elif variant==1:
   slide_roll(c,L,B.all,u0,NAVY,BLUE,.22)
   if u0>.68:
    B.part('Try').draw(c,mix(BLUE,NAVY,e(u0,.68,1)),opacity=e(u0,.68,.91))
  else:
   shift=gentle(t,617,647)
   inout=e(t,619,646)
   if inout<=.5:
    front.page(c,L,1-2*inout,L.box[0],1,NAVY,SKY,lift=20)
   else:
    front.page(c,B.all,2*inout-1,B.box[0],1,BLUE,SKY,lift=20)
    if inout>.93:B.part('Try').draw(c,mix(BLUE,NAVY,e(inout,.93,1)))
 elif t<723:B.accent(c,'formal.')
 else:
  q=e(t,723,744)
  B.words[0].draw(c,NAVY,dy=-(75*q),opacity=1-q,sy=1-q*.5)
  B.words[1].draw(c,BLUE,dy=-(75*q),opacity=1-q,sy=1-q*.5)
def selected_trigger(t):
 # Same source crop as the first selection. Formal is already active.
 a=press(t,933,962)
 raise_=gentle(t,948,1000)
 slide=gentle(t,1059,1091)
 off=gentle(t,1133,1165)
 bx=lerp(1196,1259,raise_)
 by=lerp(823,418,raise_)+65*(1-a)
 z=lerp(1.59,1.73,raise_)
 return lerp(bx,1662,slide),lerp(by,311,slide)-57*off,lerp(z,1.89,slide),a*(1-off),slide
def formal_then_familiar(c,t):
 bx,by,z,alpha_,slide=selected_trigger(t)
 form_menu(c,t,998,1045,0,1,bx-195*z,by+179*z,z,alpha_,
      alpha_*e(t,952,983),lerp(34,220,slide))
def formal_lift(c,t,end,source=True):
 if source:
  bx,by,z,alpha_,slide=selected_trigger(t)
  presswork.print_into(c,U(FORMAL,28.1,0,0,500,align=0),informal(),bx,by,z,t,end,2)
  return
 B=informal()
 p=gentle(t,959,991)
 if p<=0:return
 m=B.part('formal.')
 bx,by,z,alpha_,slide=selected_trigger(t)
 current=U(FORMAL,28.1,0,0,500,align=0)
 base=341-current.w
 form=current.part('Formal')
 l=bx+z*(base-422)
 r=l+form.w*z
 start=(l,by-form.h*z*.5,r,by+form.h*z*.5)
 left,b,right,d=tween(start,m.box,p)
 left=lerp(left,max(left,end+m.box[0]-B.part('n').box[2]),e(p,.49,.69))
 box0=(left,b,left+r-l+p*(m.w-r+l),d)
 c.save()
 cut=by-28*z
 clip(c,0,0,W,cut)
 k=bell(p)
 shade=grad((left,b),(left,d),[mix(BLUE,SKY,.7*k),BLUE,mix(BLUE,NAVY,.55*k)])
 m.fit(c,box0,shade,opacity=alpha_)
 c.restore()
def dynamic_pair(c,t):
 A=friend();B=informal()
 g=e(t,946,959)
 if g<1:
  for m,col in [(A.part('your'),NAVY),(A.part('oldest'),BLUE),(A.part('fr'),BLUE),
                (A.part(A.txt.index('friend')+3),BLUE),(A.after('frien'),BLUE)]:
   m.draw(c,col,dy=86*g,sy=1-.48*g,opacity=1-g)
 # The small o in To survives its change to Go.
 p=gentle(t,945,986)
 lift=-62*bell(p)
 r=e(t,950,978)
 T0=A.part('T');G=B.part('G');o=A.part('o');o1=B.part('o')
 lift1=-77*bell(p)
 bridge(c,o,o1,p,NAVY,dy=lift1)
 a,b,d,f=tween(T0.box,G.box,p)
 cs=abs(cos(r*pi));k=(a+d)*.5
 if cs>.0003:
  (T0 if r<.5 else G).fit(c,(k-.5*(d-a)*cs,b+lift1,k+.5*(d-a)*cs,f+lift1),mix(NAVY,BLUE,.7*sin(pi*r)))
 # The i and n are already in friend. Neither is printed twice.
 # Lead with the vertical move to clear the outgoing fr ligature.
 p=gentle(t,949,982)
 heel=gentle(t,946,982)
 for i,ch in enumerate(('i','n')):
  bridge(c,A.part(ch),B.part(ch),p,BLUE,dy=-(116-21*i)*bell(heel))
 end=lerp(A.part('n').box[2],B.part('n').box[2],p)
 formal_lift(c,t,end)

def instant(c,t):
 scale=roll(t,1062,1092)
 shift=gentle(t,1133,1178)
 c.save()
 c.translate(0,95*(1-shift)+68*(1-scale))
 scale_at(c,X,Y,.925+.075*shift)
 A=translated();B=casual()
 # Show only the beginning of a change until the two dependent words agree.
 arrival=e(t,1070,1088)
 old=mix(WHITE,NAVY,arrival)
 old_pro=mix(WHITE,BLUE,e(t,1073,1087))
 ch=e(t,1068,1097)
 verb=e(t,1072,1102)
 tail=e(t,1069,1099)
 bridge(c,A.part('Ha'),B.part('Ha'),h(verb),old)
 quick_flip(c,A.part('ben'),B.part('st'),verb,old,NAVY)
 quick_flip(c,A.part('Sie'),B.part('du'),ch,old_pro,BLUE)
 bridge(c,A.after('Sie'),B.after('du'),h(tail),old)
 c.restore()

def frame(c,t,v=0):
 if t<568:address.change_register(c,t,2)
 elif t<616:client_entry(c,t)
 elif t<833:
  if t<746:recipient.version(c,t,6)
  if t>=725:formal_example(c,t)
  if t>=633 and t<819:first_control(c,t)
 elif t<862:formal_close(c,t)
 elif t<895:client_to_friend(c,t)
 elif t<1196:
  if t<946:friend_offer(c,t)
  elif t<1001:dynamic_pair(c,t)
  else:title_second(c,t)
  if t>1070:answerback.output(c,t,3,selected_trigger)
  if t>=933:formal_then_familiar(c,t)
 else:casual().accent(c,'du')

