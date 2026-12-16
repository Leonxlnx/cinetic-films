"""A short editorial insert, away from the chat. The rendered clast is illustrative.

The backdrop is deliberately out of focus. A single incandescent fragment is
ray traced against it and surrounded by a moving field of smaller spray. This
is a close view of the material, never a size reference or a camera measurement.
"""
from paper import *
from sheet import span,stem
import vent
from origin import posterize
START=861
END=967
@memo(1)
def flow_texture():
 rng=np.random.default_rng(597238)
 layers=[]
 for j in range(3):
  target=np.zeros((600,600),np.float32)
  for n,a in zip((6,12,24,48,96,178,302),(.54,.46,.39,.272,.24,.192,.14)):
   vals=rng.standard_normal((n,n)).astype('float32')
   target+=cv.resize(vals,target.shape,interpolation=cv.INTER_CUBIC)*a
  layers.append(target)
 return layers
@memo(3)
def raygrid(res=320):
 x=np.linspace(-1.61,1.61,res,dtype=np.float32)
 return np.meshgrid(x,x)
def rot_x(a):
 c=cos(a);s=sin(a)
 return np.float32([[1,0,0],[0,c,-s],[0,s,c]])
def rot_z(a):
 c=cos(a);s=sin(a)
 return np.float32([[c,-s,0],[s,c,0],[0,0,1]])
def rot_y(a):
 c=cos(a);s=sin(a)
 return np.float32([[c,0,s],[0,1,0],[-s,0,c]])
