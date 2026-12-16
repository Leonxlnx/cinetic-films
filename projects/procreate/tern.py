"""Windward / an arctic tern.

Separate surfaces for the head and body volume, pointed bill, two wings and tail vanes.
The shoulder, elbow and wrist work in three dimensions. Flight feathers bend behind the
leading edge. Each frame is projected into the film and resolved with depth.
"""
from brine import *
from dataclasses import dataclass
ALABASTER=0xfff8df
BISQUE=0xffe6af
OAT=0xeec691
JADE=0x75b9b3
PEARL=0xc9e7d7
SEAGLASS=0x93d4c8
TAR=0x0b2540
WAKE=0xeef4d4
SHADOW=0x34758a
def coat_tern(c):
 # Cylindrical pigment, flanks symmetric around the crown. Open pearl under the chin.
 box(c,-80,-112,154,224,0,ALABASTER)
 for side in (-1,1):
  with saved(c,sy=side):
   box(c,-79,-.5,147,111,0,gradient((-13,0,-13,95),[0xffefbd,0xfff9df,0xfffae7,0xf2eed7,0xc0dfce],[0,.32,.49,.79,1]))
   fill(c,'-70 0Q-16 0 14 26Q-8 39 -4 57 Q-8 61 -26 74L-79 51Z',0xb7d8c8)
   fill(c,'-65 9Q-41 22 -6 33Q-36 37 -48 60Q-38 38 -65 31Z',0x6ab5b5)
   fill(c,'-57 32Q-35 22 2 47Q-38 42 -37 64Q-26 57 -13 56Q-30 65 -52 94Z',0x92c9be)
   fill(c,'-40 57Q-14 60 15 34Q-3 62 -22 76L-14 74Q-34 91 -51 86Z',0xd6e8d1)
   fill(c,'-58 52Q-33 42 -1 46Q-22 51 -33 62L-27 56L-46 65Z',0xa2d3c3)
   strokes(c,219,(-52,29,-5,83),156,0x569b9f,(-1,.11),22,.53,.42)
   strokes(c,313,(-25,38,38,97),213,0xf9cd8d,(-1,-.38),18,.43,.48)
   dust(c,85,-19,53,18,24,441,0x259ba1,.43,.58)
   pen(c,'M13 57Q-3 56 -17 74',0x83bdad,.83,.94)
   pen(c,'M17 56Q-12 77 -27 83',0xfff8d5,1.3)
   # Red-orange feet fold against the belly in flight.
   fill(c,'-21 82Q-33 79 -36 84L-48 83L-45 87L-40 88Q-37 84 -22 86Z',0xff5726)
   # Charcoal cap with an unbroken rim and a small swept nape.
   cap='M8 -2 Q18 19 14 39Q13 44 14 44L17 39L16 47Q23 42 32 49Q41 55 51 35L54 -2Z'
   fill(c,cap,TAR)
   with saved(c,clip=cap):
    fill(c,'11 10Q33 40 35 65Q26 48 11 46Z',0x0e3c56)
    fill(c,'13 30Q24 35 28 40Q22 38 14 35Z',0x295a6e)
    strokes(c,585,(15,-5,38,38),186,0x317188,(-.8,-1),17,.64,.59)
    strokes(c,269,(16,27,42,51),167,0x041734,(-.7,-1),11,.58,.67)
    pen(c,'M12 22Q18 32 18 42',0xffda83,1.76)
    pen(c,'M17 27Q16 34 19 38',0xe88d4c,.89)
    pen(c,'M25 14Q36 -1 45 12',0x8db3aa,.53)
   # The eye sits on the side of the crown. Polar arc length differs from longitudinal length.
   oval(c,35.6,41.6,2.77,8.52,0xffde98)
   oval(c,35.68,41.23,2.26,7.23,0x061831)
   oval(c,36.16,38.8,.74,2.29,SALT)
   oval(c,34.9,45.21,.42,1.31,0xb6ded0)
   pen(c,'M39 54Q46 42 49 25',0xffc767,.91,.8)
   dust(c,52,27,57,9,16,197,0xd7994f,.22,.52)
