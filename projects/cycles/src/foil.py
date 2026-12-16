"""Crisp letter contact. The three inks engage in the type, and disengage in the same order."""
from material import ONE,TRIGGER,FINAL,atlas,filename,bounds_of,BASE_SCALE
from plates import *
import cv2
cv2.setNumThreads(1)
LINEAR_BLUE=0xFF5864C9
PRESETS=[
 (0xFFDCE1FE,0xFF8290EC,0xFF15194D,0xFFEDEFFF),
 (0xFFCCD4FF,0xFF5867E0,0xFF151D56,0xFFCBD9FF),
 (0xFF616FDD,0xFF394691,0xFF222547,0xFFCCD6FF),
 (0xFFE6E9FF,0xFFACB5FE,0xFF333B8D,0xFFF9FAFF)]
def channel(c):
 return np.array(channels(c),'f4')*(1/255.)
def blend(a,b,f):
 if isinstance(f,np.ndarray) and f.ndim==2:f=f[...,None]
 return a+(b-a)*f
def fade(low,high,u):
 x=np.clip((u-low)/(high-low),0.,1.);return x*x*(3.-2.*x)
def convert(rgb,a):
 z=np.empty((*a.shape,4),np.uint8)
 z[:,:,:3]=np.uint8(np.round(rgb.clip(0.,1.)*255.))
 z[:,:,3]=np.uint8(np.round(a.clip(0.,1.)*255.))
 return sk.Image.fromarray(z,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kUnpremul_AlphaType)
@memo(12)
def pressfield(path,preset,bevel,depth,style):
 """Resolve specular gradients from the shape once. No posterized edges or stacked letters."""
 q=cv2.imread(str(path),cv2.IMREAD_COLOR).astype('f4')-127.5
 nx=q[:,:,2]/127.
 ny=q[:,:,1]/127.
 z=-q[:,:,0]/4.75
 h,w=z.shape
 ground,lit,shade,tint=map(channel,PRESETS[preset])
 yy=(np.arange(h,dtype='f4')[:,None]/h)
 xx=(np.arange(w,dtype='f4')[None,:]/w)
 # Analytic wedge falloff and a single soft reflection over the shaped face.
 front=blend(ground,lit,yy*.44+xx*.035)
 front=blend(front,tint,np.exp(-((xx*.91-yy*.23-.13)/.37)**2)*.73)
 u=fade(0.,bevel,z)
 p=1.-u
 angle=(nx*.48+ny*.81)*(-1 if style=='raise' else 1)
 edge=blend(shade,tint,np.clip(.4+.56*angle,.015,1.))
 edge+=np.exp(-((angle-.52)/.173)**2)[...,None]*np.array([.25,.25,.19],'f4')
 litline=fade(.06,.68,p)*np.clip(.24+angle*.6,.0,.93)
 face=blend(front,edge,fade(.08,.99,p))
 face=blend(face,channel(WHITE),litline*.4)
 a=fade(-.39,.39,z)
 if depth>.3:
  # Narrow pressed lip or a channel wall. Deep relief is visible only during engagement.
  du=abs(depth)*BASE_SCALE
  M=np.array([[1.,0.,.40*du],[0.,1.,.93*du]],dtype=np.float32)
  dis=cv2.warpAffine(z,M,(w,h),borderMode=cv2.BORDER_REPLICATE)
  if style=='raise':
   side=blend(shade,lit,np.clip(.1+nx*.35-ny*.22,.0,.7))
   span=fade(-.25,.8,dis)
   line=1.-fade(0.,2.34,abs(dis))
   side=blend(side,tint,line*.12)
   face=blend(side,face,a)
   a=np.maximum(a,span)
  else:
   k=fade(-1.1,.8,dis)
   wcol=blend(shade,lit,np.clip(.26+ny*.48+.11*nx,.06,.86))
   face=blend(wcol,face,k)
   face=blend(face,tint,np.exp(-((dis-.6)/1.44)**2)*.23)
 imprint=convert(face,a)
 return imprint
def printface(d,ink=ONE,preset=0,bevel=2.86,depth=1.6,style='raise',amount=1.):
 if amount<.002:return
 l,t,w,h=bounds_of(ink)
 stamp=pressfield(filename(ink),preset,bevel,depth,style)
 d.bitmap(stamp,l,t,w/BASE_SCALE,h/BASE_SCALE,amount)
