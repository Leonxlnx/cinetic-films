"""Arrival fields, hand-stamped directional bristles and kinetic glyphs."""
from skipper import *
from dataclasses import dataclass
from nibsail import SALMON,SPRAY,CARBON,SALT,WARM,BRICK,TURQUOISE,textink,copy,mark,brand,nibparts,DRAFTS,geometry
RICE=0xfff3db
SUNSET=0xff5838
WIND=0x087a7e
@dataclass(frozen=True)
class Gesture:
 a:float
 b:float
 d:str
 radii:tuple
 ratio:float=.71
 fuzz:float=1.
 ink:float=1.1
 power:float=1.38
 def __post_init__(self):
  assert len(self.radii)>=1 and self.b>self.a
 def progress(self,f):
  return move(f,self.a,self.b,self.power)
 def time(self,p):
  return mix(self.a,self.b,move(p,p=1/self.power))
 def size(self,p):
  n=len(self.radii)-1
  i=min(n,int(p*n))
  return mix(self.radii[i],self.radii[min(i+1,n)],p*n-i)
 def point(self,f,pose=ID):
  m=sk.PathMeasure(pose.map(self.d),False,3)
  p=self.progress(f)
  pos,tan=m.getPosTan(p*m.getLength())
  return pos.x(),pos.y(),math.degrees(math.atan2(tan.y(),tan.x())),self.size(p)*pose.s
 def impressions(self,p,k,dx,dy):
  m=sk.PathMeasure(p.map(self.d),False,4)
  length=m.getLength()
  samples=[]
  i=0
  while i<length:
   t=i/length
   r=self.size(t)*p.s
   u,h=m.getPosTan(i)
   samples.append((u.x()*k-dx,u.y()*k-dy,h.x(),h.y(),r*k*self.ratio,r*k,self.time(t),self.ink,self.fuzz))
   i+=max(.57,min(19.2,r*.137*self.ratio))
  return samples
 def pen(self,c,f,col,p=ID,a=1,s=.65):
  if self.a-4<f<self.b+7:
   x,y,t,r=self.point(f,p)
   reveal=ease(f,self.a-4,self.a+2)*ease(f,self.b+7,self.b-1)
   from editor import stylus
   stylus(c,x,y,18+r*s,col,a*reveal,math.sin(pi*self.progress(f)),t)
def G(a,b,d,r,ratio=.71,fuzz=1.1,ink=1.15,p=1.38):
 return Gesture(a,b,d,(r,) if type(r) in (float,int) else tuple(r),ratio,fuzz,ink,p)
@lru_cache(maxsize=32)
def wash(width,strokes,pose=ID,seed=985,box=None,complete=False):
 k=width/1920
 x0,y0,r,b=0,0,width,round(width*9/16)
 if box:
  x0=max(x0,math.floor(box[0]*k));y0=max(y0,math.floor(box[1]*k))
  r=min(r,math.ceil(box[2]*k));b=min(b,math.ceil(box[3]*k))
 fld=Field.blank(r-x0,b-y0,x0,y0)
 for j,v in enumerate(strokes):
  fld.stamp(v.impressions(pose,k,x0,y0),seed+j*5931)
 if complete:
  wet=(fld.values>=strokes[-1].b+1).astype('uint8')
  if wet.any():
   distance=cv.distanceTransform(wet,cv.DIST_L2,3)
   tend=strokes[-1].b
   fld.values[wet!=0]=tend-2.6+3.3*(1-np.exp(-distance[wet!=0]/(15*k)))
 return fld
def impress(frame,img,pose,f,strokes,penpose=None,alpha=1,soft=.85,dye=.19,edge=2.84,ends=True,box=None,level=None):
 if f<strokes[0].a-2 or alpha<.001:return
 if ends and f>=strokes[-1].b+2:
  frame.draw(img,pose,alpha,level)
  return
 fld=wash(frame.w,strokes,penpose or pose,box=box,complete=ends)
 frame.reveal(img,fld,f,pose,soft=soft,band=edge,density=dye,alpha=alpha,level=level)
def cleanplate(frame,amount=1):
 if amount>=.999:frame.clear(RICE)
 elif amount>0:box(frame.c,0,0,1920,1080,0,RICE,amount)