def beak_tern(c):
 box(c,37,-110,44,220,0,0xec321d)
 for side in (-1,1):
  with saved(c,sy=side):
   box(c,36,0,42,110,0,gradient((44,-3,44,90),[0xffba24,0xff4b20,0xff2e1d,0xc81922],[0,.35,.72,1]))
   fill(c,'41 0Q48 42 68 27Q52 58 41 35Z',0xff7623)
   fill(c,'42 60Q49 59 64 68L45 80Z',0xa71a2a)
   pen(c,'M40 53Q53 51 70 52',0x831729,4.6)
   pen(c,'M49 32Q53 27 67 34',0xffd351,3.8,.73)
   oval(c,47,38,2.3,4.6,0xb81526)
   strokes(c,64,(45,10,64,76),38,0xc03723,(1,-.14),9,.49,.67)
def remiges(c):
 # Span coordinates along the material. Negative v is the leading edge, positive the trailing feathers.
 silhouette='M-5 -12Q6 -14 27 -9 Q50 -12 64 -19 C82 -28 107 -3 120 28Q116 26 112 22Q111 26 113 31Q110 29 105 27L105 32Q96 29 94 27Q84 29 80 23Q68 25 61 19Q52 24 48 19Q43 23 38 20Q30 24 25 22Q16 25 13 22Q8 25 -5 22Z'
 fill(c,silhouette,gradient((-2,4,125,1),[0xfff0cc,0xfff8de,0xfff9dd,0xe3f0d7,0xfffae7],[0,.23,.58,.86,1]))
 with saved(c,clip=silhouette):
  fill(c,'-12 -3C7 -2 48 -10 78 -25Q50 -17 36 2Q64 -8 78 -4Q51 -4 32 8L10 22L17 12L-7 20Z',0xffdf9f)
  fill(c,'-12 9Q4 14 43 2L38 8Q55 -2 83 0C48 3 40 23 43 25L25 20Q18 14 10 18L-6 23Z',0xaed8c9)
  fill(c,'M-8 20Q31 3 37 17Q48 -8 85 1Q67 7 61 23Q42 29 30 24L-1 35Z',0x85beb9)
  fill(c,'M19 11L24 25L20 26L14 12L18 17ZM39 7L42 25L36 24ZM47 3L49 25L44 24ZM63 -2L60 23L67 21ZM76 4L72 24L82 23Z',0xd8eacb)
  fill(c,'M57 -2Q76 -6 108 28Q94 11 108 18Q82 -14 57 -2Z',0x59aba8)
  fill(c,'M62 7Q76 1 101 32Q84 21 78 22Q73 17 70 15L70 20Z',0x9acca9)
  fill(c,'M61 -4Q74 -9 83 -7Q77 0 93 6Q73 1 66 8Q65 -.5 47 5Q60 -3 61 -4Z',0xd5e9d4)
  fill(c,'M69 -17Q88 -19 117 21C101 8 85 -18 69 -17Z',0xffdc91)
  fill(c,'M83 -16Q112 -12 122 22L125 34L116 30Q113 18 92 2Q114 25 117 31Q109 27 100 19L103 27Q91 13 78 6Q95 9 104 17Q94 2 81 -1Q92 0 103 8Q101 -1 75 -9Q81 -12 91 -8Z',TAR)
  fill(c,'M66 -16Q90 -17 107 7Q96 -1 90 -4Q98 -2 101 2Q80 -8 66 -16Z',0xd3e4c4)
  fill(c,'M82 0Q99 4 120 34Q114 32 99 23Q112 31 109 26Q99 12 82 0Z',0x367787)
  fill(c,'M90 13Q106 22 108 33Q99 31 90 13Z',0x609f9d)
  fill(c,'M11 3L29 3L12 14L20 4Z',0xfbf0bf)
  pen(c,silhouette,0xfffbdf,2.03)
  pen(c,'M-5 -12Q6 -14 27 -9 Q50 -12 64 -19 Q75 -25 93 -14',0xffde8a,1.42)
  for i in range(13):
   x=7+i*5.9
   offset=5.1*sin(i*.36)
   q=sk.Path().moveTo(x-.75,-.4+offset).quadTo(x-3.1,10.6,x-2.8+1.6*sin(i*.86)+i*.26,25)
   pen(c,q,0x408990,.52,.67)
   with saved(c,.83,.2):pen(c,q,CREAM,.8,.83)
  for i in range(7):
   p=sk.Path().moveTo(69,-6+i*1.1).quadTo(91,-4+i*3,120-i*4,23+i*3)
   pen(c,p,0x62abad,.63,.61)
   with saved(c,0,.81):pen(c,p,CREAM,.48,.89)
  strokes(c,62,(10,-17,112,23),330,0x91c3af,(.23,.99),14,.37,.53)
  strokes(c,611,(54,-12,113,19),164,0xffdf8d,(.7,1),11,.52,.56)
  dust(c,721,59,13,28,8,388,0x1e657b,.35,.59)
  pen(c,'M64 -14Q82 -19 96 -9',0xfffbe4,1.99,.84)
  pen(c,'M84 -6Q105 1 119 27',0xfffbdd,.62)