def ridges(d,ink=ONE,travel=0.,pitch=12.,amount=.45,casting=1.):
 """Shallow lenticular grooves only in the letterface. White under normal light."""
 if amount<.001:return
 ph=travel*pitch
 # The broad source is moving across the shared point of contact.
 shine=grad(loc(travel*640.-350.,0.),loc(travel*640.+350.,0.),
  (0.,alpha(WHITE,0.)),(.24,alpha(WHITE,.08)),(.55,alpha(WHITE,.47)),(.60,alpha(PALE,.36)),
  (.76,alpha(WHITE,.17)),(1.,alpha(WHITE,0.)))
 stock=grad(loc(ph,0.),loc(ph+pitch,0.),(0.,0xFF495CC5),(.22,0xFF96ABFE),(.52,0xFFCCD8FC),
    (.78,0xFFECEFFD),(.89,0xFFF6F8FF),(.98,0xFF6978DB),(1.,0xFF495CC5),tile=sk.TileMode.kRepeat)
 with d.cut(ink.path):
  d.field(stock,amount)
  if casting>.001:
   # Three light sources carry the returning customer inks.
   shift=travel*510.
   for i,col in enumerate((A,B,C)):
    u=shift+(i-1)*180.
    r=94.
    d.field(grad(loc(u-r,0.),loc(u+r,0.),
        (0.,alpha(col,0.)),(.42,alpha(col,.73)),(.51,col),(.69,alpha(col,.68)),(1.,alpha(col,0.))),casting*.68)
  d.field(shine,amount)
def glint(d,ink=ONE,q=.0,a=1.,radius=210.):
 if a<.002:return
 with d.cut(ink.path):
  d.field(grad(loc(q-radius,0.),loc(q+radius,0.),(0.,alpha(WHITE,0.)),
    (.25,alpha(WHITE,.33)),(.53,alpha(WHITE,.94)),(.58,alpha(PALE,.74)),
    (.78,alpha(WHITE,.18)),(1.,alpha(WHITE,0.))),a)
def foil(d,ink=ONE,travel=.0,preset=0,bevel=3.,depth=2.,style='raise',amount=.5,casting=.5,shadow=.55):
 if shadow>.001:
  if style=='raise':
   with d.pose(1.3,depth+2.6):d.text(ink,0xFF131247,shadow*.5,blur=4.5)
   with d.pose(1.5,depth+1.):d.text(ink,0xFF0A0B1C,shadow*.4,blur=1.25)
  else:
   with d.pose(.2,1.3):d.text(ink,PALE,shadow*.5,blur=.53)
 printface(d,ink,preset,bevel,depth,style)
 ridges(d,ink,travel,12.5,amount,casting)
 glint(d,ink,travel*590.-60.,.78 if preset!=2 else .26)
def backing(d,base=LINEAR_BLUE,dark=False):
 col=color(base,BLACK,.37 if dark else .22)
 d.field(grad((130.,1190.),(1372.,-230.),(0.,col),(.58,base),(1.,color(base,WHITE,.14))))
def examples(d,f):
 p=int(f)
 ground=[LINEAR_BLUE,LINEAR_BLUE,0xFF374091,0xFF151737,0xFF0E101E,0xFF111429,0xFFBEC6FF,0xFFEEF1FF,0xFFBBC1EC]
 backing(d,ground[p],p in [2,3])
 foils=[
 (0,3.8,2.,'raise',.17,.09),
 (0,3.8,0.,'print',.48,.21),
 (3,1.8,0.,'print',.69,.48),
 (1,3.3,4.,'cut',.4,.09),
 (1,2.4,1.4,'raise',.68,.78),
 (3,2.8,1.5,'raise',.51,.49),
 (2,2.4,2.,'cut',.0,.0),
 (2,2.6,2.,'raise',.13,.14),
 (2,2.6,0.,'print',.34,.0)]
 foil(d,ONE,-.25+p*.03,*foils[p])
if __name__=='__main__':
 guard.budget(proj,10)
 for text in [ONE,TRIGGER,FINAL]:atlas(text)
 from stills import sheet
 sheet(examples,list(range(9)),'foil-study',555,3,1.29)
 d=Desk(1920);start=time.perf_counter();examples(d,5)
 print('native ms',round(1000.*(time.perf_counter()-start),1),flush=True)
 d.save('foil-detail.png')
