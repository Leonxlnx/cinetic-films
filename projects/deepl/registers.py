"""Two contacts, one message. Centre a choice while borrowing the real control."""
import overture as intro
from controls import *

def client():return T('Writing to a new client?',129)
def try_formal():return T('Try formal.',143,488,525)
def friend():return T('To your oldest friend?',132)
def informal():return T('Go informal.',150,960,224)
def translated():return U(FORM,140)
def casual():return U(CASUAL,140)

def client_entry(c,t):
 if t<547:intro.language(c,t,hide=gentle(t,521,547))
 A=client()
 if t<=568:
  flit(c,A,t,[523,529,534,541,548],20,[NAVY,NAVY,NAVY,BLUE,BLUE],85)
 else:
  A.before('new client?').draw(c,NAVY)
  m=A.part('new client?')
  f=roll(t,576,614)
  if f<=0 or f>=1:m.draw(c,BLUE)
  else:
   x=lerp(m.box[0]-222,m.box[2]+222,f)
   def skim(xx,yy):
    d=np.clip((xx-x)/240,-1,1)
    strength=(1-d*d)**2
    return xx-strength*9,yy-8*strength
   draw(c,mapto(m,skim),rake(x,Y,178,BLUE,BLUE,0xff51b6fa,.22))
def propose(c,t):
 A=client();B=try_formal()
 if t<656:
  q=gentle(t,619,653)
  turn_ink(c,A.before('new client?'),B.all,q,NAVY,BLUE,radius=137,skew=.32,height=-12)
  if q>.65:B.part('Try').draw(c,mix(BLUE,NAVY,e(t,636,652)))
  s=e(t,621,640);old=A.part('new client?')
  old.draw(c,BLUE,dy=-81*s,opacity=1-s**5,sx=1-.075*s,sy=cos(s*pi/2))
 elif t<725:
  B.accent(c,'formal.')
 else:
  q=e(t,723,744)
  B.words[0].draw(c,NAVY,dy=-(75*q),opacity=1-q,sy=1-q*.5)
  B.words[1].draw(c,BLUE,dy=-(75*q),opacity=1-q,sy=1-q*.5)

def opening_rule_trim(t):
 # Leave the terminal punctuation its own space as the short line
 # swings into view. This extends to the original width before opening.
 return 111*(1-e(t,633,646))
def first_control(c,t):
 arrive=press(t,634,659)
 slide=gentle(t,720,755)
 off=gentle(t,796,818)
 button_x=lerp(1709,1822,slide)
 button_y=lerp(284+151*(1-arrive),433,slide)-off*79
 scale=lerp(1.96,1.70,slide)
 form_menu(c,t,657,704,2,0,button_x-195*scale,button_y+179*scale,scale,
           arrive*(1-off),arrive*(1-e(t,721,746)),34,trim=opening_rule_trim(t))
def paint_rule(c,x,y,width,opacity):
 if width<=.01 or opacity<=.001:return
 rule(c,(x-width/2,y),(x+width/2,y),2,alpha(BORDER,opacity),False)

def formal_example(c,t):
 # Left cell recedes as its translated counterpart grows. Match each glyph to
 # the same vector, leaving the pronoun blue when the toolbar is gone.
 left=U(ORIGINAL,75,84,657,align=0)
 right=U(FORM,75,1044,657,align=0)
 large=translated()
 ready=roll(t,725,756)
 shift=gentle(t,793,833)
 retreat=gentle(t,790,820)
 dy=104*(1-ready)-93*retreat
 alpha_=ready*(1-retreat)
 e_header=e(t,730,753)*(1-retreat)
 if t<821:
  paint_rule(c,X,350+dy,W*ready,alpha_)
  paint_rule(c,X,511+dy,W*ready,alpha_)
  tag(c,'English',87,272+dy,48,INK,opacity=e_header)
  icon(c,'SwitchHorizontal',960,272+dy,61,alpha(INK,e_header))
  tag(c,'German',1044,272+dy,48,INK,opacity=e_header)
  rule(c,(960,511+dy),(960,511+dy+(H-500)*ready),2,alpha(BORDER,alpha_),False)
 if t<817:
  onset=press(t,731,754)
  c.save()
  c.translate(0,42*(1-onset))
  c.translate(-1065*shift,0)
  mark0=left.part('you')
  hi=e(t,747,767)
  intro.poly_select(c,mark0,hi,0,(1-retreat)*e_header,PRESS_SELECTED,pad=10)
  left.accent(c,'you',mix(INK,BLUE,hi),INK,opacity=onset*(1-retreat))
  c.restore()
 if t<777:
  flit(c,right,t,[742,746,750,756],19,[INK,INK,INK,INK],29)
 else:
  c.save()
  c.translate(lerp(right.x,large.x,shift),lerp(right.y,large.y,shift))
  k=lerp(1,large.size/right.size,shift);c.scale(k,k);c.translate(-right.x,-right.y)
  hi=e(t,777,791)
  intro.poly_select(c,right.part('Sie'),hi,0,1-shift,PRESS_SELECTED,pad=10)
  right.accent(c,'Sie',mix(INK,BLUE,hi),mix(INK,NAVY,shift))
  c.restore()
