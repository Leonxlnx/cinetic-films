"""Lift the familiar form directly from the selected language field.

The horizontal rule is the actual bottom of the closing toolbar. The
pronoun and its verb can unfold from this line as a single piece of paper.
"""
from registers import *

def output(c,t,mode,trigger):
 if t<=1070:return
 B=casual()
 scale=roll(t,1062,1092)
 shift=gentle(t,1133,1178)
 zoom=.925+.075*shift
 mid=Y+95*(1-shift)+68*(1-scale)
 if t>=1094:
  c.save();c.translate(0,mid-Y)
  scale_at(c,X,Y,zoom)
  if mode in (2,3):
   intro.poly_select(c,B.part('du'),e(t,1094,1116),e(t,1138,1164),
       1.,PRESS_SELECTED,pad=13)
  B.accent(c,'du')
  c.restore();return
 bx,by,z,alpha_,slide=trigger(t)
 cy=by+53*z
 center=bx-195*z
 edge=(205+lerp(34,220,slide))*z
 # A masked section of paper opens, carrying the result to the same
 # baseline that the translator had printed for the formal address.
 head=B.part('Hast')
 pronoun=B.part('du')
 tail=B.after('du')
 p=gentle(t,1070,1094)
 step=(t-1070)/24.
 onset=press(t,1070,1085)
 # Register the left side to the measured start of this moving rule.
 # Keep enough room for the apparent widening of the top of the H
 # as the paper faces the viewer, then expand around the true centre.
 folded=.655
 left_align=center-edge+folded*(X-B.box[0])+24
 a0=lerp(max(X,left_align) if mode==3 else 893.,X,p)
 scale=lerp(folded,zoom,p)
 center_mark=(pronoun.x-B.box[0])/B.w
 if mode!=4:
  c.save()
  clip(c,0,cy+z,W,H,True)
 for m,color in [(head,NAVY),(pronoun,BLUE),(tail,NAVY)]:
  def unfold(x,y):
   where=(x-B.box[0])/B.w
   if mode==1:delay=0.
   elif mode==2:delay=3.45*(1-where)
   elif mode==3:delay=6.7*np.sqrt((where-center_mark)**2+.00044)
   elif mode==4:delay=4.2*where
   else:raise ValueError(mode)
   q=np.clip((t-1070.-delay)/(24.-delay),0.,1.)
   r=q*q*(3-2*q)
   k=np.sin(r*pi*.5)
   end_y=mid+(y-Y)*zoom
   if mode==4:
    return X+(x-X)*zoom,mid+53*(1.-k)+(y-Y)*zoom*k
   bend=np.cos(r*.5*pi)
   height=(y-Y)*zoom
   distance=(mid-cy)*k+height*k
   persp=1/(1.+height*bend/1930.)
   dx=(x-X)*scale*persp
   return a0+dx,cy+distance*persp
  if mode!=4:
   t0=(t-1070)/24
   press_line=cy+(mid-cy)*sin(pi*.5*h(t0))
   top=press_line-66;bottom=press_line+66
  else:top=mid-64;bottom=mid+64
  light=sin(pi*step)
  brush=grad((0,top),(0,bottom),
    [mix(color,DEEP,light*.65),color,mix(color,0xff38a9ff,.74*light**2)],[0,.58,1])
  draw(c,mapto(m,unfold,step=2.2),ink(brush,onset))
 if mode!=4:c.restore()

if __name__=='__main__':
 import preferences
 from studies import board
 from layout_checks import window
 old=preferences.instant
 def sample(c,pose):
  t,k=pose
  if k==0:preferences.instant=old
  else:preferences.instant=lambda c,t:output(c,t,k,preferences.selected_trigger)
  try:preferences.frame(c,t)
  finally:preferences.instant=old
 poses=[(f,k) for k in (0,1,2,3,4) for f in (1076,1080,1085,1092)]
 board('informal-arrival',poses,sample,4,383)
 window('familiar',[(f,k) for k in (0,2,3,4) for f in (1078,1082,1087,1118)],
    sample,(188,411,1028,799),4,.45)
 board('answered',[(f,3) for f in (1045,1058,1068,1075,1079,1084,1092,1106,1119,1140,1164,1184)],sample,4,387)
