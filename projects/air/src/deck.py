"""Parametric 13-inch ANSI deck. Measurements in millimeters, x right, z toward the typist."""
from common import *
from xml.etree import ElementTree as ET

plate=304.1
depth=215.
slot=2.
rows=[
 [('esc',1.5)]+['F'+str(i) for i in range(1,13)]+['Touch'],
 ['~\x60','!1','@2','#3','$4','%5','^6','&7','*8','(9',')0','_-','+=',('delete',1.5)],
 [('tab',1.5),*'QWERTYUIOP','{[','}]','|\\'],
 [('caps',1.75),*'ASDFGHJKL',':;','"\'',('return',1.75)],
 [('shift',2.25),*'ZXCVBNM','<,','>.','?/',('shift',2.25)],
 ['fn','control','option',('command',1.25),('space',5.),('command',1.25),'option','left','up','right']]
def keys():
 for i,row in enumerate(rows):
  step=19.
  xs=-14.5*step/2
  for j,key in enumerate(row):
   name,w=key if isinstance(key,tuple) else (key,1.)
   mid=xs+.5*w*step; xs+=w*step
   z=-84.+18.52*i
   if name in ['left','right','up']:
    if name=='up':
     yield name,mid,z-4.1,16.3,7.85
     name='down'
    yield name,mid,z+4.1,16.3,7.85
   else:yield name,mid,z,w*step-2.7,16.1