def retrices(c):
 k='M-7 -15Q36 -12 68 -19Q46 -9 25 1Q49 11 69 20Q39 14 -6 14Z'
 fill(c,k,gradient((-7,2,68,13),[0xa6caba,0xedf6d8,0xfffce9]))
 with saved(c,clip=k):
  fill(c,'M-11 -7Q21 -12 33 -5Q15 -4 6 8Q-4 14 -12 3Z',0x96cbc0)
  for side in (-1,1):
   with saved(c,sy=side):
    fill(c,'M-2 2Q25 7 65 19Q17 10 2 12Z',0xffe3aa)
    pen(c,'M-5 5Q34 7 68 20',0x5ca39f,.8,.89)
    pen(c,'M-2 2Q18 2 46 15',CREAM,1.6)
    pen(c,'M-8 12Q26 9 60 17',0xd2dbbb,1.3)
  strokes(c,19,(1,-17,44,14),113,0x69ada9,(1,-.17),11,.36,.56)
  pen(c,k,CREAM,1.66)
PLATES.update({
 'tern_body':(coat_tern,(-65,-105,57,105),9.2,.073,.81,5604),
 'tern_bill':(beak_tern,(36,-108,75,108),8.6,.066,.74,5605),
 'tern_wing':(remiges,(-11,-37,128,45),12.8,.098,.84,5606),
 'tern_tail':(retrices,(-9,-27,80,27),9.7,.076,.75,5607),
})
def unit(p):
 return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),.0001)
def patch(a,b,c):
 return np.stack(np.broadcast_arrays(a,b,c),axis=-1).astype('f')
def coords(*a):
 return np.asarray(a,dtype='f')
def curves(t,knots,values):
 """Small cubic Hermite interpolation for painted landmark curves."""
 knots=np.asarray(knots,'f');v=np.asarray(values,'f')
 i=np.searchsorted(knots,t,'right')-1
 i=np.clip(i,0,len(knots)-2)
 slopes=np.gradient(v,knots)
 w=knots[i+1]-knots[i]
 u=np.clip((t-knots[i])/w,0,1)
 rise=u*u*(3-2*u)
 return v[i]*(1-rise)+v[i+1]*rise+u*(1-u)*((1-u)*slopes[i]-u*slopes[i+1])*w
@lru_cache(maxsize=3)
def trunk(key):
 isbill=key=='tern_bill'
 us=np.linspace(42,70,21,dtype='f') if isbill else np.linspace(-57,50,73,dtype='f')
 vs=np.linspace(-100,100,47,dtype='f')
 u,v=np.meshgrid(us,vs)
 phi=v*(pi/100.)
 if isbill:
  w=(70-u)/28
  y0=5.7+1.92*w
  r=w**.83*3.86
  rz=r*.71
 else:
  xs=(-57,-49,-36,-18,-4,9,22,32,41,46.6,50)
  rs=(.16,4.2,6.6,10.96,12.7,12.67,10.71,11.86,10.42,7.12,.18)
  ys=(-3.9,-3.3,-1.2,-.33,1.1,2.1,4.37,7.56,8.11,7.88,7.34)
  r=curves(u,xs,rs)
  rz=.896*r
  y0=curves(u,xs,ys)
 pos=patch(u,y0+r*np.cos(phi),rz*np.sin(phi))
 return pos,u,v