def jittered(width,height,seed=123,d=1):
 g=np.random.default_rng(seed)
 def sample(px):
  return cv.resize(g.standard_normal((max(2,round(height/px)),max(2,round(width/px))),np.float32),(width,height),interpolation=cv.INTER_CUBIC)
 return (sample(14*d)*.52+sample(5.1*d)*.32+sample(1.7*d)*.21+sample(.7*d)*.24)
def sweep(width,key):
 return wavefield(width,key)
@lru_cache(maxsize=8)
def wavefield(width,key):
 k=width/1920
 h=round(width*9/16)
 x=(np.arange(width,dtype='f')[None,:]+.5)/k
 y=(np.arange(h,dtype='f')[:,None]+.5)/k
 grit=jittered(width,h,321,k)
 if key=='breeze':
  t=16-(x-232)/105+(y-710)/590+1.5*np.sin(y*.019+x*.003)+.91*grit
 elif key=='sky':
  t=(y-452)/59+(x-197)/165+1.82*np.sin(x*.006+y*.002)+.8*grit
 elif key=='water':
  t=(978-y)/27+(x-1497)/-94+1.38*np.sin(.004*x+.009*y)+grit*.85
 elif key=='dawn':
  t=(np.hypot((x-730)*.91,(y-485)*1.25)-187)/48+1.42*np.sin(.012*x+.001*y)+grit*.46
 elif key=='dusk':
  t=np.hypot((x-1134)*1.03,(y-650)*1.48)/76+1.6*np.cos((y-x)*.01)+grit*.55
 elif key=='stern':
  t=(x-350)/35+1.08*np.sin(y/87)+.28*grit
 elif key=='negative':
  t=17-np.hypot(x-962,y-453)/53+.45*grit
 else:raise KeyError(key)
 return Field(np.ascontiguousarray(t,np.float32))
def rising(f,t,w):
 return math.sin(math.pi*sat((f-t)/w))
def strike(f,a,b,g=.076):
 if f>=b:return 1.
 t=phase(f,a,b)
 return 1-((1-t)**3)*math.cos(t*pi*(1.4+g))
def arc(p,m,t):
 q=sk.Path()
 z=m.getLength()
 m.getSegment(0,z*sat(t),q,True)
 return q
def tracecurve(c,p,f,a,b,col=INK,w=2,alpha=1,power=1.24):
 if f<a or alpha<.001:return
 if f>=b:return pen(c,p,col,w,alpha)
 m=sk.PathMeasure(aspath(p),False,4)
 q=arc(p,m,move(f,a,b,power))
 pen(c,q,col,w,alpha)
def burst(c,f,start,xy,count=13,seed=321,reach=12,theta=28,spread=80,grain=3.1,duration=19,palette=(SALMON,SUNSET,BRICK),gravity=.77,opacity=1):
 """Parabolic, ink-heavy drops. The leading flecks are faster and thinner than the body."""
 if not start-1<f<start+duration*1.52:return
 g=random.Random(seed)
 for j in range(count):
  launch=start+g.uniform(-.45,duration*.18)
  scale=g.uniform(.55,1.3)
  life=duration*scale
  r=grain*(.23+g.random()**2*.84)
  speed=reach*(.34+g.random()*.93)/(r/grain*.48+.68)
  origin=(xy[0]+g.gauss(0,grain*2.7),xy[1]+g.gauss(0,grain*1.7))
  angle=math.radians(theta+g.uniform(-spread,spread))
  color=g.choice(palette)
  vx=speed*cos(angle);vy=speed*sin(angle)
  dt=f-launch
  if 0<dt<life:
   t=dt/life
   drag=.026
   d=(1-math.exp(-drag*dt))/drag
   dx=origin[0]+vx*d;dy=origin[1]+vy*d+gravity*.5*dt*dt
   a=math.degrees(math.atan2(vy+gravity*dt,vx))
   extent=1+math.hypot(vx,vy+gravity*dt)*.064
   with saved(c,dx,dy,1,a):
    oval(c,0,0,r*extent,r, color,opacity*ease(t,.999,.58))
