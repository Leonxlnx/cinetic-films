"""Carry the colour of the pressed Moment through the changing noun.

Rehearse the transition inside the actual ink. One sample follows the
initial, one follows the trailing letters, one keeps the whole word.
"""
from paper import *
from permutation import whole_shape
PRESSED=0xff1b3bb2

def shade(t,mode,cols,j,base):
 if j<0 or j>=6:return base
 if mode==1:
  u0=e(t,1682,1694)*(1-e(t,1703,1717))
  u1=e(t,1695,1708)*(1-e(t,1714,1728))
  u2=e(t,1708,1729)
  power=[u0,u1,u2,0.,0.,0.][j]
 elif mode==2:
  u0=e(t,1684,1695)
  k=cols[0]+(cols[2]-cols[0])*e(t,1696,1728)
  sigma=abs(cols[1]-cols[0])*.93
  power=exp(-.5*((cols[j]-k)/sigma)**2)*u0
  if j!=2:power*=1-e(t,1717,1729)
 elif mode==3:
  u0=e(t,1682,1696)
  k=cols[5]+(cols[2]-cols[5])*e(t,1693,1728)
  sigma=abs(cols[4]-cols[5])*1.15
  power=exp(-.5*((cols[j]-k)/sigma)**2)*u0
  if j!=2:power*=1-e(t,1716,1729)
 elif mode==4:
  power=e(t,1683,1698)
  if j!=2:power*=1-e(t,1707,1729)
 elif mode==5:
  power=e(t,1687,1700)
  travel=gentle(t,1702,1729)
  angle=(5-j)/10
  if j<2:power*=1-e(travel,j*.2,.75+j*.14)
  if j>2:power*=1-e(travel,angle,.7+angle)
 else:return base
 return mix(base,mix(PRESSED,BLUE,e(t,1690,1709)),power)
def transfer(c,t,mode,A,B,q,col):
 n=A.txt.index('Minute')
 slots=[lerp(A.part(n+i).x,B.part(n+i).x,q) for i in range(6)]
 for (i,a,_),(j,b,_) in zip(A.chars,B.chars):
  assert i==j
  ink=shade(t,mode,slots,i-n,col)
  if q<=.00001:a.draw(c,ink)
  elif q>=.99999:b.draw(c,ink)
  else:
   box=tween((a.x,a.y,a.w,a.h),(b.x,b.y,b.w,b.h),q)
   whole_shape(c,a,b,q,box,ink)
def phrase(c,t,mode,A,B,q):
 m=A.part('eine Minute')
 left,top,right,bottom=tween(m.box,B.box,q)
 c.save()
 c.translate(left,top);c.scale((right-left)/m.w,(bottom-top)/m.h);c.translate(-m.box[0],-m.box[1])
 n=A.txt.index('Minute')
 slots=[A.part(n+i).x for i in range(6)]
 for i,a,_ in A.chars:
  if n-5<=i<n+6:a.draw(c,shade(t,mode,slots,i-n,NAVY))
 c.restore()

if __name__=='__main__':
 import gift,alternatives
 from layout_checks import window
 from studies import board
 actual=sys.modules['fount']
 face_actual=actual.transfer
 bridge_actual=actual.phrase
 def trial(c,pose):
  t,mode=pose
  actual.transfer=lambda c,t,k,A,B,q,col:transfer(c,t,mode,A,B,q,col)
  actual.phrase=lambda c,t,k,A,B,q:phrase(c,t,mode,A,B,q)
  try:
   if t<1701:alternatives.frame(c,t)
   else:gift.approach(c,t)
  finally:
   actual.transfer=face_actual
   actual.phrase=bridge_actual
 poses=[(f,m) for m in (0,1,3,4,5) for f in (1692,1706,1715,1721)]
 window('press-colour',poses,trial,(741,342,1537,674),4,.473)
 board('press-context',[(f,m) for m in (0,2,4) for f in (1686,1694,1704,1717)],trial,4,384)

