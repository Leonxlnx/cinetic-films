"""Parametric elevation drawing. All y values are metres above the same zero.

The tower is shown from a principal face. Trusses and railwork are an
illustration. The top of the antenna, and only that tip, is 330 m.
"""
from paper import *
from collections import defaultdict
NIGHT=0x20363c; SLATE=0x354c4e; IRON=0x587070; FOIL=0x88958f; SILVER=0x9ca49a
MASON=0xdfddd1
YGRID=(0,7,17,28,40,52,57,62,70,80,90,101,110,115,128,144,162,183,205,225,249,266,276,285)
EDGE=(62.5,59.,53.7,48.1,42.4,37.5,35.8,33.6,30.7,27.7,24.8,21.9,19.5,18.3,15.9,13.4,11.3,9.78,8.52,7.88,7.08,6.6,6.5,6.3)
CORE=(43.,39.4,34.4,29.,23.4,18.6,17.1,15.4,12.9,10.6,8.56,6.55,5.25,4.7,4.17,3.98,3.62,3.35,3.,2.8,2.4,2.,1.9,1.8)
def interp(y,vals):
 for ix,b in enumerate(YGRID[1:]):
  if y<=b:
   a=YGRID[ix];return lerp(vals[ix],vals[ix+1],(y-a)/(b-a))
 return vals[-1]
def edge(y):return interp(y,EDGE)
def core(y):return interp(y,CORE)
@memo(1)
def network():
 rows=[]
 def add(k,d,points,bias=0,tier=None):
  pts=[(round(float(x),3),round(float(y),3)) for x,y in points]
  if tier is None:tier=max(v[1] for v in pts)
  rows.append((k,d,pts,bias,tier))
 def rule(x,y,u,v,col=NIGHT,width=.72,bias=0):add(col,width,[(x,y),(u,v)],bias)
 def block(x,y,w,h,col=NIGHT,bias=0):add(col,0,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],bias)
 # Recessed rear frame of both lower piers.
 for s in (-1,1):
  for j in range(13):
   a,b=YGRID[j:j+2]
   xa=s*(core(a)-4.5);xb=s*(core(b)-4.)
   if a<111:
    rule(xa,a,xb,b,FOIL,1.55,10)
    rule(xa,a,s*edge(b),b,FOIL,.65,19)
    rule(s*edge(a),a,xb,b,SILVER,.72,18)
 # Track rails rise with the curved piers as far as the second platform.
 for s in (-1,1):
  for j in range(len(YGRID)-2):
   a,b=YGRID[j:j+2];xo=edge(a);xu=edge(b);xi=core(a);xn=core(b)
   if a<115:
    add(MASON,0,[(s*xi,a),(s*xo,a),(s*xu,b),(s*xn,b)],4)
   # primary tie braces
   for d in (0.,1.):
    x=lerp(xi,xo,d);u=lerp(xn,xu,d)
    rule(s*x,a,s*u,b,NIGHT,2.28 if a<113 else 1.28,1)
    if a<115:rule(s*(x+(1-2*d)*1.84),a,s*(u+(1-2*d)*1.84),b,SLATE,.68,11)
   if a<115:
    # dark elevator and counterbalance
    for f in (.30,.385,.658):
     rule(s*lerp(xi,xo,f),a,s*lerp(xn,xu,f),b,SLATE,.92,12)
   rule(s*xi,a,s*xo,a,NIGHT,1.0,12)
   rule(s*xi,a,s*xu,b,SLATE,1.28 if a<115 else .96,10)
   rule(s*xo,a,s*xn,b,SLATE,1.21 if a<115 else .88,10)
   if a<115:
    for m in range(2):
     x1=s*lerp(xi,xo,.5*m);x2=s*lerp(xi,xo,.5*m+.5)
     u1=s*lerp(xn,xu,.5*m);u2=s*lerp(xn,xu,.5*m+.5)
     rule(x1,a,u2,b,IRON,.52,16)
     rule(x2,a,u1,b,IRON,.55,16)
    for m in [0,.5,1.]:
     x=s*lerp(xi,xo,m);block(x-.9,a-.76,1.8,1.52,NIGHT,22)
  # limestone seats and dark pier shoes
  a=s*51.5
  block(a-11.2,0,22.4,4.7,SLATE,1)
  block(a-10.1,.9,20.2,3.6,FOIL,7)
  block(a-9.3,3.4,18.6,2.,NIGHT,5)
  rule(a-8,1.9,a+8,1.9,MASON,.55,10)
  # two curved, closely paired members defining the great arch
  prev=None
  for i in range(29):
   u=i/28
   theta=u*1.10
   x=s*46.5*math.sin(theta);y=10.+34.5*math.cos(theta)
   inner=x*.999, y-2.
   outer=x, y+1.9
   if prev is not None:
    io,oo=prev
    add(NIGHT,1.05,[io,inner],9)
    add(SLATE,1.0,[oo,outer],9)
    add(IRON,.62,[io,outer] if i%2 else [oo,inner],13)
    if i%2==0 and 1<=i<=23:
     hi=51 if abs(x)<=28 else 47-.45*(abs(x)-28)
     if hi>y+1.9:rule(x,y+1.9,x,hi,IRON,.67,17)
   prev=inner,outer
  for y in [46,49,66,79,91,103]:
   x=core(y)*s
   if y<50:rule(x,y,s*.7,y,SLATE,.6,13)
   else:rule(x,y,x*.72,y,IRON,1.,9)
 # Thin diagonal system between paired legs after they meet.
 for i in range(13,len(YGRID)-2):
  a,b=YGRID[i:i+2]
  x=edge(a);u=edge(b)
  rule(-x,a,x,a,NIGHT,1.15,8)
  for s in [-1,1]:
   rule(s*x,a,-s*u,b,SLATE,.97,9)
   rule(.6*s*x,a,-.6*s*u,b,IRON,.6,14)
   rule(s*2.35,a,s*2.35,b,SLATE,.85,10)
  for k in range(1,4):
   p=k/4;z=lerp(a,b,p);v=lerp(x,u,p)
   rule(-v,z,v,z,IRON,.55,14)
   if k==2:rule(-v,z+.92,v,z+.92,SLATE,.53,14)
 # shop floors, dark under-deck lattice and overlooks
 def platform(y,r,d,n):
  block(-r,y-d,r*2,d,NIGHT,7)
  block(-r+.82,y-d+.76,r*2-1.64,d-1.42,IRON,11)
  for j in range(n):
   x=lerp(-r+.4,r-.4,j/n);w=(r*2-.8)/n
   rule(x,y-d,x+w,y,NIGHT,.62,14);rule(x,y,x+w,y-d,NIGHT,.62,14)
  block(-r-.72,y-.84,r*2+1.44,.95,NIGHT,3)
  block(-r+1.3,y,r*2-2.6,1.58,MASON,12)
  for j in range(n+1):
   x=lerp(-r+1.3,r-1.3,j/n)
   rule(x,y,x,y+1.7,NIGHT,.48,18)
  rule(-r+1.,y+1.7,r-1.,y+1.7,NIGHT,.62,12)
  block(-r+.9,y-d-1.43,r*2-1.8,1.53,SLATE,5)
 platform(57.6,36.8,4.7,21)
 platform(115.7,20.7,3.16,16)
 platform(276.1,9.6,3.46,10)
 for s in [-1,1]:
  block(s*15.1-9.4,59.2,18.8,4.31,SLATE,12)
  rule(s*15.1-9.4,61,s*15.1+9.4,61,MASON,.72,15)
  block(s*8-5.67,117.6,11.34,2.5,SLATE,14)
  rule(s*8-5.5,118.85,s*8+5.5,118.85,MASON,.54,17)
  rule(s*6.2,277,s*5.7,284,NIGHT,1.3,6)
  rule(s*5.7,284,s*2.2,290,NIGHT,1.48,6)
  rule(s*.9,283,s*.9,325,NIGHT,.81,4)
  for yy in (289.,293.,298.,303.,308.,312.,317.):
   rule(s*.85,yy,s*2.82,yy,NIGHT,.7,12)
   rule(s*2.71,yy-1,s*2.71,yy+1,SLATE,.67,13)
 block(-7.23,280,14.46,3.35,NIGHT,7);block(-7.91,283.1,15.82,.85,SLATE,8)
 block(-4.2,285,8.4,1.35,SLATE,13)
 block(-1.7,290,3.4,10.3,SLATE,7)
 block(-1.42,300,2.84,18.7,NIGHT,8)
 block(-.96,318.7,1.92,5.3,IRON,3)
 block(-.56,324,1.12,6.,NIGHT,0)
 return rows