keys=list(keys())
codes={key[0]:i+1 for i,key in enumerate(keys)}
layout={k[0]:k[1:3] for k in keys}
codes['command-L']=next(i+1 for i,key in enumerate(keys) if key[0]=='command')
layout['command-L']=keys[codes['command-L']-1][1:3]
def legends(size=3072):
 s,c=surf(size,size//2)
 c.scale(size/288.,size/288.)
 c.translate(144,108)
 def icon(x,y,d,b=.23):
  c.save();c.translate(x,y)
  c.drawPath(path(d),paint(stroke=b));c.restore()
 def circ(x,y,r,b=.20):
  c.drawCircle(x,y,r,paint(stroke=b))
 def cmd(x,y):
  # Continuous command loop, one tangent perimeter per quadrant.
  c.save();c.translate(x,y)
  quarter=path('M-1.15,-.65 L1.15,-.65 C1.426,-.65 1.65,-.874 1.65,-1.15 C1.65,-1.426 1.426,-1.65 1.15,-1.65 C.874,-1.65 .65,-1.426 .65,-1.15')
  for j in range(4):
   c.drawPath(quarter,paint(stroke=.23));c.rotate(90.)
  c.restore()
 def globe(x,y):
  circ(x,y,1.8)
  for d in [1.0,.03]:c.drawOval(sk.Rect.MakeXYWH(x-d,y-1.8,2*d,3.6),paint(stroke=.175))
  icon(x,y,'M-1.7,-.66 L1.7,-.66 M-1.7,.66 L1.7,.66',.175)
 def fun(x,y,i):
  c.save();c.translate(x,y)
  if i<=2:
   r=.64 if i==1 else .79
   circ(0,0,r,.23)
   for a in range(8):
    c.rotate(45)
    c.drawLine(1.17,0,1.28 if i==1 else 1.65,0,paint(stroke=.24))
  if i==3:
   for x,y,w,h in [(-2,-1.25,1.94,.97),(-1.64,.18,2.,1.12),(.63,-1.04,1.57,2.1)]:
    c.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),.2,.2,paint(stroke=.21))
  if i==4:
   circ(-.27,-.27,1.13,.30);c.drawLine(.55,.55,1.37,1.37,paint(stroke=.35))
  if i==5:
   c.drawRoundRect(sk.Rect.MakeXYWH(-.5,-1.77,1,2.18),.5,.5,paint(stroke=.23))
   icon(0,0,'M-1.13,-.39 L-1.13,-.13 C-1.13,1.31 1.13,1.31 1.13,-.13 L1.13,-.39 M0,.99 L0,1.72 M-.67,1.72 L.67,1.72')
  if i==6:
   icon(0,0,'M-.4,-1.53 C-2.85,-.99 -1,3.03 1.62,.49 C.28,1.02 -1.02,-.16 -.4,-1.53 Z')
  if i in (7,9):
   if i==7:c.scale(-1,1)
   icon(0,0,'M-2.13,-1.1 L-.13,0 L-2.13,1.1 Z M.14,-1.1 L2.1,0 L.14,1.1 Z')
  if i==8:icon(0,0,'M-2.09,-1.15 L-.16,0 L-2.09,1.15 Z M.56,-1.15 L.56,1.15 M1.9,-1.15 L1.9,1.15')
  if i>=10:
   c.translate(0 if i==10 else -.55 if i==11 else -1,0);icon(0,0,'M-1,-.53 L-.38,-.53 L.51,-1.32 L.51,1.34 L-.38,.53 L-1,.53 Z')
   if i==10:icon(0,0,'M-1.54,-1.42 L1.53,1.43')
   else:
    icon(0,0,'M1.12,-.56 Q1.7,0 1.12,.56')
    if i==12:icon(0,0,'M1.64,-.97 Q2.55,0 1.64,.97 M2.15,-1.4 Q3.47,0 2.15,1.4')
  c.restore()
 for name,x,z,w,h in keys:
  if name in ('space','Touch'):continue
  if name.startswith('F') and name[1:].isdigit():
   label(c,name,x,z+5.25,2.94);fun(x,z-2.48,int(name[1:]));continue
  if len(name)==1:label(c,name,x,z+1.87,6.08)
  elif len(name)==2 and name not in ('fn','up'):
   label(c,name[0],x,z-2.38,4.29)
   label(c,name[1],x,z+4.97,5.78)
  elif name in ['left','right','up','down']:
   c.save();c.translate(x,z);c.rotate([270,90,0,180][['left','right','up','down'].index(name)])
   c.drawPath(path('M0,-.96 L.74,.94 L-.74,.94 Z'),paint());c.restore()
  else:
   x1=x-w/2+2.55 ; x2=x+w/2-2.55
   a=x1+1.53 if x<=0 else x2-1.53
   if name=='shift':icon(a,z+3.46,'M-1.83,.02 L0,-1.58 L1.84,.02 L1.01,.02 L1.01,1.48 L-1.01,1.48 L-1.01,.02 Z')
   elif name=='caps':
    icon(a,z+3.2,'M-1.8,.0 L0,-1.56 L1.8,0 L.9,0 L.9,.8 L-.9,.8 L-.9,0 Z M-.92,1.42 L.92,1.42')
    c.drawCircle(a-1.05,z-4.66,.49,paint('FFFFFF',.43))
   elif name=='tab':icon(a,z+3.5,'M-1.7,0 L1.3,0 M.04,-1.2 L1.3,0 L.04,1.2 M1.8,-1.25 L1.8,1.25')
   elif name=='return':icon(a,z+3.33,'M-.37,-1.27 L1.6,-1.27 L1.6,.38 L-1.79,.38 M-.55,-.84 L-1.79,.38 L-.55,1.63')
   elif name=='delete':icon(a,z+3.37,'M-1.93,0 L-.5,-1.49 L1.61,-1.49 L1.61,1.49 L-.5,1.49 Z M-.38,-.68 L.96,.68 M-.38,.68 L.96,-.68')
   elif name=='esc':label(c,name,x1,z+4.94,3.92,align=0)
   elif name=='fn':
    globe(a,z+3.2);label(c,name,x2,z+4.94,3.8,align=1)
   else:
    label(c,name,x,z+4.94,3.56)
    if name=='command':cmd(a,z-3.63)
    if name=='control':icon(a,z-4.17,'M-1.36,.63 L0,-.64 L1.36,.63')
    if name=='option':icon(a,z-3.67,'M-1.6,-1.43 L-.57,-1.43 L.85,1.43 L1.51,1.43 M.18,-1.43 L1.63,-1.43')
 return np.ascontiguousarray(pixels(s)[:,:,3])
def logo(size=680):
 f=proj.parent/'assets/apple.svg'
 s,c=surf(size,int(size*315/256));c.scale(size/256,size/256)
 svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(f.read_bytes()));svg.render(c)
 return np.ascontiguousarray(pixels(s)[:,:,3])

