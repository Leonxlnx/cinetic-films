from hardware import *
from rig import *
from glass import *
from board import assemble
OPEN=[0,27,53,124,150,299]
TYPE=[205,213,220,228,237,245]
def mark_pose(f):
 f=float(f)
 t=f/27
 return Pose(lid=.32*t,az=165.-11.6*t,el=45.-8.8*t,width=152+30*out(t,0,1)+21*t,
             target=(5.-4*t,0.,2.+.9*t),roll=-4.1-9.3*t,focal=2.95,light=-.39-1.55*smooth(f,-4,31),aperture=32.)
def hinge_pose(f):
 t=(f-27)/26
 lid=.31+40.*(ramp(t,0,1)**1.537)
 return Pose(lid=lid,az=-79.+11.*t,el=1.61+5.23*t,width=111.+66.*t,
             target=(-148.,-1.+6.*t,-71.7+8.*t),roll=-14.4+5.87*t,focal=2.5,
             light=-.17-.33*t,power=smooth(f,34.,50.),aperture=31.-14.*t)
def opening(f):
 # First stroke trades the mechanical rise for the downward beat of the paired forewings.
 t=out(f,52.,95.,2.46)
 u=out(f,90.,148.,1.2)
 lid=40.4+(98.6-40.4)*t-.31*pulse(f,100.,6.)
 y=42.+43.7*out(f,52.,90.,3.)
 yaw=-4.6*(1.-t)+.34*u
 p=Pose(lid=lid,az=yaw,el=11.4-2.37*t-.53*u,width=577.-53*t-15*u,
        target=(0.,y,-38.-7.*t),roll=-1.87*(1.-t),light=1.72-.93*t-.32*u,power=.91+.09*t,
        focal=2.56,aperture=6.*(1-t),focus=-5.)
 spread=flow(f,53.,99.,2.12)
 lift=flow(f,93.,132.,2.07)
 angle=64.-56.*spread+13.8*lift
 m=Fly(.5,.536-.009*u,.682+u*.002,angle=angle,roll=-1.5*(1.-t)+.31*u,
       drive=.35*cos((f-62.)*.0674),lag=.123*sin((f-63)*.0785),pitch=-4.*(1.-t))
 return p,m
def key_pose(f):
 t=out(f,121.,146.,2.31)
 press=smooth(f,141.6,149.25)
 x,z=deck.layout['F4']
 return Pose(lid=98.6,az=-34.+8.9*t,el=31.4+10.2*t,width=103.-23.*t,
             target=(x+7.82*(1.-t),-.27*press,z+5.86-5.62*t),
             roll=-7.72+5.71*t,focal=2.23,aperture=42.,focus=2.47-1.85*t,
             key='F4',press=.732*press,light=-.56+t*.21)
def search_view(f):
 hit=out(f,150.,184.,3.8)**1.68
 glide=smooth(f,180.,231.)
 detail=flow(f,219.,251.,2.13)
 land=flow(f,262.,302.,1.71)
 w=470.+487.*hit-47.*glide+72.*detail-151.*land
 # The optical center of the loupe agrees with the angled F4 mark at the previous frame.
 x=475.716+259.284*hit-23.*glide+21.*detail-24.*land
 y=357.+5.17*(1.-hit)+4.*glide+57.*detail+6.*land
 return View(x,y,w)
def movement(f):
 if f<27:return mark_pose(f)
 if f<53:return hinge_pose(f)
 if f<124:return opening(f)[0]
 if f<150:return key_pose(f)
 return search_view(f)
def field(f,c,paper):
 paper.backdrop(c)
 show=out(f,150.,175.,2.33)
 n=sum(t<=floor(f) for t in TYPE)
 results=flow(f,217.,237.,1.8)
 age=(f-150.)/60 if n==0 else .19
 hit=pulse(f,281.2,2.18)+pulse(f,291.1,2.28)
 paper.spot(c,show=show,query='Morpho'[:n],results=results,age=age,focus=hit)
 if f>=242:
  arrive=flow(f,241.,282.,1.77)
  x=1348.-728.*arrive
  y=734.-272.*arrive-42.*sin(arrive*pi)
  pointer(c,x,y,23.5,hit)
def wallpaper(r):
 im=r.draw((Fly(x=-.093,y=1.129,span=1.946,angle=4.,roll=-7.,drive=.56),),time=1.6,top='D7EDFF',base='FBE5D9',shadow=False)
 return cv.GaussianBlur(im,(0,0),im.shape[1]/530.)
class Open:
 def __init__(self,width=1920,quality=2,context=None):
  self.w=width;self.h=round(width*9/16);self.q=quality
  self.rt=Product(width,4 if quality>1 else 2,context)
  self.ctx=self.rt.ctx
  w=1880 if width>1280 else 1280
  self.wi=Wings(w,round(w*.65),self.ctx,2 if quality>=3 else 1)
  self.paper=None;self.prev=-2
 def loadpaper(self):
  if not self.paper:
   file=assets/'paper.png'
   a=np.array(Image.open(file)) if file.exists() else wallpaper(self.wi)
   self.paper=Paper(a)
  return self.paper
 def vfx(self,f):
  if f<150:
   p=movement(f)
   if f<27:return self.rt.draw(p)
   if f<53:m=Fly(.5,.536,.675,angle=63.,pitch=-4.)
   elif f<124:m=opening(f)[1]
   else:m=opening(124.)[1]
   texture=self.wi.draw((m,),time=.9+(f-100.)*.0062,base='E4ECF3',gpu=True)
   texture.build_mipmaps()
   return self.rt.draw(p,texture)
  else:
   self.loadpaper()
   s,c=search_view(f).start(self.w,self.h)
   field(f,c,self.paper)
   return pixels(s)
def show():
 guard.budget(proj)
 rt=Open(960,2)
 times=[0,8,17,26,27,37,48,52,53,64,76,94,113,123,124,139,149,150,156,168,190,218,230,241,266,281,294,298]
 imgs=[]
 for j,f in enumerate(times):
  im=rt.vfx(f)
  imgs.append(im)
  if f in [17,37,76,113,139,150,168,241,281]:save(im,proof/f'key{f}.png')
  if len(imgs)==8 or j==len(times)-1:
   assemble(imgs,f'first{j//8}',536);imgs=[]
 print('Pass',guard.report(proj))
if __name__=='__main__':show()