@memo(1)
def ironplate():
 groups=defaultdict(sk.Path)
 for col,d,pts,bias,level in network():
  p=groups[(col,d,bias)]
  p.moveTo(*pts[0])
  for a in pts[1:]:p.lineTo(*a)
  if not d:p.close()
 return groups
def tower(c,x,base,pxpermetre,growth=1,opacity=1,etch=0):
 # Trusses start after the posts and before the railings.
 if growth<=0:return
 c.save();c.translate(x,base);c.scale(pxpermetre,-pxpermetre)
 for (col,d,bias),path in ironplate().items():
  c.save()
  h=360*growth-bias
  if growth<1:clip(c,-85,-5,170,h+5)
  if h>0:
   p=ink(lerpk(col,0x293d3d,etch),opacity,d)
   p.setStrokeCap(sk.Paint.kButt_Cap)
   c.drawPath(path,p)
  c.restore()
 c.restore()
def export_geometry():
 return [[f'#{k:06x}',d,pts,b] for k,d,pts,b,_ in network()]
if __name__=='__main__':
 guard.budget(R,10)
 s,c,im=canvas(k=PAPER)
 for x,k in [(420,2.35),(902,1.87),(1340,1.32),(1610,.88)]:
  tower(c,x,932,k)
 line(c,185,932,1740,932,0x3a3931,1.41)
 print(len(network()),store('iron.jpg',im,97))


