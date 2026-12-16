"""Small, uncompressed contact details for the motion director."""
from studies import *
import assembly
from assembly import gift
def window(name,poses,subject,rect0,columns=3,k=1.):
 guard.budget(ROOT,10)
 l,t,r,b=rect0
 width=round((r-l)*k);height=round((b-t)*k)
 rows=math.ceil(len(poses)/columns)
 s=sk.Surface((width+6)*columns+6,(height+22)*rows+6)
 c=s.getCanvas();c.clear(0xffc7dae7)
 for i,p in enumerate(poses):
  x=6+(i%columns)*(width+6);y=6+(i//columns)*(height+22)
  c.save()
  clip(c,x,y,x+width,y+height)
  c.translate(x,y);c.scale(k,k);c.translate(-l,-t)
  rect(c,l-5,t-5,r+5,b+5,WHITE)
  subject(c,p)
  c.restore()
  U(str(p),12,x+3,y+height+8,500,align=0).draw(c,NAVY)
 save(s,'review/'+name+'.png')
def samples():
 for choice in sys.argv[1:]:
  if choice=='flight':
   draw=lambda c,p:gift.frame(c,*p)
   window('foot',[(t,n) for n in (5,7,8,9) for t in (1752,1755,1759,1764)],draw,(887,238,1333,651),4,.73)
   window('shoulder',[(t,n) for n in (7,8,9) for t in (1760,1768,1774)],draw,(606,184,1583,690),3,.505)
   poses('gift',[1708,1710,1713,1715,1719,1723],'take-off',3,432)
  if choice=='jump':
   draw=lambda c,p:gift.frame(c,p)
   window('jump',[1744,1747,1749,1750,1751,1753,1756,1759],draw,(1000,259,1297,649),4,.89)
   window('arc-legs',[1750,1756,1762,1768,1774,1780,1784,1788,1790],draw,(558,163,1534,670),3,.525)
  if choice=='move':
   window('common-gestures',[879,881,883],assembly.frame,(768,387,1450,650),3,.81)
   window('couple',[2485,2493,2496,2498,2504,2513],assembly.frame,(482,393,1448,674),2,.77)
   poses('preferences',[622,631,636,643,664,949,958,965,972,980,985,1078],'movements',3,435)
if __name__=='__main__':samples()

