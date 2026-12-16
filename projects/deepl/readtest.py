"""Choose the pressure and landing of the first three short reads.

Only direct art proofs and type geometry are involved. A temporary switch
lets two arrangements use the identical voice on either side of the change.
"""
from studies import *
import front,tongue,address,registers
from layout_checks import window
def first_half(c,pose):
 f,k=pose
 save=front.e
 def pressure(t,a,b):
  if (a,b) not in [(117,141),(119,139)]:return save(t,a,b)
  if k==1:return save(t,a+(5 if a==117 else 4),b+1)
  if k==2:return save(t,a,b)**1.85
  if k==3:return save(t,a+(4 if a==117 else 3),b)**1.27
  return save(t,a,b)
 front.e=pressure
 try:front.selected(c,f)
 finally:front.e=save
def first_question(c,pose):
 f,k=pose
 old=tongue.gentle
 oldroll=tongue.local_roll
 tempo=[(307,350,321,25,330,27),(304,344,319,25,325,24),(306,342,320,24,326,23)][k]
 def phase(t,a,b):
  return old(t,*tempo[:2]) if (a,b)==(307,350) else old(t,a,b)
 def flow(c,m,t,a,b):
  i=2 if a==321 else 4
  a=tempo[i]
  return oldroll(c,m,t,a,a+tempo[i+1])
 tongue.gentle=phase;tongue.local_roll=flow
 try:
  c.drawPaint(paint(NAVY))
  tongue.branch(c,f)
 finally:
  tongue.gentle=old;tongue.local_roll=oldroll
def recipient(c,pose):
 f,mode,k=pose
 saved=address.reveal
 def earlier(c,m,t,start,finish,*args,**kw):
  if k==1:start={536:534,539:537,543:540,548:543}.get(start,start)
  if k==2:start={536:535,539:538,543:540,548:541}.get(start,start)
  return saved(c,m,t,start,start+20,*args,**kw)
 address.reveal=earlier
 try:address.change_register(c,f,mode)
 finally:address.reveal=saved
def initial():
 points=[124,128,132,136]
 board('first-reading',[(f,k) for k in range(4) for f in points],first_half,4,392)
 window('first-contact',[(f,k) for k in range(4) for f in [125,132,136]],
        first_half,(917,423,1640,642),3,.734)
 points=[328,335,340,345]
 board('question-reading',[(f,k) for k in range(3) for f in points],first_question,4,392)
 window('question-clearance',[(f,k) for k in [0,1,2] for f in (329,333,337)],first_question,
        (1160,430,1920,638),3,.673)
 points=[542,550,555,561]
 board('recipient-reading',[(f,mode,k) for mode,k in [(2,0),(2,1),(3,1),(2,2)] for f in points],recipient,4,392)
if __name__=='__main__':initial()