def tail_fibers(c):
 """An actual dry brush cross section along the underside of the nib."""
 r=random.Random(286)
 t=np.linspace(0,1,151)
 top=np.array([segment((-48,30),(-13,30),(12,11),(47,20),u) for u in t])
 bottom=np.array([segment((-48,30),(10,54),(18,22),(47,20),u) for u in t])
 x=np.linspace(-48,47,387)
 a,b=[np.interp(x,ps[:,0],ps[:,1]) for ps in [top,bottom]]
 fill(c,DRAFTS[5][1],gradient((-43,32,28,21),[0xe62620,0xfa4925,0xff5421,0xe03021,0xff6a28]))
 for i in range(1103):
  z=r.uniform(-.065,1.12)
  t0=r.randint(-50,365);t1=min(386,t0+r.randint(12,289))
  if t1<=1:continue
  t0=max(0,t0)
  rr=r.uniform(.01,.12) if z<0 or z>1 else .018+r.random()**3*.25
  ink=r.choice((0x8e1331,0xb70b2b,0xff8543,0xffb03f,0xe41526,0xffeb9a,0xff4821,0xff3819))
  if z<0 or z>1:ink=r.choice([RED,RED,0xff9f40,VERMILION])
  val=a+z*(b-a)
  y=val+r.uniform(.02,.21)*np.sin(x*r.uniform(.09,.76)+r.uniform(0,6.2))
  pen(c,list(zip(x[t0:t1:2],y[t0:t1:2])),ink,rr,r.uniform(.15,.83) if z<.04 or z>.93 else r.uniform(.04,.31))
 for j in range(1244):
  i=r.randint(0,len(x)-1)
  n=r.choice((0,1))
  y=a[i] if n==0 else b[i]
  v=r.random()
  y+=(-1 if n==0 else 1)*v*v*r.uniform(1,5)
  radius=.011+r.random()**4*.08
  oval(c,x[i],y,radius,radius*r.uniform(.48,1.7),r.choice((RED,RED,BRICK,0xff8822)),r.uniform(.22,.96))
def fuller(c):
 body='M-42 23Q-12 -1 -13 -43Q-11 -46 -6 -45Q28 -26 43 12C14 6 -10 18 -42 23Z'
 r=random.Random(881)
 fill(c,body,gradient((-21,-14,31,9),[0xff8e21,0xff421e,0xe92020,0xb01a32]))
 with saved(c,clip=body):
  fill(c,'-20 -48Q-12 -8 12 27L-8 38Q-23 -16 -20 -48Z',0xff7a19,.34)
  fill(c,'-6 -44Q13 -15 21 21L15 25Q9 -13 -6 -44Z',0xff7c28,.34)
  fill(c,'-55 16Q-15 12 0 6L46 3L60 23L-50 37Z',0xb81630,.31)
  fill(c,'M-45 24Q-17 1 -12 -32Q-12 5 -34 22Z',0xffbd3d,.82)
  strokes(c,34,(-45,-48,32,28),414,0xffad27,(.27,1),44,.81,.31)
  strokes(c,35,(-18,-31,31,33),716,0xb11c23,(.45,1),30,.49,.32)
  strokes(c,38,(-46,7,31,27),233,0x851237,(1,-.12),22,.57,.49)
  pen(c,body,0xff8247,.41,.8)
  for i in range(142):
   x=r.uniform(-35,28);y=r.uniform(-44,28);w=r.random()**2
   pen(c,[(x,y),(x+r.uniform(.25,1.18),y+1.2+w*3.4)],r.choice((0xffcd6f,RED,0xb31c37)),r.uniform(.04,.19),r.uniform(.27,.64))
  dust(c,54,-8,17,13,9,1250,CREAM,.16,.74)
  dust(c,58,-16,-36,12,10,530,0xb7192f,.19,.68)
 pen(c,'M-42 23Q-12 -1 -13 -43',0xff5426,.25,.84)
 pen(c,'M-42 23Q-12 -1 -13 -43',0xe3291e,.14)
PLATES.update({
 'dry':(tail_fibers,(-53,9,53,48),34.8,.091,1.34,927),
 'full':(fuller,(-50,-50,53,30),13,.096,1.25,934),
})
if __name__=='__main__':
 for k in ['dry','full']:bake(k)

