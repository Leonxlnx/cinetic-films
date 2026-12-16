"""From camera emulsion to inks and from a hot drop to a point of type."""
from paper import *
import vent
from functools import lru_cache as memo

BLUE=(0x101d29,0x1b2b35,0x233d48,0x385361,0x4f6971,0x728889,0xa2ada2,0xd7d5c0,0xf2e5cf,0xffeed9)
HOT=(0x7d3227,0xa33824,0xc9472a,0xe76530,0xff8c38,0xffc15c,0xffeba7,0xfff9d3)
CHALK=0xffeed5
STOCK=PAPER

def bgr(k):return (k&255,(k>>8)&255,k>>16)
@memo(8)
def steps(bounds,colors):
 lut=np.zeros((256,1,3),np.uint8)
 for i,k in enumerate(colors):
  lut[bounds[i]:,0,:]=bgr(k)
 return lut
def posterize(src):
 # Preserve the pattern of the original fissure even when contrast becomes ink.
 luma=cv.cvtColor(src,cv.COLOR_BGR2GRAY)
 luma=cv.GaussianBlur(luma,(3,3),.74)
 b,g,r=cv.split(src)
 t=cv.subtract(r,b)
 dark=cv.applyColorMap(luma,steps((0,13,24,33,45,56,70,89,116,170),BLUE))
 intensity=cv.addWeighted(g,.75,r,.25,0)
 hot=cv.applyColorMap(intensity,steps((0,74,89,111,134,168,204,231),HOT))
 lava=cv.max(cv.subtract(t,28),cv.subtract(intensity,135))
 # A translucent first pass and an opaque key over it.
 a=cv.convertScaleAbs(lava,alpha=9.)
 return mix(dark,hot,a),luma,t
def mix(lo,hi,matte):
 if matte.ndim==2:matte=cv.merge([matte,matte,matte])
 return cv.add(cv.multiply(lo,cv.bitwise_not(matte),scale=1/255),cv.multiply(hi,matte,scale=1/255))
@memo(3)
def paper_bg(w,h):
 empty=np.empty((h,w,3),np.uint8);empty[:]=bgr(STOCK)
 return empty