class Mesh:
 def __init__(self):self.body=[];self.indices=[];self.pos=0
 def rings(self,at,w,h,r,profile,mat,face='deck',joint=0,n=12,caps=3,key=0):
  # profile moves from the lower face to the upper one
  # Each ring is z, radial inset, normal elevation in degrees.
  profile=np.array(profile,'f4')
  angle=(np.arange(4,dtype='f4')[:,None]+np.linspace(0,1,n,dtype='f4'))*pi/2.
  u,v=np.cos(angle).ravel(),np.sin(angle).ravel()
  sx,sy=np.repeat([1,-1,-1,1],n),np.repeat([1,1,-1,-1],n)
  shape=(len(profile),len(u))
  z,bevel,theta=np.deg2rad(profile[:,2:3]),profile[:,1:2],np.deg2rad(profile[:,2:3])
  z=np.broadcast_to(profile[:,0:1],shape)
  x=(w*.5-r)*sx+u*(r-bevel); y=(h*.5-r)*sy+v*(r-bevel)
  nx=np.cos(theta)*u; ny=np.cos(theta)*v; nz=np.broadcast_to(np.sin(theta),shape)
  def turn(x,y,z):
   if face=='deck':return x,z,-y
   if face=='lid':return x,y,z
   if face=='left':return x*0-z,y,x
   if face=='right':return z,y,-x
   if face=='front':return x,y,z
   if face=='back':return x,y,-z
  p=np.stack(turn(x,y,z),-1)
  p+=at
  normals=np.stack(turn(nx,ny,nz),-1)
  other=np.broadcast_to(np.array([mat,joint,key],dtype=np.float32),p.shape)
  data=np.concatenate([p,normals,other],axis=-1).reshape(-1,9)
  self.body.append(data)
  iz=self.pos+np.arange(len(data),dtype='i4').reshape(shape)
  self.pos+=len(data)
  iz1=np.roll(iz,-1,axis=1)
  self.indices.extend([np.stack([iz[:-1],iz1[:-1],iz1[1:]],-1).reshape(-1,3),np.stack([iz[:-1],iz1[1:],iz[1:]],-1).reshape(-1,3)])
  for side,j in [(1,0),(2,-1)]:
   if side&caps:
    line=iz[j]
    self.indices.append(np.stack([np.full_like(line[1:-1],line[0]),line[1:-1],line[2:]],-1))
 def make(self):
  return np.concatenate(self.body).astype('f4'),np.concatenate(self.indices).astype('i4')
def bevelprofile(a,b,r,s,n=5):
 return [(a+r+r*sin(t),r-r*cos(t),degrees(t)) for t in np.linspace(-pi/2,0,n)] +[(b-s+s*sin(t),s-s*cos(t),degrees(t)) for t in np.linspace(0,pi/2,n)]
def fingerwell(m):
 # Machined finger recess. Cut from the same material as the deck, including the front edge radius.
 xx=np.r_[np.linspace(-29.6,-21,49),np.linspace(-21,21,41)[1:-1],np.linspace(21,29.6,49)]
 q=np.clip((np.abs(xx)-22.)/5.3,0.,1.)
 dip=1.-q*q*(3.-2.*q)
 zz=np.r_[np.linspace(102.26,107.19,45),107.337,107.455,107.50,107.50,107.49]
 u=np.clip((zz-102.95)/4.3,0.,1.)
 v=u**1.72*(1.9-.9*u)
 z,x=np.meshgrid(zz,xx,indexing='ij')
 y=-1.735*np.outer(v,dip)
 # A small overlap under the palm rest protects the seam at glancing camera angles.
 y-=.155*np.clip((102.97-z)/.51,0.,1.)**2+.031*np.clip((np.abs(x)-28.4)/.95,0.,1.)**2
 y[-4]+=-.04
 y[-3]+=-.16
 y[-2]+=-.32
 y[-1]=-2.48
 p=np.stack([x,y,z],-1)
 a,b=np.gradient(p,axis=(0,1))
 n=unit(np.cross(a,b))
 attrib=np.broadcast_to(np.array([16.,0.,0.]),p.shape)
 body=np.concatenate([p,n,attrib],axis=-1).reshape(-1,9)
 ix=(m.pos+np.arange(x.size)).reshape(x.shape)
 m.pos+=len(body)
 m.body.append(body)
 m.indices.extend([np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:]],-1).reshape(-1,3),
                   np.stack([ix[:-1,:-1],ix[1:,1:],ix[:-1,1:]],-1).reshape(-1,3)])