def tile(src,u,v):return cv.remap(src,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
@memo(2)
def ramp(values,colors):
 lut=np.zeros((256,1,3),np.uint8)
 for j in range(3):
  lut[:,0,j]=np.interp(np.arange(256),values,[(k>>(8*j))&255 for k in colors])
 return lut
def matte_spatter(d,hot,tex1,tex2,shade,edge,rim):
 # Cooling rind fractures in thin channels. A little cobalt sky remains in
 # the specular response at grazing angles. The lit core stays incandescent.
 t1=.09*tex1+.06*tex2
 layer=np.clip((hot+t1-.31)*4.8,0,1)
 crack=np.maximum(.0,1-np.abs(tex2-.12*tex1)*14.)**1.25
 cold=.07+.074*shade+.085*edge+.031*tex2
 molten=.52+hot*.33+.09*shade+.07*tex1+.07*tex2+.13*edge
 exposed=np.clip(cold + (molten-cold)*(layer+(1-layer)*crack*.62),0,1)
 lum=(exposed*255).astype(np.uint8)
 mat=cv.applyColorMap(lum,ramp((0,20,45,68,85,110,148,185,215,235,255),(0x150f0e,0x231813,0x522117,0x87241a,0xc53318,0xed4515,0xff6918,0xff922a,0xffb946,0xffd972,0xffeeae)))
 spec=(rim*(1.-layer)*(.77+.21*tex1)*.52).clip(0,1)*255
 mat=cv.add(mat,cv.merge([spec,spec*.73,spec*.56]).astype(np.uint8))
 mg=np.minimum(1.,np.maximum(0,(.044-d)*43.))
 img=cv.merge([mat[:,:,0],mat[:,:,1],mat[:,:,2],np.uint8(mg*255)])
 return img
@memo(2)
def clast(f,res=304):
 t=(f-START)/60
 gridx,gridy=raygrid(res)
 # The lens is fixed, the clast turns in three axes. Transform world-space
 # rays to a tracked body frame before evaluating the molten envelope.
 m=rot_y(.36+t*1.35)@rot_x(-.69+.87*t)@rot_z(.54-1.6*t)
 m[0,:]/=1.24;m[1,:]/=.834;m[2,:]/=.763
 # Remove only empty margins. The projected ellipsoid, its deformation
 # allowance and a five-sample guard area remain on the same sampling grid.
 extent=np.linalg.norm(np.linalg.inv(m),axis=1)*1.24
 pad=np.maximum(0,((1.61-extent)*((res-1)/3.22)).astype(int)-5)
 roi=(slice(pad[1],res-pad[1]),slice(pad[0],res-pad[0]))
 x=gridx[roi];y=gridy[roi]
 p=(x*m[0,0]+y*m[0,1],x*m[1,0]+y*m[1,1],x*m[2,0]+y*m[2,1])
 z=np.full_like(x,1.39)
 for j in range(21):
  u=p[0]+m[0,2]*z
  v=p[1]+m[1,2]*z
  w=p[2]+m[2,2]*z
  # The body has a thicker leading end and an irregular breaking tail.
  body=np.sqrt(u*u+(1+.23*u)*v*v+(1.+.129*u)*w*w)
  radius=.947+.062*np.sin(4.65*u-3.1*v+.38*t)*np.cos(5.5*w+1.7*u)
  radius+=.042*np.sin(8.13*v+7.86*w-2.94*u+.42*t)
  radius+=.019*np.cos(16.32*u+11.41*v+7.91*w+1.7*np.sin(7.13*v+3.46*u))
  radius+=.008*np.sin(24.75*v-19.1*w-9.78*u+1.5*np.cos(13.2*w+5.23*u))
  d=body-radius
  if j!=20:z-=np.clip(d*.635,-.075,.237)
 # Procedural three-dimensional thermal flow, sampled from three orthogonal
 # projections. There is no seam visible on the turning solid.
 a,b,c=flow_texture()
 tu=300+u*194;tv=300+v*194;tw=300+w*194
 p1=tile(a,tu,tv);p2=tile(b,tw,tu);p3=tile(c,tv,tw)
 wss=tile(a,tu*2.35+53*p2,tw*2.96+31*p1)
 tex1=(p1*.54+p2*.44+p3*.39)
 tex2=wss*.4+tile(b,tu*4.3,tw*4.55)*.32+tile(c,tv*3.1+41*p1,tu*3.17)*.37
 raised=z+.014*tex2+.007*p3
 dy,dx=np.gradient(raised*(res/3.22))
 norm=np.sqrt(1+dy*dy+dx*dx)
 nx=-dx/norm;ny=-dy/norm;nz=1./norm
 shade=np.maximum(0.,-.41*nx+.72*ny+.55*nz)
 edge=np.power(1-nz,1.4)
 reflection=np.maximum(0.,-.46*nx-.61*ny+.645*nz)**26
 rind=.478+.233*tex1+.139*np.cos(4.6*u+2.86*v+2.19*w-.77*t)+.213*ny
 result=np.zeros((res,res,4),np.uint8)
 result[roi]=matte_spatter(d,rind,tex1,tex2,shade,edge,reflection)
 return result
def haze(f,w,full=None,style=0):
 i=203+int((f-START)*25/60)
 # A field of actual episode 5 colour, with natural time variation.
 keyw=min(640,w)
 src=vent.plate(i,1.712,.47,.495,keyw,full=False)
 shot=vent.grade(src)
 blur=cv.resize(shot,(124,70),interpolation=cv.INTER_AREA)
 blur=cv.GaussianBlur(blur,(0,0),2.6 if style==0 else .7)
 under=cv.addWeighted(blur,.29 if style==0 else .43,np.zeros_like(blur),0,2)
 # Remove the yellow-green cast of a defocused clipped lamp, retaining the
 # real time-varying warm reflection against the cold cloud.
 b,g,r=cv.split(under)
 heat=cv.subtract(r,b)
 g=cv.addWeighted(g,1.,heat,-.39,0.)
 r=cv.addWeighted(r,1.,heat,.23,0.)
 under=cv.add(cv.merge([b,g,r]),(14,9,3,0))
 expanded=cv.resize(under,(w,round(w*9/16)),interpolation=cv.INTER_CUBIC)
 return expanded
@memo(1)
def debris():
 rng=np.random.default_rng(624158)
 n=678
 x0=rng.normal(1253,173,n)
 vx=rng.normal(-87,152,n)
 height=rng.uniform(151,1195,n)
 launch=rng.uniform(0,2.1,n)
 lifetime=rng.uniform(1.3,2.84,n)
 depth=rng.random(n)**3
 size=rng.lognormal(.26,.64,n)
 rot=rng.uniform(-pi,pi,n)
 phase=rng.random(n)
 return x0,vx,height,launch,lifetime,depth,size,rot,phase
def trail(c,f,front=False):
 x0,vx,height,launch,lifetime,depth,size,rot,phase=debris()
 t=((f-START)/60+launch)%3.34
 a=t/lifetime
 x=x0+(vx*(1+.35*depth)+7*np.cos(6.*a+rot))*t
 y=1143-height*4*a*(1-a)
 dy=height*4*(2*a-1)/lifetime/60
 r=size*(.81+depth*2.43)
 fit=((depth>.825) if front else (depth<=.825))&(y>-50)&(y<1133)&(x>112)&(x<1970)
 for j in np.nonzero(fit)[0]:
  b=.29+.5*phase[j]+.105*cos(12*t[j]+rot[j])
  b*=1.-.94*unit((1.-((x[j]-654)/285)**2-((y[j]-526)/211)**2)*1.5)
  if b<.01:continue
  if front:
   z=r[j]*(1.+depth[j]*.5)
   for q,o,k in [(1.26,.072,0xff4013),(1,.14,0xff5818),(.74,.215,0xffb245)]:
    ring(c,x[j],y[j],q*z,k,o*b)
  else:
   length=max(1,r[j]*1.4)
   dx=(vx[j]/60)*.39+cos(rot[j]+2.1*t[j])*length
   line(c,x[j],y[j],x[j]-dx,y[j]-dy[j]*.42,0xff5616 if phase[j]<.5 else 0xff8a30,float(r[j]),b)
   if r[j]>1.68:
    line(c,x[j],y[j],x[j]-dx*.6,y[j]-dy[j]*.13,0xffcc79,float(r[j]*.6),b*.8)
def focal(c,f,width,style):
 p=progress(f,START,END)
 # The high point of the flight comes a little before the change of focus.
 x,y=arc(p,(914,685),(1505,102),(964,717))
 q=math.sin(pi*p)
 width1=(103+337*q)*(1-.17*style)
 res=448 if width>1200 else 224
 body=clast(round(f,3),res)
 # A narrow diffusion pass on highlights. Dark flakes do not glow.
 glow=cv.multiply(body[:,:,2],body[:,:,3],scale=1/255)
 glow=cv.resize(glow,(89,89),interpolation=cv.INTER_AREA)
 haze=cv.GaussianBlur(glow,(0,0),6.)
 halo=cv.merge([np.full_like(haze,20),np.full_like(haze,79),np.full_like(haze,255),np.uint8(haze*.49)])
 draw(c,halo,x-width1*.5,y-width1*.5,width1,width1)
 draw(c,body,x-width1*.5,y-width1*.5,width1,width1)
def engraved(c,f,style=0):
 # The type describes an archived event. The photograph is not used as a ruler.
 ink1=0xffeed9
 soft1=0xcabdab
 faint=0x9b775e
 hot=0xff9967
 x=651
 z=72.
 y=531.
 appear=step(f,START-7,START+22,out)
 leave=step(f,END-9,END+5)
 a=appear*(1-leave)
 if a<=0:return
 n=41
 w=535.
 origin=x-w*.5
 progress1=step(f,START-6,START+77,soft)
 first=step(f,START+1,START+31,out)
 for i in range(42):
  v=unit((progress1-i/n+.043)*23)
  if not v:continue
  tx=origin+w*(i/n)
  full=i==0 or i==n
  d=29 if full else (17 if not i%5 else 8.3)
  hue=hot if full else faint
  stem(c,tx,y+149,lerp(y+149,y+149-d,v),1.9 if full else 1.56,hue,a*v)
 span(c,y+149,origin,origin+w*progress1,1.16,faint,a)
 if f<END-5:
  pos=origin+w*progress1
  ring(c,pos,y+149,3.8,hot,a*first)
 label(c,'Episode 5',x,y-93+10*(1-appear),33,soft1,468,-.17,a=a)
 label(c,'41 m',x,y+25*(1-appear),z,ink1,455,-1.,a=a)
 label(c,'Approximate peak',x,y+72+11*(1-appear),30,soft1,441,-.28,a=a)
def insert(c,f,width,full=None,style=0):
 field=haze(f,width,full,style)
 draw(c,field,0,0,1920,1080)
 trail(c,f)
 if style<2:focal(c,f,width,style)
 trail(c,f,True)
 engraved(c,f,style)
def paint(c,f,w=1920,variant=0,full=None,seed=0):
 insert(c,f,w,full,seed)


