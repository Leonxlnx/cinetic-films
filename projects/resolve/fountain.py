"""A moving two-colour field print of a basaltic lava fountain.

This vertical axis is in metres. Only the maximum jet height is quantitative.
The silhouettes, grains and horizontal spread are a diagram, not a reconstruction.
"""
from paper import *
from iron import tower
from collections import defaultdict
FIRE=(0x9d321f,0xb03c26,0xdb4b25,0xed6830,0xf08840,0xffb358,0xffd697,0xd55937)
COPPER=(0x6d2d22,0x9e3f27,0xc65230,0xdb6942,0xe6885c,0xefa475,0xf5c591,0xc46040)
def nw_path(xs,ys,closed=True):
 p=sk.Path()
 p.addPoly(pack(xs,ys),closed)
 return p
def pack(xs,ys,closed=True):
 return [(float(a),float(b)) for a,b in zip(xs,ys)]
@memo(128)
def rough(seed,n=211):
 rng=np.random.default_rng(seed)
 return rng.standard_normal(n)
def fracture(t,n,seed):
 start=np.floor(t*n).astype(int);r=t*n-start
 src=rough(seed)
 return (1-r)*src[start%len(src)]+r*src[(start+1)%len(src)]
def basalt(seed=27):
 # A cut face of basalt with a narrow fissure, no geographical scale implied.
 rng=np.random.default_rng(seed)
 stone=[]
 def poly1(xs,ys,k,d=0,a=1):
  stone.append((nw_path(xs,ys,not d),k,d,a))
 for sign in (-1,1):
  for j in range(3):
   u=np.linspace(0,1,227)
   b=seed+39*sign+300
   length=264-36*j+19*sign
   x=7+(length-7)*u
   hm=(29-4*j)*np.sin(pi*(u+.079))*(1-u)**1.11
   hm+=4*np.sin(u*19+2*sign+j)
   hm+=2.9*fracture(u,14,b+43+j)+1.4*fracture(u,68,b+41+j)+.62*fracture(u,209,b+4)
   hm=(hm+12*(1-u)-3*j)*np.minimum(1,(1-u)*7)
   hm=np.maximum(hm,0)
   poly1(np.r_[x*sign,x[-1]*sign,x[0]*sign],np.r_[hm,0,0],[0xc5c2b5,0x68706b,0x324042][j])
  for i in range(85):
   center=rng.uniform(8,203);w=rng.uniform(.36,2)
   high=rng.uniform(0,1)*18*(1-center/215)**1.8
   dy=rng.uniform(.5,4.7);dx=rng.uniform(.2,5.4)
   poly1([sign*center,sign*(center+dx)],[high,high+dy],0x293736 if i%2 else 0xd5c4ad,w,.58)
  x=sign*np.linspace(0,185,220)
  u=np.abs(x)/185
  height=(14+3*fracture(u,20,b+3)+1.4*fracture(u,85,b+73)+1.2*fracture(u,177,b+15))*(1-u)**1.75
  height*=np.clip((np.abs(x)-2.15)/8.,0,1)
  poly1(np.r_[x,x[-1],0],np.r_[height,0,0],0x19292c)
  for n in range(3):
   t=np.linspace(0,1,47)
   x=sign*(4+t*(72+n*26))
   y=(1-t)*(10-3*n+fracture(t,9,b+n)+.31*fracture(t,41,b+n+7))
   poly1(x,y,0xd85527,1.3-.28*n,.95)
 return stone
@memo(2)
def terrain(seed=27):return basalt(seed)
def ledge(c,x,y,unit,show=1,a=1,seed=27):
 c.save()
 c.translate(x,y);c.scale(unit,-unit)
 if show<1:
  # Fronts travel in opposite directions from the fissure. The forward
  # edges are low and irregular, without any vertical crop through the rock.
  left=318*show
  right=335*pow(show,.94)
  t=np.linspace(-left,right,97)
  reach=np.maximum(0,np.minimum(t+left,right-t))
  h=np.minimum(62,reach*.592+np.minimum(1,reach/7)*(1.6*np.sin(t*.19)+2.1*np.cos(t*.32)))
  pp=nw_path(np.r_[t,right,-left],np.r_[np.maximum(0,h),-2,-2])
  c.clipPath(pp,True)
 for p,k,d,b in terrain(seed):c.drawPath(p,ink(k,b*a,d))
 c.restore()
@memo(2)
def scatter(seed=1649):
 # Some spatter is nearly vertical. A little reaches the outer fan.
 rng=np.random.default_rng(seed);n=3985
 pale=rng.uniform(0,1,n)
 angle=rng.normal(.033,.13,n)
 born=rng.uniform(0,1,n)
 phase=rng.uniform(0,2*pi,n)
 peak=rng.random(n)**.296
 peak=np.maximum(.12,peak-.73*np.maximum(0,np.abs(angle)-.106))
 width=np.clip(rng.lognormal(-.103,.62,n),.34,3.8)
 start=rng.normal(0,.026,n)
 drag=rng.uniform(.02,.12,n)
 return (angle,born,phase,peak,width,start,drag,pale)