def build():
 m=Mesh()
 def add(at,w,h,r,a,b,bevel,mat,**kw):
  bb,bt=bevel if isinstance(bevel,tuple) else (bevel,bevel)
  m.rings(at,w,h,r,bevelprofile(a,b,bb,bt,5),mat,**kw)
 # machined one-piece aluminum deck
 m.rings((0,0,0),plate,depth,11.38,[(-7.52,4.8,-90),(-7.52,3.95,-90),(-7.47,3.52,-82),(-7.31,2.9,-71),(-7.01,2.28,-58),(-6.51,1.58,-46),(-5.84,1.04,-31),(-4.83,.49,-21),(-3.78,.17,-11),(-2.87,.034,-5),(-2.1,.0,0),(-.32,0,0),(-.16,.045,29),(-.04,.163,64),(0,.31,90)],1,n=24)
 add((0,0,0),297.9,208.25,9.7,-7.70,-7.51,.05,11)
 for x in [-127.,127.]:
  for z in [-83,83]:
   add((x,0,z),18.6,18.6,9.3,-8.05,-7.64,.18,1,n=13)
   add((x,0,z),17.85,17.85,8.925,-8.75,-7.9,.33,9,n=13)
 # Recessed keyboard pool
 m.rings((0,0,-37.72),279.25,115.34,6.4,[(.04,0,89),(-.027,.7,78),(-.15,1.21,66),(-.59,2.04,49),(-.97,2.51,25),(-1.07,2.84,89)],2,n=16,caps=0)
 add((0,0,-37.72),274.2,110.26,3.9,-1.77,-1.09,.1,15)
 for i,(name,x,z,w,h) in enumerate(keys):
  touch=name=='Touch';r=1.6 if h>10 else 1.2
  m.rings((x,0,z),w+.55,h+.42,r+.19,[(-1.61,0,0),(-1.19,.1,15),(-1.024,.32,75)],3,n=4,caps=2)
  m.rings((x,0,z),w,h,r,[(-1.82,.15,-85),(-.98,.02,0),(-.68,0,0),(-.35,.055,12),(-.12,.17,36),(.01,.34,65),(.045,.5,78),(.049,1.01,90),(.019,r-.08,90)],4,n=6,key=i+1,caps=2)
  if name in ['F','J']:
   add((x,0,z+4.9),3.22,.66,.33,.041,.308,.12,3,n=4,caps=2,key=i+1)
  if touch:
   add((x,0,z),9.78,9.78,4.89,.049,.12,.028,8,n=18,key=i+1)
   add((x,0,z),9.27,9.27,4.635,.115,.16,.017,9,n=18,key=i+1)
 # trackpad
 add((0,0,62.36),128.61,80.77,5.3,-.87,-.104,.13,8,n=18)
 add((0,0,62.36),127.63,79.8,5.05,-.22,-.021,.067,5,n=18)
 # front lip and hinge
 fingerwell(m)
 add((0,-1.96,-103.16),238.55,5.62,2.62,-2.16,2.13,.28,9,face='back')
 # left side Port wells and terminals
 for z in (-65.51,-50.62):
  add((-147.8,-2.66,z),9.14,2.94,1.4,-.01,3.78,.11,8,face='left',n=9)
  add((-147.8,-2.66,z),8.32,2.32,1.16,.03,3.81,.08,3,face='left',n=9)
  add((-147.8,-2.66,z),6.31,.61,.30,.11,3.88,.12,7,face='left',n=8)
 add((-149.7,-2.66,-84.),17.68,3.63,1.8,.05,1.78,.068,11,face='left',n=10)
 add((-149.7,-2.66,-84.),11.32,1.48,.74,.92,1.84,.045,7,face='left',n=8)
 add((-149.7,-2.66,-84.),11.08,1.22,.61,.92,1.91,.068,1,face='left',n=8)
 for z in [-88,-86,-84,-82,-80]:add((-149.7,-2.66,z),.46,.46,.23,1.9,1.95,.01,6,face='left',n=6)
 add((149.1,-3.18,-84),4.12,4.12,2.06,1.38,2.54,.085,7,face='right')
 add((149.1,-3.18,-84),3.62,3.62,1.81,1.42,2.6,.075,3,face='right')
 # display assembly. Face at 0, back at -3.1.
 add((0,104.33,0),304.1,215,11.6,-3.13,-.29,(1.24,.24),12,face='lid',joint=1,n=26)
 add((0,104.25,0),302.26,213.26,10.78,-.34,0,.12,13,face='lid',joint=1,n=23)
 add((0,104.27,0),300.35,211.45,9.82,-.15,.036,.068,14,face='lid',joint=1,n=23)
 add((0,1.12,0),235.4,6.31,1.7,-1.85,.16,.49,9,face='lid',joint=1,n=10)
 return m.make()
if __name__=='__main__':
 print('Key count',len(keys),'sweep count',build()[0].shape)
 save(legends(1800),proof/'keys.png')
 print(logo().max())
