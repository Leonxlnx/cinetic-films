"""Small independent design boards, never continuous previews."""
from paper import *
from crease import *
import importlib,sys

def board(name,poses,subject,columns=3,width=488,padding=6,labels=True):
 guard.budget(ROOT,10)
 rh=round(width*9/16)
 pitch=13 if labels else 0
 count=len(poses)
 size_x=columns*(width+padding)+padding
 size_y=(rh+pitch+padding)*math.ceil(count/columns)+padding
 s=sk.Surface(size_x,size_y);c=s.getCanvas();c.clear(0xffbac9da)
 for j,pose in enumerate(poses):
  x=padding+j%columns*(width+padding)
  y=padding+j//columns*(rh+pitch+padding)
  c.save();clip(c,x,y,x+width,y+rh)
  c.translate(x,y);c.scale(width/1920,width/1920)
  rect(c,-4,-4,1924,1084,WHITE)
  subject(c,pose)
  c.restore()
  if labels:
   label=str(pose)
   a=U(label,10,x+1,y+rh+7,w=550,align=0)
   a.draw(c,NAVY)
 save(s,'review/'+name+'.png')
 print(name,poses,flush=True)
def poses(module,ns,name=None,cols=3,width=482):
 m=importlib.import_module(module)
 board(name or 'board-'+module,ns,m.frame,cols,width)

def n_tests():
 import gift
 poses('gift',[1699,1729,1747,1758,1764,1778,1790,1835,1905],'n-borrow',3,496)
 board('n-takes',[(f,n) for n in (0,1,2) for f in (1755,1766,1779)],lambda c,p:gift.frame(c,*p),3,496)
def pr_test():
 board('pleating',[0,.18,.38,.53,.74,1],
       lambda c,q:prism(c,T('client',228).all,T('friend',228).all,q),3,520)