@lru_cache(maxsize=2)
def flightspan(key):
 if key=='tern_tail':return np.meshgrid(np.linspace(-8.6,78,38,dtype='f'),np.linspace(-26,26,17,dtype='f'))
 return np.meshgrid(np.linspace(-9,125,69,dtype='f'),np.linspace(-36,44,25,dtype='f'))
def integral(d,ds,x):
 q=np.concatenate(([0.],np.cumsum((d[1:]+d[:-1])*ds*.5)))
 return (q-np.interp(0,x,q))[None,:]
@dataclass(frozen=True)
class Tern:
 x:float
 y:float
 scale:float=1.
 yaw:float=62.
 pitch:float=12.
 bank:float=0.
 wing:float=.62
 chase:float=0.
 arch:float=1.
 tail:float=0.
 bank_bias:float=0.
 flat:float=0.
 def wing_net(self,sign):
  u,v=flightspan('tern_wing')
  x=u[0]
  q=x/119
  ds=x[1]-x[0]
  # Flexion at wrist and elbow is delayed relative to the shoulder.
  sweeper=np.maximum(0,(q-.48)*1.86)
  alpha=(self.wing+.51*self.arch*(.39-q)+
         self.chase*(.22-.78*q-.44*sweeper**1.5)+self.bank_bias*sign*(.36+q*.5))
  yaw=(.008+.063*np.cos(5.2*q)+self.chase*(.226*np.sin(7.5*q)-.19*sweeper))
  ox=integral(np.sin(yaw),ds,x)
  oy=integral(np.sin(alpha)*np.cos(yaw),ds,x)
  oz=integral(np.cos(alpha)*np.cos(yaw),ds,x)
  twist=(.32+.43*self.chase-.069*sweeper+.13*self.arch*np.sin(pi*q))
  # A cambered airfoil, lit from above. v increases from leading to trailing edge.
  chamber=(3.91-.0086*(v-3.)**2)*np.minimum(1,.24+np.sin(np.clip(q,0,1)*pi)*1.29)
  a=-v*np.sin(twist)+chamber
  xx=ox-v*np.cos(twist)+2.5
  yy=oy+a*np.cos(alpha)+3.28
  zz=sign*(oz-a*np.sin(alpha)+5.17)
  return patch(xx,yy,zz),u,v
 def tail_net(self):
  u,v=flightspan('tern_tail')
  x=-33-u*.95
  y=-2.9+u*(self.tail-.078)-.0021*v*v
  z=v*(1.04+self.chase*.061)
  return patch(x,y,z),u,v
 def basis(self):
  h=math.radians(self.yaw);p=math.radians(self.pitch);b=math.radians(self.bank)
  fore=coords(cos(h)*cos(p),sin(p),sin(h)*cos(p))
  side=coords(-sin(h),0,cos(h))
  upper=coords(-sin(p)*cos(h),cos(p),-sin(p)*sin(h))
  return np.stack([fore,upper*cos(b)-side*sin(b),side*cos(b)+upper*sin(b)])
 def scene(self,pose=ID):
  mat=self.basis()
  for k,net in [('tern_tail',self.tail_net()),('tern_wing',self.wing_net(-1)),('tern_body',trunk('tern_body')),('tern_bill',trunk('tern_bill')),('tern_wing',self.wing_net(1))]:
   pos,u,v=net
   world=pos@mat
   # Two-sided, translucent feathers catch bounce from ocean and light from the upper left.
   dw,dv=np.gradient(world,axis=(0,1))
   normal=unit(np.cross(dv,dw))
   flip=normal[...,2]<0
   normal[flip]*=-1
   key=np.sum(normal*coords(-.56,.72,-.32),axis=-1)
   rim=(1-normal[...,2])**2
   light=np.clip(.988+.122*key+.07*rim,.85,1.095)
   depth=world[...,2]
   projection=self.scale/np.maximum(.275,1-depth*self.scale/2350)
   x=self.x+projection*world[...,0];y=self.y-projection*world[...,1]
   a,b=pose.cs
   yield k,np.ascontiguousarray(np.stack((pose.x+a*x-b*y,pose.y+b*x+a*y,u,v,light,depth),axis=-1),dtype=np.float32)
