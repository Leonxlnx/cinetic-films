"""Small numeric tests for paw contacts, planted steps and ballistic launch."""
from puppetry import *
from collections import defaultdict
def centers(fn,frame,d):
 b=fn(frame)
 return [sole.x+d for f,n,r,sole in b.legs()]
def report(name,fn,n=200,travel=1):
 states=defaultdict(list)
 last=None
 stat=[]
 ys=[]
 disps=[]
 for i in range(n+1):
  t=i/n
  body=fn(t)
  positions=[]
  for fore,near,root,sole in body.legs():
   j=joint(root,sole,fore,near)
   k='f' if fore else 'h'
   k+='n' if near else 'd'
   states[k].append((j.extension,i,round(root.x),round(root.y),round(sole.x),round(sole.y),round(sole.roll)))
   positions.append((sole.x+t*travel,sole.y))
   if last and sole.y==0 and last[len(positions)-1][1]==0:
    stat.append(abs(last[len(positions)-1][0]-positions[-1][0]))
   ys.extend([j.wrist[1]+13,j.elbow[1]+17])
   if last:
    disps.append(hypot(*vec(last[len(positions)-1],positions[-1])))
  last=positions
 print(name)
 print(f'  max extension {max(m[0]for a in states.values()for m in a):.4f}  planted error {max(stat,default=0):.6f}  highest crossed ground {max(ys):.1f}  max travel {max(disps):.1f}/{n}')
 for k,a in states.items():
  m=max(a)
  if m[0]>1.005:
   print(' ',k,m)
def tests():
 report('trot',lambda x:race(366,x,False),n=220,travel=283)
 report('gallop',lambda x:race(366,x,True),n=260,travel=650)
 report('hurdle',lambda x:hurdle(366,x*1470-330,218,810),n=330,travel=1470)
 for d in (48,135,257,386,594,-295,958):
  report(f'steps {d}',lambda t:Body(reflow_root(d,t,False),reflow_root(d,t,True).move(366)),200,0)
if __name__=='__main__':tests()
