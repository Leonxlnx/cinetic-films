"""Very short contact reactions along the engraved zero and selected level."""
from paper import *

@memo(1)
def marks():
 rng=np.random.default_rng(8156)
 x=np.linspace(0,1,94)
 strokes=[]
 for j in range(7):
  y=(j-3)*.65+np.cos(8*x+j)*.31+rng.normal(0,.39,len(x))
  y*=np.sin(pi*x)**.61
  strokes.append((x,y))
 parts=[]
 for i in range(91):
  parts.append((rng.random(),rng.uniform(.5,2.1),rng.uniform(1,5),rng.uniform(-1,1),rng.random()))
 return strokes,parts
def rake(c,f,start,x0,x1,y,ink1=INK,ink2=LAVA,duration=44,amount=1):
 t=progress(f,start,start+duration)
 if t<=0 or t>=1 or amount<=0:return
 width=x1-x0
 front=lerp(x0,x1,soft(t))
 strength=math.sin(t*pi)**.69*amount
 length=width*(.097+.169*math.sin(t*pi))
 paths,parts=marks()
 for i,(u,v) in enumerate(paths):
  x=front-length*u
  d=1.27 if i in (0,3,6) else .83
  pts=[(float(a),float(y+b*strength)) for a,b in zip(x,v)]
  poly(c,pts,ink1 if i!=4 else ink2,d,(.74 if i==3 else .57)*strength)
 for i,(delay,size,len1,drift,hot) in enumerate(parts):
  s=2.05*(t-.74*delay)
  if s<0 or s>=1:continue
  born=lerp(x0,x1,soft(.74*delay))
  x=born+(drift*.75+.42)*length*s*.4
  y1=y-4*s*(1-s)*(3.+24*hot**1.67)
  dx=drift*len1
  dy=(1.-2*s)*3
  line(c,x,y1,x-dx,y1+dy,ink1 if hot<.62 else ink2,size,strength*(1-s))
def marker(c,f,start,x,y,dest=960,ground=750):
 # The handle conducts a brief impulse from the chosen bar to the datum.
 if f<=start or f>start+45:return
 def p(frame):
  q=step(frame,start,start+41,soft)
  return arc(q,(x,y),(.55*x+.45*dest,ground-81),(dest,ground-14))
 px,py=p(f);qx,qy=p(f-.52)
 w=step(f,start,start+11)-step(f,start+31,start+43)
 line(c,qx,qy,px,py,LAVA,8.35,w)
def press_pass(c,f,base=750):
 if 963<=f<=1010:
  rake(c,f,963,709,1337,base,duration=47,amount=.65)
 for i,k,height in [(12,1074,326),(31,1274,479)]:
  if k<=f<k+110:
   x=331+36*i
   marker(c,f,k,x,943-height*.179,960,base)
   dist=243 if i==12 else 380
   rake(c,f,k+11,957,960-dist,base,duration=56)
   rake(c,f,k+14,962,960+dist,base,duration=49)
   rake(c,f,k+45,1039,1181,base-height*1.145,duration=36,amount=.75)