def formal_close(c,t):
 line=translated()
 bright=line.part('Sie')
 x=lerp(bright.box[0]-165,bright.box[2]+200,roll(t,829,872))
 a,_,b=line.split('Sie')
 a.draw(c,NAVY);b.draw(c,NAVY)
 bright.draw(c,rake(x,Y,141,BLUE,BLUE,0xff249ef5,.37))
def client_to_friend(c,t):
 A=translated();B=friend()
 # The address in the middle is given the extra half beat.
 turns=[('Haben','To',862,888,NAVY,NAVY),('Sie','your',864,889,BLUE,BLUE),
        ('eine','oldest',867,892,NAVY,NAVY),('Minute?','friend?',869,895,NAVY,NAVY)]
 for a,b,start,end,ca,cb in turns:
  c.save()
  if a=='Minute?':c.translate(30*bell(e(t,868,895)),0)
  hinge(c,A.part(a),B.part(b),e(t,start,end),ca,cb,light=SKY)
  c.restore()
def friend_offer(c,t):
 A=friend()
 o=e(t,913,939)
 l,f,r=A.split('your')
 l.draw(c,NAVY)
 f.draw(c,mix(BLUE,NAVY,o))
 A.part('oldest').draw(c,mix(NAVY,BLUE,o))
 A.part('friend?').draw(c,mix(NAVY,BLUE,o))
def pair(c,t):
 # The existing i and n in friend slip into the new register.
 A=friend();B=informal()
 p=gentle(t,951,991)
 if t<973:
  old=e(t,947,968)
  intro.opening_edge(c,A.before('oldest'),1-old,NAVY)
  intro.opening_edge(c,A.part('oldest'),1-e(t,946,966),BLUE)
  intro.opening_edge(c,A.part('fr'),1-e(t,947,962),BLUE)
  for piece in [A.part(A.txt.index('friend')+3),A.after('frien')]:
   k=e(t,949,966);piece.draw(c,BLUE,opacity=1-k,dy=45*k,sy=1-.66*k)
 for v in ['i','n']:
  a=A.part(v);b=B.part(v)
  bend=bell(p)
  bridge(c,a,b,p,BLUE,dy=-56*bend)
 go=B.part('Go');rhs=B.part('formal.')
 if t>=971:
  reveal(c,go,t,971,991,NAVY,58)
  end=lerp(A.part('n').box[2],B.part('n').box[2],p)
  q=roll(t,978,1001)
  c.save();c.translate(max(0,(end-B.part('n').box[2])),0)
  intro.opening_edge(c,rhs,q,BLUE)
  c.restore()
def second_control(c,t):
 arrive=press(t,979,1002)
 slide=gentle(t,1059,1091)
 off=gentle(t,1133,1165)
 bx=lerp(1259,1662,slide)
 by=lerp(418+39*(1-arrive),311,slide)-57*off
 z=lerp(1.73,1.89,slide)
 form_menu(c,t,998,1045,0,1,bx-195*z,by+179*z,z,arrive*(1-off),
           arrive*(1-off),lerp(34,220,slide))
def title_second(c,t):
 line=informal()
 q=e(t,1048,1075)
 if q<1:line.accent(c,'informal.',dy=-97*q,sy=1-.45*q,opacity=1-q)
def quick_flip(c,a,b,q,ca,cb):
 if q<=0:a.draw(c,ca);return
 if q>=1:b.draw(c,cb);return
 l,y,r,d=tween(a.box,b.box,h(q))
 cs=cos(pi*q);sn=sin(pi*q)
 if abs(cs)<.008:return
 old=cs>0
 m,color=(a,ca) if old else (b,cb)
 hgt=(d-y)*abs(cs);yy=(y+d)*.5
 m.fit(c,(l,yy-hgt*.5,r,yy+hgt*.5),mix(color,SKY,.48*sn**3))
def second_result(c,t):
 scale=roll(t,1065,1090)
 shift=gentle(t,1133,1178)
 c.save()
 c.translate(0,95*(1-shift)+68*(1-scale))
 scale_at(c,X,Y,.925+.075*shift)
 A=translated();B=casual()
 if t<1084:
  for i,w in enumerate(A.words):
   q=press(t,1062+i,1086+i)
   w.draw(c,NAVY if i!=1 else BLUE,opacity=q,dy=(1-q)*39,sy=1-.14*(1-q))
 else:
  ch=e(t,1090,1115)
  verb=e(t,1094,1119)
  big=e(t,1091,1118)
  bridge(c,A.part('Ha'),B.part('Ha'),h(verb),NAVY)
  quick_flip(c,A.part('ben'),B.part('st'),verb,NAVY,NAVY)
  quick_flip(c,A.part('Sie'),B.part('du'),ch,BLUE,BLUE)
  bridge(c,A.after('Sie'),B.after('du'),h(big),NAVY)
 c.restore()
def frame(c,t):
 if t<619:client_entry(c,t)
 elif t<833:
  if t<746:propose(c,t)
  if t>=725:formal_example(c,t)
  if t>=633 and t<819:first_control(c,t)
 elif t<862:formal_close(c,t)
 elif t<895:client_to_friend(c,t)
 elif t<947:friend_offer(c,t)
 elif t<1196:
  if t<1001:pair(c,t)
  else:title_second(c,t)
  if t>1061:second_result(c,t)
  if t>=978:second_control(c,t)
 else:casual().accent(c,'du')