@memo(3)
def printmap(w,h):
 # The movement follows heat, then smoke, then the weight of the rock.
 rng=np.random.default_rng(763824)
 x=np.linspace(0,1,w,dtype=np.float32)[None,:]
 y=np.linspace(0,1,h,dtype=np.float32)[:,None]
 tooth=np.zeros((h,w),np.float32)
 for n,g in ((9,8.5),(19,5.2),(50,3.8),(137,2.1),(331,1.43)):
  sample=rng.normal(0,g,(max(3,n//2),n)).astype('float32')
  tooth+=cv.resize(sample,(w,h),interpolation=cv.INTER_CUBIC)
 # Push a narrow ridge up through the emission and around the clouds.
 field=255*(.61-abs(x-.64)*.62-abs(y-.55)*.32)+tooth
 retreat=255*(1.-y*.76-abs(x-.52)*.31)-tooth*.9
 return np.clip(field,0,255).astype('uint8'),np.clip(retreat,0,255).astype('uint8')
@memo(3)
def matte(amount,softness):
 lo=(1.-amount)*(255+softness)-softness
 u=np.clip((np.arange(256,dtype=np.float32)-lo)/softness,0,1)
 return np.uint8(255*u*u*(3-2*u))
def printprocess(raw,f):
 if f<95:return raw
 h,w=raw.shape[:2]
 litho,luma,hot=posterize(raw)
 enter,exit=printmap(w,h)
 t=progress(f,95,160)
 if t<1:
  u=cv.addWeighted(enter,.93,luma,.31,0)
  u=cv.addWeighted(u,1,hot,.45,0)
  m=cv.LUT(u,matte(t,33))
  litho=mix(raw,litho,m)
 if f>149:
  # Undercut the sky from its actual luminance boundaries, leaving a serrated
  # edge and some metal at the foot until the last puff of gas dissipates.
  release=progress(f,149,222)
  wght=cv.addWeighted(exit,.94,luma,.41,0)
  wght=cv.addWeighted(wght,1.,hot,-.21,0)
  erase=cv.LUT(wght,matte(release,12))
  fiber=cv.LUT(wght,matte(max(0,release-.052),16))
  # A single thin rub of graphite along the departing edge.
  under=cv.addWeighted(erase,1.-step(f,212,222),fiber,-(1.-step(f,212,222)),0.)
  ash=paper_bg(w,h)
  litho=mix(litho,ash,erase)
  key=cv.LUT(wght,matte(max(0,release-.003),6))
  edge=cv.subtract(erase,key)
  # Hue in the paper tooth is inherited from the interrupted cloud.
  b,g,r=cv.split(litho)
  litho=cv.merge([cv.addWeighted(b,1.,under,-.12,0),cv.addWeighted(g,1.,under,-.097,0),cv.addWeighted(r,1.,edge,-.12,0)])
 return litho

@memo(16)
def title_grid(z=77):
 s='How high?'
 wt=452;tr=-1.24
 _,ox,oy,_,_=laid(s,960,545,z,wt,tr)
 x=ox+tw('How high',z,wt,tr)+tr
 _,_,_,bb,_=laid('?',0,0,z,wt,tr,0,True)
 # Figtree's question mark dot is optically a little to the left of the bowl.
 _,(l,t,r,d),_=lettering('?',z,wt,tr)
 return ox,oy,x+(l+r)*.5-.0278*z,oy-.039*z
def partial(c,s,x,y,z,k,wt,tr,alpha=1,up=None,below=None):
 b,(l,t,r,d),_=lettering(s,z,wt,tr)
 c.save()
 if up is not None:clip(c,x+l-1,up,r-l+2,300)
 if below is not None:clip(c,x+l-1,below-300,r-l+2,300)
 c.drawTextBlob(b,x,y,ink(k,alpha))
 c.restore()
def inquiry(c,f):
 if f<170:return
 z=77;wt=452;tr=-1.24
 ox,oy,dx,dy=title_grid()
 # The first word opens under the upper edge, the next one rises vertically
 # to finish the sentence and its mark seats on the hot final point.
 for j,(a,b,begin,end,off) in enumerate([(0,3,170,201,43),(4,8,180,210,76),(8,9,192,218,23)]):
  cut=step(f,begin,end,soft)
  if not cut:continue
  t=step(f,begin,end,out)
  u=step(f,277-j*5,302-j*4)
  text='How high?'
  x=ox+(tw(text[:a],z,wt,tr)+tr if a else 0)+u*[-29,0,10][j]
  v=oy+off*(1-t)-u*[58,67,46][j]
  c.save()
  clip(c,ox-120,oy-z*.91,570,z*1.27)
  partial(c,text[a:b],x,v,z,INK,wt,tr,cut*(1.-u),below=(v-z*.15) if j==2 else None)
  c.restore()
def heading(c,f):
 # In the negative space left by the plume.
 for off,txt,y,z,wt,k in ((0,'Kīlauea',213,68,470,CHALK),(15,'January 22, 2025',274,29,444,0xfff1de)):
  q=step(f,9+off,28+off,out)
  v=step(f,98+off*.4,119+off*.4,soft)
  if q<=0 or v>=1:continue
  base=lerp(y+21,y,q)-v*16
  c.save()
  clip(c,640,y-z*.79,640,z*1.48)
  label(c,txt,960,base,z,k,wt,-.41 if off else -.97,a=math.sqrt(q)*(1-v))
  c.restore()
def charcoal(c,f):
 # A few later-thrown fragments retain their momentum when the image goes to ink.
 if f<=140 or f>=269:return
 t=(f-155)/60
 for i in range(52):
  phase=math.cos(47.6*i)
  x=1220+(i%7-3)*20+79*t*(i%9-5)+t*t*(51+19*phase)
  y=576+88*phase-(508+273*sin(11.1*i))*t+290*t*t
  drift=step(f,145,176)*step(269-f,1,54)
  if not (y>24 and y<1027 and x>123 and x<1860): continue
  fade=unit((1027-y)/193)
  q=drift*fade*(.37+.53*(i%17/17))
  q*=.5+.5*unit((abs(x-961)+abs(y-539)-120)/47)
  dx=79*(i%9-5)+2*t*(51+19*phase)
  dy=-(508+273*sin(11.1*i))+580*t
  line(c,x,y,x-.007*dx,y-.007*dy,[BURNT,LAVA,0xe38253,0x9a583b][i%4],1.3+.89*(phase+1),q)
def drop_position(f):
 ox,oy,dx,dy=title_grid()
 if f<221:
  p=progress(f,118,221)

  return arc(p,(1215,634),(1298,-196),(dx,dy))
 if f<=276:return dx,dy
 return arc(step(f,276,330,soft),(dx,dy),(1163,577),(1278,531))
def pearl(c,f):
 if f<118:return
 x,y=drop_position(f)
 lx,ly=drop_position(f-.55)
 a=step(f,118,134)
 d=key(f,(118,2.9),(155,6.12),(191,7.36),(221,4.76),(270,4.76),(330,6.1))
 glow=step(f,117,129)-step(f,147,180)
 for gain,alpha in ((5.,.043),(3.,.13),(1.72,.27)):
  if glow>0:ring(c,x,y,d*gain,0xff4a12,a*glow*alpha)
 k=lerpk(0xffbb4a,LAVA,step(f,135,174))
 line(c,lx,ly,x,y,k,2*d,a)
 if glow>0:line(c,lx*.27+x*.73,ly*.27+y*.73,x,y,0xffe6a3,d*.92,glow)
@memo(3)
def developed(idx,w,full=None):
 # A camera exposure can cover two or three 60 Hz samples. The film treatment
 # and ash are evaluated every output position above this stationary plate.
 return vent.image(idx,0,1.094,.53,.487,w,1.,0.,.87,0.,full)
def original(c,f,w=1920,full=None):
 if f<222:
  idx=106+int(f*25/60+1e-6)
  z=1.094;x=.53;y=.487
  raw=developed(idx,w,full)
  litho=printprocess(raw,f)
  draw(c,litho,0,0,1920,1080)
  heading(c,f)
  vent.ash(c,f+517,z,x,y,1.-step(f,134,182),lens=.16)
 else:
  paper(c)
 charcoal(c,f)
 inquiry(c,f)
 if f<=330:pearl(c,f)
if __name__=='__main__':
 guard.budget(R,10)
 f=int(sys.argv[1]) if len(sys.argv)>1 else 140
 s,c,im=canvas(1280,720)
 original(c,f,1280,False)
 print(title_grid())
 print(store('ink-%04d.jpg'%f,im,98))