class BirdImage:
 def __init__(self,body,frame,view=ID,ss=1.41,level=None):
  # Supersampling is rational. Keep the crop on a shared grid so that a changing
  # bounding box never shifts the world-space phase of the texture samples.
  ss=max(1.,round(ss*4)*.25)
  grid=1 if ss==int(ss) else (2 if ss*2==int(ss*2) else 4)
  density=frame.k*ss
  nets=list(body.scene(view))
  limits=[]
  for key,net in nets:
   a=net[:,:,0:2];limits.append((a[:,:,0].min(),a[:,:,1].min(),a[:,:,0].max(),a[:,:,1].max()))
  bb=limits[0]
  for q in limits[1:]:bb=union(bb,q)
  pitch=grid/frame.k
  l=max(-4,math.floor((bb[0]-5)/pitch))*pitch
  t=max(-4,math.floor((bb[1]-5)/pitch))*pitch
  r=min(4+math.ceil(1920/pitch),math.ceil((bb[2]+5)/pitch))*pitch
  b=min(4+math.ceil(1080/pitch),math.ceil((bb[3]+5)/pitch))*pitch
  self.plate=None
  if r<=l or b<=t:return
  w=int((r-l)*density+.5);h=int((b-t)*density+.5)
  if min(w,h)<1:return
  depth=np.full((h,w),-9999,dtype=np.float32)
  pix=np.zeros((h,w,4),np.uint8)
  albedo=u8(body.flat)
  for key,arr in nets:
   im=source(key).sample((level or body.scale*view.s)*density*1.05)
   arr[:,:,0]=(arr[:,:,0]-l)*density
   arr[:,:,1]=(arr[:,:,1]-t)*density
   arr[:,:,2]=(arr[:,:,2]-im.x)*im.den-.5
   arr[:,:,3]=(arr[:,:,3]-im.y)*im.den-.5
   assert valid(arr,np.float32,3,6)
   lib().ink_bird(ptr(pix),ptr(depth),w,h,*im.native,ptr(arr),*arr.shape[:2],albedo,tint(CREAM))
  if ss>1.1:
   tw=max(1,round((r-l)*frame.k));th=max(1,round((b-t)*frame.k))
   pix=cv.resize(pix,(tw,th),interpolation=cv.INTER_AREA)
   density=frame.k
  self.plate=Plate(pix,l,t,density)
 def put(self,frame,opacity=1,shift=ID):
  if self.plate is not None:frame.draw(self.plate,shift,opacity)
def build():
 for key in ('tern_body','tern_bill','tern_tail','tern_wing'):
  if '--force' in sys.argv or not location(key).exists():bake(key)
def study():
 frame=Frame(1800);frame.clear(0xe57959)
 cells=[(66,13,5,.36,.08,1.45),(36,12,12,.9,.13,.8),(11,5,-21,-.14,.47,.42),(81,6,-13,-.41,-.09,.5),(109,7,23,.81,-.15,.85),(147,6,8,.35,.2,.3),(164,4,-21,-.73,-.03,.63),(40,23,9,.31,-.42,.84),(155,-7,-13,.88,.53,.17)]
 for j,pars in enumerate(cells):
  h,p,b,w,t,a=pars
  x=(j%3)*640+320;y=(j//3)*360+180
  if j%2==1:box(frame.c,x-320,y-180,640,360,0,TEAL)
  s=1.85
  bird=Tern(x,y,s,h,p,b,w,t,a)
  sprite=BirdImage(bird,frame)
  sprite.put(frame)
 frame.save('stills/atlas.jpg')
if __name__=='__main__':build();study()

