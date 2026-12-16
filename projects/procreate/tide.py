"""Windward / water. Projected material surfaces and the unpowered float constraint.

Gerstner components are evaluated at a material coordinate, including depth attenuation
and foreshortening. Fixed pigments and rolling highlights have separate rates. The cutter
rides the sampled height at its fore and aft supports. All motions can be queried subframe.
"""
from listening import *
from dataclasses import dataclass
from sea import GLOW,AZURE,LAGOON,MINT,NIGHT,BLUE,SEA,NAVY,TEAL,INK,FOAM
RATE=240.
START=1886
def waterclock(f):return tau*(f-START)/RATE
@dataclass(frozen=True)
class Wave:
 # Height amplitude, length, integer cycles per period, phase, azimuth and steepness.
 a:float
 length:float
 freq:int
 phi:float
 az:float
 q:float=.62
 @property
 def k(self):return tau/self.length
 @property
 def direction(self):return cos(self.az),sin(self.az)
SPECTRA={
 'shoal':(
  Wave(63,2050,1,-1.47,.19,.72),
  Wave(14,875,2,.75,-.39,.58),
  Wave(6.6,581,3,.18,.77,.56),
  Wave(3.1,371,5,1.58,-.54,.48),
  Wave(1.84,235,-5,2.1,-.28,.6)),
 'front':(
  Wave(59,1549,1,-.77,.6,.87),
  Wave(26,941,2,-1.9,-.21,.74),
  Wave(9,524,3,.2,-.44,.68),
  Wave(4,255,4,-.01,-.21,.56)),
 'right':(
  Wave(49,1810,1,.08,.2,.76),
  Wave(21,891,2,.42,.49,.79),
  Wave(7,590,3,.33,-.28,.57),
  Wave(4,312,6,2.,-.62,.55)),
 'left':(
  Wave(44,1508,-1,.3,-.56,.91),
  Wave(14,883,-2,2.24,.14,.62),
  Wave(6,559,3,-.82,-.5,.57),
  Wave(3,255,-5,.14,-.4,.74)),
}
@dataclass(frozen=True)
class Sheet:
 origin:float
 level:float
 path:str
 pitch:float
 gain:float
 placement:Pose
 nx:int
 ny:int
MAT={
 'shoal':Sheet(1013,740,'M-310 607C-42 621 225 811 641 768Q908 728 1064 734C1286 726 1495 675 1611 602Q1904 482 2195 465',.34,1.,ID,132,44),
 'front':Sheet(810,934,'M-271 755C-48 693 39 727 221 848C461 1007 681 935 1039 931 C1311 925 1436 912 1650 819Q1892 689 2243 649',.49,1.2,ID,124,39),
 'right':Sheet(1660,435,'M980 741 Q1260 720 1436 620 Q1479 593 1491 480 Q1533 382 1620 377 Q1671 354 1740 365 Q1831 366 1918 419 Q2040 457 2163 390',.2,.89,Pose(39),72,56),
 'left':Sheet(92,540,'M-275 485Q-141 551 -57 542C126 516 154 571 265 617C390 669 557 704 903 696',.26,.9,ID,80,40)
}
@lru_cache(maxsize=8)
def contour(name):
 p=MAT[name].path
 m=sk.PathMeasure(path(p),False,12)
 length=m.getLength()
 pts=np.array([(p.x(),p.y()) for p in (m.getPosTan(x)[0] for x in np.linspace(0,length,math.ceil(length/1.5)))])
 return pts[:,0],pts[:,1]
def rest(name,x):return np.interp(x,*contour(name))
def floating_point(name,x,y,f,power=1,highlight=False):
 """Single material sample. The net includes a projected z displacement toward the viewer."""
 water=MAT[name]
 level=rest(name,x)
 depth=max(0.,y-level)
 d=depth*.67
 t=waterclock(f)
 dx=dy=dz=0
 for w in SPECTRA[name]:
  k=w.k
  u,v=w.direction
  p=(u*(x-water.origin)+v*d)*k+w.freq*t+w.phi
  amp=w.a*math.exp(-k*d*.94)*power
  dx-=w.q*u*amp*sin(p)
  dz-=w.q*v*amp*sin(p)
  dy-=amp*cos(p)
 x1=x+dx+dz*(x-960)/3100
 y1=y+dy+dz*(water.pitch+(y-540)/7100)
 return water.placement(x1,y1)
@lru_cache(maxsize=8)
def geometry_for_water(name):
 water=MAT[name]
 p=source(name)
 l,t,r,b=p.box
 x,y=np.meshgrid(np.linspace(l,r,water.nx,dtype='f'),np.linspace(t,b,water.ny,dtype='f'))
 d=np.maximum(0,(y-rest(name,x)).astype('f')*.67)
 savedwaves=[]
 for wave in SPECTRA[name]:
  k=wave.k;u,v=wave.direction
  initial=(u*(x-water.origin)+v*d)*k+wave.phi
  amplitude=wave.a*np.exp(-k*d*.94)
  savedwaves.append((wave,amplitude*np.cos(initial),amplitude*np.sin(initial)))
 q=np.empty((*x.shape,5),np.float32)
 q[:,:,2]=x;q[:,:,3]=y
 return x,y,d,savedwaves,q