def boards():
 for op in sys.argv[1:]:
  if op=='n':n_tests()
  elif op=='p':pr_test()
  elif op=='twist':
   import gift
   board('twist',[(f,n) for n in (3,4) for f in (1751,1759,1767,1777)],lambda c,p:gift.frame(c,p[0],p[1],256),4,440)
   poses('gift',[1835,1839,1846],'after-n',3,493)
  elif op=='roll':
   import gift,ident
   board('rollers',[(f,n) for n in (4,5,6) for f in (1752,1762,1769,1778)],lambda c,p:gift.frame(c,p[0],p[1],269),4,437)
   board('almost',[(q,n) for n in (2,4) for q in (.14,.32,.46,.78)],ident.test,4,386)
  elif op=='opening':
   import overture
   board('launch', [0,27,42,53,70,102,128,141,157,172,184,218],overture.frame,3,471)
   board('take', [224,235,241,247,273,322,339,361,414,430,449,508],overture.frame,3,471)
   board('tone',[(f,n) for n in (0,1) for f in (230,238,244)],lambda c,p:overture.frame(c,*p),3,451)
  elif op=='forms':
   poses('registers',[532,564,636,646,670,712,741,766,791,817,865,888],'relationship',3,476)
   poses('registers',[927,956,969,980,998,1037,1059,1084,1103,1116,1150,1180],'response',3,476)
  elif op=='impress':
   import agreement
   board('impression',[(f,n) for n in (0,1,2) for f in (1279,1286,1299,1310)],lambda c,p:agreement.frame(c,*p),4,452)
   poses('agreement',[1196,1204,1212,1228,1247,1329,1378,1402,1430],'verb',3,468)
   s,c=canvas(1920);agreement.frame(c,1297,1);save(s,'review/pressure1.png')
   s,c=canvas(1920);agreement.frame(c,1297,0);save(s,'review/pressure0.png')
  elif op=='weave':
   import agreement
   board('inks',[(f,n) for n in (3,4,5,6) for f in (1279,1286,1293,1299)],lambda c,p:agreement.frame(c,*p),4,437)
   for n in (3,5,6):
    s,c=canvas(1280);agreement.frame(c,1291,n);save(s,'review/ink'+str(n)+'.png')
  elif op=='orbit':
   import agreement
   board('orbit',[(f,n) for n in (7,8,9) for f in (1283,1290,1294,1299)],lambda c,p:agreement.frame(c,*p),4,437)
   for n in (7,8):
    s,c=canvas(1280);agreement.frame(c,1291,n);save(s,'review/turn'+str(n)+'.png')
  elif op=='duet':
   import agreement
   board('duet',[(f,n) for n in (10,11,12) for f in (1283,1290,1294,1299)],lambda c,p:agreement.frame(c,*p),4,437)
   for n in (10,11):
    s,c=canvas(1280);agreement.frame(c,1291,n);save(s,'review/turn'+str(n)+'.png')
  elif op=='preference':
   poses('alternatives',[1434,1450,1468,1485,1527,1572,1585,1612,1625,1662,1689,1697],'preference',3,474)
   poses('alternatives',[1702,1716,1739,1754,1764,1778,1790,1802,1835,1848,1877,1942],'delivery',3,475)
   import alternatives as alt
   s,c=canvas(1280);alt.frame(c,1691);save(s,'review/transfer.png')
  elif op=='menus':
   import controls as ui
   board('menu-steps',[(1,697,0),(1,710,1),(2,1054,0),(2,1038,1),(3,780,0),(4,1668,0)],ui.compare,2,668)
  elif op=='callback':
   import callback as b
   poses('callback',[1964,1975,1982,1988,1993,1997,2002,2007,2032],'relay',3,468)
   board('fold',[(f,n) for n in (0,1) for f in (2076,2089,2106,2118,2127,2140,2149,2161)],lambda c,p:b.frame(c,*p),4,426)
   poses('callback',[2207,2225,2231,2237,2241,2246,2251,2257,2266],'paired',3,468)
  elif op=='hybrid':
   import callback as b
   poses('callback',[1972,1978,1983,1989,1994,1998,2003,2007,2011],'chain',3,468)
   board('turn',[(f,n) for n in (0,3) for f in (2087,2096,2103,2111,2118,2125,2134,2148)],lambda c,p:b.frame(c,*p),4,412)
   poses('callback',[2223,2232,2238,2245,2250,2253],'which',3,462)
   poses('alternatives',[1440,1445,1450,1456,1466,1468],'join',3,453)
  elif op=='last':
   import decision as d
   poses('decision',[2271,2304,2314,2325,2335,2345,2359,2430,2469,2481,2492,2498,2504,2513,2521],'decision',3,456)
   board('land',[(f,n) for n in (0,1,2,3) for f in (2535,2541,2545,2549,2557,2578)],lambda c,p:d.frame(c,*p),3,419)
  elif op=='answer':
   import decision as d
   poses('decision',[2331,2368,2425,2467,2481,2486,2489,2492,2495,2498,2503,2512],'fuse',3,458)
   poses('decision',[2520,2541,2544,2547,2553,2558,2559,2566,2589],'imprint',3,452)
  elif op=='lead':
   import front as d
   board('leading',[(f,n) for n in (0,1) for f in (18,29,39,46,52,58,63,70)],lambda c,p:d.frame(c,*p),4,414)
   board('transfer-you',[(f,n) for n in (0,1) for f in (122,129,135,140,147,153,161,171)],lambda c,p:d.frame(c,*p),4,412)
   board('tide',[(f,n) for n in (0,1) for f in (216,221,224,227,231,236,241,247)],lambda c,p:d.frame(c,*p),4,412)
  elif op=='language':
   import tongue as d
   poses('tongue',[299,309,318,324,331,338,344,351,358],'branch',3,441)
   board('tongue',[(f,n) for n in (0,1,2) for f in (409,415,421,427)],lambda c,p:d.frame(c,*p),4,412)
   poses('tongue',[400,405,411,417,424,426,428,435,449],'sentence',3,441)
  elif op=='way':
   import preferences as d, tongue as k
   board('edit-turn',[(f,n) for n in (0,1,2) for f in (624,631,636,643)],lambda c,p:d.frame(c,*p),4,412)
   poses('preferences',[933,944,952,960,966,973,978,982,991,1005,1048,1065],'informal',3,441)
   poses('preferences',[1071,1076,1082,1089,1095,1110],'respond',3,455)
   board('underpass',[409,413,416,420,426,428],lambda c,p:k.frame(c,p,3),3,447)
  elif op=='common':
   import ident
   board('shared',[(q,n) for n in (1,2,3) for q in (.18,.44,.68,.91)],ident.test,4,405)
  else:
   module,ns,name,*args=op.split(':')
   poses(module,list(map(float,ns.split(','))),name,*map(int,args))
if __name__=='__main__':boards()
