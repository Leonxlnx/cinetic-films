"""Wind brushes. The cloth is projected in 3D before sampling its painted seams."""
from press import *
from editor import lead,handle,rail,MOTION_INK,BONE,B,CARBON,SALT
from cutter import RED,CREAM,FLAME,PLUM,INK
WIND_PATH='M907 316C868 452 770 281 680 400C605 497 416 492 351 335'
def windpass(f):
 # The pressure arriving at the luff precedes the peak of the gust at the trailing edge.
 return smooth((f-689)/55)*(.24+.67*smooth((f-710)/64)+.09*smooth((f-773)/32))
def gust(f):
 env=windpass(f)
 t=tau*(f-746)/240
 return env*(.91+.14*sin(2*t+1)+.09*sin(5*t-.1)+.10*cos(3*t-.41))
def ramp(q):
 t=np.clip(q,0,1)
 return t*t*(3-2*t)
@lru_cache(maxsize=3)
def surface(k):
 """Tabulate a sail's material coordinates. Pinned to three or four corners and the spars."""
 ismain=k=='main'
 left,top,right,bottom=source(k).box
 n=65 if ismain else 53
 x,y=np.meshgrid(np.linspace(left,right,n,dtype='f'),np.linspace(top,bottom,n,dtype='f'))
 if ismain:
  h=np.clip((y+536)/352.,0,1)
  # Mast edge and free leech by height. The gaff and boom suppress the belly near the spars.
  luff=-116+95*h-15*np.sin(np.pi*h)
  leech=-319-128*((np.maximum(y+450,0))/279.)**1.67
  gap=np.maximum(luff-leech,5)
  a=np.clip((luff-x)/gap,0,1.2)
  head=-535+np.minimum(120,.23*np.clip(luff-x,0,340)+.00097*np.clip(luff-x,0,320)**2)
  foot=-189+.0001*(x+26)**2
  e=np.clip((y-head)/np.maximum(foot-head,10),0,1)
  mask=ramp((y-head+2)/53)*ramp((foot-y+1)/50)*ramp((luff-x+4)/35)
  profile=(.78*np.sin(np.pi*np.minimum(1,a*.965))+.29*np.minimum(a,1))*(.51+.49*np.sin(np.pi*e))
  camber=mask*profile*78.
 else:
  h=np.clip((y+517)/354.,0,1)
  luff=-81+107*h-7*np.sin(np.pi*h)
  leech=-80+392*h+39*np.sin(np.pi*h)
  gap=np.maximum(leech-luff,8)
  a=np.clip((x-luff)/gap,0,1.23)
  e=h
  mask=ramp((x-luff+2)/22)*ramp((y+506)/165)*ramp((leech-x+16)/85)
  foot=-166+23*np.sin(np.pi*np.clip((x-15)/299,0,1))
  mask*=ramp((foot-y+23)/45)
  camber=(.66*np.sin(np.pi*np.minimum(1,a*.99))+.29*a)*mask*70.
 t=np.empty((*x.shape,5),np.float32)
 t[:,:,2]=x;t[:,:,3]=y
 return x,y,a,e,mask,camber,t,(right-left)/(n-1),(bottom-top)/(n-1)