def water_mesh(name,f,power=1.):
 water=MAT[name]
 x,y,d,sw,q=geometry_for_water(name)
 t=waterclock(f)
 dx=dy=dz=nx=nz=0.
 for w,C,S in sw:
  u,v=w.direction
  co=cos(w.freq*t)*power;si=sin(w.freq*t)*power
  h=C*co-S*si
  l=S*co+C*si
  dx=dx-w.q*u*l
  dz=dz-w.q*v*l
  dy=dy-h
  nx=nx-w.k*u*l
  nz=nz-w.k*v*l
 q[:,:,0]=x+dx+dz*(x-960)/3100
 q[:,:,1]=y+dy+dz*(water.pitch+(y-540)/7100)
 # The same slope that lifts the ship catches the low sun at the surface.
 q[:,:,4]=np.clip(.995+(.19*nx+.088*nz)*water.gain+.047*(nx*nx+nz*nz),.86,1.14)
 return q
def water(frame,name,f,pose=ID,power=1.,alpha=1.,level=None):
 if alpha<.0001:return
 p=pose@MAT[name].placement
 if power<.0001:frame.draw(name,p,alpha,level)
 else:frame.mesh(name,water_mesh(name,f,power),p,alpha,level)
def surface_at(name,x,f,power=1):
 return floating_point(name,x,rest(name,x),f,power)
def solve(name,X,f,power=1.):
 # Fixed-point solve for the location of the wave beneath an arbitrary world-space support.
 if power<=.00001:return rest(name,X-MAT[name].placement.x)
 x=X-MAT[name].placement.x
 for j in range(5):
  i,h=surface_at(name,x,f,power)
  if abs(X-i)<.013:break
  x+=X-i
 return h
def guide_curve(name,f,power=1.,left=-11,right=1932,n=112,pose=ID):
 return [pose(*surface_at(name,x,f,power)) for x in np.linspace(left,right,n)]
@lru_cache(maxsize=1856)
def ship(f,power=1.):
 """Rigid-body attitude, with heave and pitch impedances. The mast follows the hull exactly."""
 if power<.0001:return RIG
 t=waterclock(f)
 x=1020+power*(27*sin(t-1.8)+6*sin(2*t-.2)+3.6*sin(3*t-.3))
 y0=707
 length=554
 def sample(x,t):return solve('shoal',x,t,power)-rest('shoal',x)
 # The keel smooths out high frequency ripples. The two supports do not track the same sample.
 left=x-285;right=left+length
 aft=.73*sample(left,f-3)+.27*sample(left-26,f-9)
 fore=.73*sample(right,f-3)+.27*sample(right+26,f-9)
 amid=sample(x,f-4)
 slope=(fore-aft)/length
 angle=-5+math.degrees(math.atan(slope))*.79
 # The waterline has a slight diagonal even in the flat design.
 dz=(fore+aft)*.34+amid*.32
 y=mix(702,y0,power)+dz+.047*(x-1020)
 sz=1-.054*power
 p=Pose(x,y,sz,angle)
 return p
def boatcontact(f):
 p=ship(f)
 bow=p(301,-37);aft=p(-328,14)
 by=solve('shoal',bow[0],f)
 ay=solve('shoal',aft[0],f)
 return bow[0],by,aft[0],ay
@lru_cache(maxsize=9)
def playback_samples(kind='bow'):
 return np.array([boatcontact(f) for f in range(START,START+240)],dtype='f')
def contact(f,fore=True):
 d=playback_samples()
 idx=(f-START)%240
 a=int(idx);b=(a+1)%240
 left=0 if fore else 2
 return pblend(d[a,left:left+2],d[b,left:left+2],idx-a)
def heave(f):
 a=contact(f-2);b=contact(f+2)
 return (b[1]-a[1])*.25
def bow_pressure(f):
 t=waterclock(f)
 return .68+.23*sin(2*t+.67)+.19*sin(t+1.4)+.09*sin(5*t-.15)+.04*heave(f-2)
def select(phase_shift):
 return [START+phase_shift+i for i in [0,20,40,60,80,100,120,140,160,180,200,220]]
def study():
 pos=[]
 for f in range(START,START+240):
  p=ship(f)
  top=p(-137,-615)
  tip=free_at(p,f,False,.997)
  bow=p(325,-22)
  stern=p(-282,34)
  pos.append([*p(0,0),p.rot,*top,*tip,solve('shoal',bow[0],f)-bow[1],solve('shoal',stern[0],f)-stern[1],bow_pressure(f)])
 ar=np.array(pos)
 print('x,y,angle,mast x,y, pennant x,y, fore interval, aft interval, bow pressure')
 for fn in (np.min,np.mean,np.max):print(fn.__name__,np.round(fn(ar,axis=0),2))
 print(np.round(ar[::24],2))
 for k in MAT:
  mesh=water_mesh(k,START)
  print(k,mesh.shape,mesh[:,:,0].min(),mesh[:,:,0].max(),mesh[:,:,1].min(),mesh[:,:,1].max())
if __name__=='__main__':study()