def spray(phase,seed=1649):
 angle,born,swing,peak,width,start,drag,tone=scatter(seed)
 # A compressed illustration clock. Trajectory shape is analytic at any frame.
 age=(born+phase/(4.7*np.sqrt(peak)))%1.
 y=4*age*(1-age)*peak
 u=age*2
 x=start+(angle*.65)*u+(.024-drag*.51)*u*u
 x+=.003*np.cos(swing+age*7)
 # Opposite arcs carried by the same wind.
 dy=(1-2*age)*np.sqrt(peak)
 dx=angle*.84+(.024-drag*.51)*u*2
 return x,y,dx,dy,width,tone,age
def spatter(c,h,w,time,palette,opacity=1,seed=1649):
 x,y,vx,vy,scale,tone,age=spray(time,seed)
 # Additional spatter breaks up the crest where finer fragments separate.
 sizes=np.maximum(.47,np.minimum(4.7,scale*(w/330)**.43))
 xx=x*w
 yy=y*h
 stretch=np.minimum(14,scale*(.012*h+2))
 dx=-stretch*vx
 dy=-stretch*vy
 col=np.floor(np.interp(tone,[0,.08,.28,.66,1],[0.2,1.2,2.2,3.2,5.8])).astype(int)
 col[(age>.83)&(tone<.5)]=0
 keep=(y>.012)&(np.abs(xx)<229)&((np.abs(xx)>9)|(y>.63))
 group=4*col+np.where(sizes<.95,0,np.where(sizes<1.6,1,np.where(sizes<2.8,2,3)))
 for k in range(24):
  idx=np.nonzero(keep&(group==k))[0]
  if not idx.size:continue
  pp=np.empty((2*len(idx),2),np.float32)
  pp[::2,0]=xx[idx];pp[::2,1]=yy[idx]
  pp[1::2,0]=(xx+dx)[idx];pp[1::2,1]=(yy+dy)[idx]
  width=("%.2f"%([.74,1.19,2.03,3.48][k%4]*1.07))
  q=ink(palette[k//4],opacity*(.74 if k%4==0 else .95),float(width))
  c.drawPoints(sk.Canvas.kLines_PointMode,list(zip(pp[:,0].tolist(),pp[:,1].tolist())),q)
def stream(t,level,v,time,seed):
 # Inked boundaries. The finest turbulence travels upward through each jet.
 u=t+time*(-.28+.013*level)
 b=seed+level*37
 core=.018*np.sin(3*t-.6)-.043*t**2+.009*np.sin(12*t-1.6*time)
 wave=fracture(u,5,b+9)*.009+fracture(u,20,b+10)*.0042
 jitter=.008*fracture(u,32,b+v)+.005*fracture(u,57,b+v+35)+.003*fracture(u,107,b+v+91)
 thick=.023+.048*np.sin(t*pi*.77)+.013*np.sin(t*21+time*1.3+b)
 falloff=np.clip((1.-t)*3.9,0,1)**.84
 return core+wave+v*falloff*(thick+jitter)*(.94-level*.121)+jitter*.53
def cap_body(c,h,w,time,palette,opacity,seed):
 # HVO's measurement ends at the continuous opaque body, excluding detached
 # spatter. A continuous opaque upper jet reaches the datum in the artwork.
 for j in range(3):
  limit=[1.,.992,.957][j]
  t=np.linspace(.335,limit,126)
  phase=t-time*.232
  center=(.005+.031*np.sin(3*t+1.3*time))*t
  channel=fracture(phase,12,seed+21)*.005+fracture(phase,51,seed+92)*.0042
  spread=fracture(phase,51,seed+11*j)*.006+fracture(phase,97,seed+12*j)*.003
  u=np.clip((t-.335)/.191,0,1)
  end=np.clip((limit-t)*9.1,0,1)**.71
  axis=center+channel*end
  half=(.035-j*.0081+np.cos(21.3*t-2.45*time+j)*.005+spread)*end*u+.002
  half=np.maximum(.002,half)
  xx=np.r_[axis+half,(axis-half)[::-1]]*w
  yy=np.r_[t,t[::-1]]*h
  c.drawPath(nw_path(xx,yy),ink(palette[(1,2,3)[j]],opacity))
def fire(c,x,base,h=479,unit=1.27,time=1,opacity=1,palette=FIRE,seed=128,detail=1):
 if h<.05:return
 # Width is illustrative, the crest is exactly h metres above the datum.
 w=479*(h/479)**.79
 c.save();c.translate(x,base);c.scale(unit,-unit)
 clip(c,-302,0,604,h)
 cap_body(c,h,w,time,palette,opacity,seed+683)
 for j in range(6):
  frac=(.79,.723,.772,.675,.578,.435)[j]+.039*np.sin(1.7*time+j)
  t=np.linspace(0,1,141)
  core1=stream(t,j,1,time,seed)*w
  core2=stream(t,j,-1,time,seed)*w
  ht=t*h*frac
  p=nw_path(np.r_[core1,core2[::-1]],np.r_[ht,ht[::-1]])
  c.drawPath(p,ink(palette[j],opacity*(1. if j==0 else .97)))
 if detail:
  # Narrow channels follow varying vertical impulses within the moving layer.
  for j in range(34):
   phase=seed+9*j
   ci=[0,3,4,1,3,4,5,4][j%8]
   st=.012+.38*(.5+.5*math.sin(j*1.81+1.23*time))
   reach=.19+.42*(.5+.5*math.sin(phase*.37))
   top=min(.795,st+reach)
   t=np.linspace(st,top,29)
   u=t-.21*time
   flow=.017*np.sin(3*t-.6)-.033*t**2+.011*np.sin(12*t-1.6*time)
   a=.053*math.sin(j*2.15+.72*time)*lerp(.55,1.28,min(1,h/325))
   div=.0055*fracture(u,33,phase)+.003*fracture(u,83,phase+1)
   v=flow+a+div+.006*np.sin(t*11+time*2+j)
   th=.0055*(.84+.4*cos(j*.25))*np.sin((t-st)/(top-st)*pi)**1.61
   q=nw_path(np.r_[(v+th)*w,(v-th)[::-1]*w],np.r_[t*h,t[::-1]*h])
   c.drawPath(q,ink(palette[ci],opacity*.76))
  crown(c,h,w,time,palette,opacity,seed+912)
  spatter(c,h,w,time,palette,opacity,seed+521)
 c.restore()
@memo(1)
def clasts(seed,n=1656):
 rng=np.random.default_rng(seed)
 lane=rng.uniform(-1,1,n)
 angle=.027+lane*.053+rng.normal(0,.026,n)
 top=np.maximum(.22,1-rng.uniform(0.,.09,n)-lane**2*.205)
 born=rng.uniform(0,1,n)
 radius=rng.uniform(.36,1,n)**1.89
 return lane,angle,born,radius,top,rng.uniform(0,2*pi,n),rng.random(n)
def crown(c,h,w,time,palette,opacity,seed=326):
 lane,angle,born,radius,peak,offset,tone=clasts(seed)
 age=(born+time/(3.91*np.sqrt(peak)))%1.
 y=4*age*(1-age)*peak
 # Keep the upper bound coupled to the measured crest.
 x=(angle-.036*age)*age*2.7+.0105*np.sin(offset+5*y)+.034*np.sin(3*y+time*1.23)
 dd=.009*h*radius*(1.-2*age)
 xx=x*w
 yy=y*(h-.97)
 palette_index=np.floor(np.interp(tone,[0,.15,.4,.78,1],[.05,1.,2.,3.,5.6])).astype(int)
 groups=3*palette_index+np.where(radius<.34,0,np.where(radius<.67,1,2))
 for k in range(18):
  idx=np.nonzero((groups==k)&(y>.06))[0]
  if not len(idx):continue
  pp=np.empty((2*len(idx),2),np.float32)
  pp[::2,0]=xx[idx];pp[::2,1]=yy[idx]
  pp[1::2,0]=(xx-angle*4)[idx];pp[1::2,1]=(yy-dd*3.1)[idx]
  d=(1.61,3.05,5.25)[k%3]*(w/479)**.61
  q=ink(palette[k//3],opacity*(.87 if k%3==0 else .93),d)
  c.drawPoints(sk.Canvas.kLines_PointMode,list(zip(pp[:,0].tolist(),pp[:,1].tolist())),q)
 # An illustrated maximum is kept at the recorded level, no over-height spray.
 cx=(.005+.031*sin(1.3*time+3))*w
 ring(c,cx,h-1.6,1.6,palette[1],opacity)
def concept(c,t=3.45):
 paper(c)
 label(c,'Kīlauea',960,112,62,INK,470,-1.2)
 label(c,'October 17–18, 2025',960,170,28,ASH,440,-.12)
 y=837;s=1.23
 line(c,180,y,1740,y,INK,1.28,.8)
 fire(c,625,y,479,s,t)
 ledge(c,625,y,s)
 tower(c,1295,y,s)
 label(c,'Lava fountain',625,912,38,INK,435,-.34)
 label(c,'Eiffel Tower',1295,912,38,INK,435,-.34)
 label(c,'479 m',374,247,53,BURNT,465,-.66)
 label(c,'330 m',1486,428,53,WATER,465,-.66)
 for i in range(3):line(c,784,y-s*479+i*92,791,y-s*479+i*92,INK,.77)
if __name__=='__main__':
 guard.budget(R,10)
 s,c,im=canvas(k=PAPER);concept(c)
 print(store('hero-concept.jpg',im,98))