def sail_mesh(k,f):
 x,y,a,h,mask,camber,q,dx,dy=surface(k)
 t=tau*(f-733)/240
 # One impulse propagates from the anchored edge. Its secondary ripple is reflected at the other spar.
 strength=gust(f)*(1+.63*ease(f,718,766)*ease(f,826,792))
 v=2*t-4.8*a-.92*h
 impulse=(f-733-61*a+11*h)*.078
 first=23*np.exp(-impulse**2)*np.cos(impulse*2.7)*mask
 ripple=camber*(.17*np.sin(v)+.10*np.sin(4*t-8.6*a+2.35*h)+.048*np.cos(7*t-17*a+3*h))
 furrow=4.2*np.sin(5.1*h-18*a+3*t)*mask*ramp(2*a)
 z=(camber+ripple+furrow)*strength+first
 sign=1 if k=='main' else -1
 # Arc length spent on depth shortens the visible chord between the mast and leech.
 contraction=sign*mask*np.minimum(a,1)*(6+7*np.sin(h*np.pi))*strength**2
 breeze=10.4*np.sin(4*t-9*a-.76*h)*a**2*mask*strength
 proj=(1+.000096*z)
 q[:,:,0]=x+contraction-.31*z+breeze
 q[:,:,1]=y-.155*z+mask*(h-.55)*np.sin(v)*strength*9.
 q[:,:,0]=-121+(q[:,:,0]+121)*proj
 q[:,:,1]=-350+(q[:,:,1]+350)*proj
 # The first gust is much stronger than the steady wind. Tension spreads
 # its sharpest displacements into neighbouring cloth. Diffuse the vector
 # field, leaving the paint untouched and all spar pins in their exact places.
 surge=ease(f,722,768)*ease(f,833,798)
 if surge>0:
  material=q[:,:,:2]-q[:,:,2:4]
  radius=(1.61 if k=='main' else 1.21)
  exchange=.83 if k=='main' else .51
  neighbours=cv.GaussianBlur(material,(0,0),radius)
  q[:,:,:2]+=(neighbours-material)*(surge*exchange*ramp(mask*7.))[:,:,None]
 zy,zx=np.gradient(z,dy,dx)
 inv=1/np.sqrt(1+zx*zx+zy*zy)
 dotlight=(.66*zx+.27*zy+1)*inv
 # A soft orange bounce protects dark folds and keeps the original pigment visible.
 q[:,:,4]=np.clip(.655+.345*dotlight,.72,1.15)
 return q
def sail(frame,pose,f,k='main',img=None,level=None,alpha=1):
 if alpha<.001:return
 if f<=689:frame.draw(img or k,pose,alpha,level)
 else:frame.mesh(img or k,sail_mesh(k,f),pose,alpha,level)

# A narrow ribbon has real arclength. Integrate the centerline tangent out from the knot,
# then roll the two rims about it. Its UVs remain fixed as it catches and loses wind.
def woven(c,kind):
 sc=kind=='scarf'
 w=139 if sc else 261
 r=9.48 if sc else 17.8
 t='M-3.2 -9.58Q69.2 -9.58 139 -6.39L101.72 -.53L120.89 6.92Q56.45 8.52 -3.2 9.58Z' if sc else \
    'M-6 -18Q130 -18 261 -12L191 -1L227 13Q106 16 -6 18Z'
 fill(c,t,RED)
 with saved(c,clip=t):
  fill(c,t,gradient((0,-r,0,r),[0xff7025,0xf94122,0xe72a22,0xb7192d],[0,.41,.8,1]))
  if not sc:
   fill(c,'29 -24L69 -22L84 21L41 21Z',CREAM)
   fill(c,'106 -22L139 -22L153 21L121 23Z',0xa41f32)
   fill(c,'M172 -22Q210 -15 258 -18L265 -8Q210 -8 172 -22Z',0xffb742)
  else:
   fill(c,'15.44 -12.78L36.75 -11.71L44.74 11.18L21.84 11.18Z',CREAM)
   fill(c,'56.45 -11.72L74.03 -11.72L81.48 11.19L64.44 12.25Z',0xad2131)
   fill(c,'81 -14L84 -15L91 15L87 14Z',0xffc957)
   fill(c,'0 -13L35 -11L18 16L-6 14Z',0xa71a2d,.6)
  strokes(c,332,(-40,-r,w,r),196,0xff863e,(1,-.027),42,1.52,.38)
  strokes(c,49,(3,1,w,r),162,0x692030,(1,.035),28,1.84,.23)
  strokes(c,53,(-12,-r,w,4),55,CREAM,(1,.012),48,.74,.5)
  pen(c,t,0xffb94a,3.8,.78)
  pen(c,[(0,r-2),(w,r*.69-2)],0x962138,1.9,.45)
  pen(c,[(0,-r+1),(w,-r*.7+2)],0xffe6a3,1.1,.84)
  dust(c,321,w*.52,0,w*.45,r*.8,491,0xffbc41,.47,.72)
PLATES.update({
 'ensign':(lambda c:woven(c,'pennant'),(-10,-24,272,24),6.2,.36,.83,790),
 'twill':(lambda c:woven(c,'scarf'),(-12,-18,147,19),8.6,.24,.89,791)
})
@lru_cache(maxsize=2)
def knots(k):
 p=source(k)
 l,t,r,b=p.box
 sc=k=='twill'
 n=91 if not sc else 69
 x,y=np.meshgrid(np.linspace(l,r,n,dtype='f'),np.linspace(t,b,10,dtype='f'))
 q=np.empty((*x.shape,5),np.float32)
 q[:,:,2]=x;q[:,:,3]=y
 return x[0],y,q,(r-l)/(n-1)
def ribbon_mesh(k,f):
 sc=k=='twill'
 x,y,q,ds=knots(k)
 s=x/(139 if sc else 261)
 t=(f-721)/240*tau
 # At the fold cut, the same arclength and phase drive the two strips. Pressure then travels
 # into the new, shorter strip. The cloth catches its own frequency at the coat knot.
 own=(1-ease(f,909,938)*ease(f,986,945)) if sc else 0.
 p=2*t-.5+.5*own
 v=(7.3+1.25*own)*s-p
 strength=gust(f-11*own)
 peak=(smooth((f-905)/31)*smooth((1046-f)/29)*own if sc else smooth((f-772)/31)*smooth((878-f)/29))
 # Wind blows from mast toward wake. The crest travels away from its attachment.
 t0=-.01-.18*(1-strength)
 sag=.65*(1-strength)*(.4+s)
 theta=(t0+sag+.27*(1-strength)*np.cos(8*s)+
         (.34*(.48+s)*np.sin(v)+.27*s*np.sin(12.1*s-3*p+.9*own))*strength)
 theta+=peak*.22*np.sin(7*s-p*2)
 if sc:theta-=.13*own
 phi=(.16*np.sin(7.7*s-2*p)+.14*np.cos(10*s-p*2.5))*strength
 roll=(.76*np.sin(7.9*s-2*p+.61)+.31*np.cos(12.3*s-3.5*p))*(.14+.79*s)*strength
 tx=-np.cos(theta)*np.cos(phi)
 ty=np.sin(theta)*np.cos(phi)
 tz=np.sin(phi)
 def integrate(d):
  q=np.concatenate(([0],np.cumsum((d[1:]+d[:-1])*.5*ds)))
  return q-np.interp(0,x,q)
 px=integrate(tx);py=integrate(ty);pz=integrate(tz)
 # Centerline perpendicular and binormal rotated by the local twist.
 rx=np.sin(theta)*np.cos(roll)+np.cos(theta)*np.sin(phi)*np.sin(roll)
 ry=np.cos(theta)*np.cos(roll)-np.sin(theta)*np.sin(phi)*np.sin(roll)
 rz=np.cos(phi)*np.sin(roll)
 zz=pz+y*rz
 q[:,:,0]=px+rx*y-.2*zz
 q[:,:,1]=py+ry*y-.14*zz
 q[:,:,4]=np.clip(.91+.14*np.cos(roll)-.15*np.sin(roll)+.13*np.sin(phi)+.066*np.sin(theta)-.13*(1-np.cos(theta))-.00135*y,.7,1.18)
 return q
def flag(frame,pose,f,level=None):
 frame.mesh('ensign',ribbon_mesh('ensign',f),pose@Pose(-133,-594,1,-1),level=level)
 # Two turns of waxed thread fix the knot.
 with pose.save(frame.c):
  pen(frame.c,'M-137 -611L-127 -579',INK,2.1)
  pen(frame.c,'M-142 -603L-131 -606M-136 -585L-126 -588',CREAM,1.6)
def tail(frame,pose,f,level=None):
 frame.mesh('twill',ribbon_mesh('twill',f),pose@Pose(-23,-46),level=level)
def wind_guide(frame,f,a=1):
 t=move(f,688,769,p=1.53)
 if f<717:
  t=.297*move(f,688,718,p=1.28)
 else:t=.297+.703*move(f,718,769,p=1.46)
 x,y=907,316
 pin=out(f,680,694)
 release=ease(f,820,797)
 handle(frame.c,x,y,True,MOTION_INK,s=pin,a=a*release*ease(f,712,696))
 lead(frame.c,WIND_PATH,t,f-688,a=a*release,pressure=sin(pi*ease(f,762,779))**1.2)
if __name__=='__main__':
 for k in ['ensign','twill']:bake(k)

