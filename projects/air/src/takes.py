from rig import *
from open_air import wallpaper
from finder import NAMES
from board import assemble
# Synthetic source material for Final Cut. Timing is in seconds of each underlying movie.
DUR=[5.,4.,3.,7.]
def stroke(t,phase=0.):
 u=tau*(.747*t+.076*sin(t*4.4)+phase)
 a=.5+.5*cos(u)
 return a**1.21,.776*sin(u),.111*sin(u+.46)
def subject(index,t,grade=1.,alone=False):
 t=max(.0,min(t,DUR[index]))
 if index==3:
  start=flow(t,.5,1.42)
  bloom=flow(t,1.55,2.50)
  hold=flow(t,2.54,4.92)
  close=flow(t,5.77,6.52)
  a,drive,lag=stroke(t-.64)
  sx=.5-.021*bloom+.013*hold+.007*sin(1.44*t)
  sy=.511+.03*sin(t*3.1)-.017*bloom+.013*hold
  z=.52-.088*bloom-.028*hold
  angle=26.*a+57.*(1.-start)*(1.-.63*a)+4.+36.*close
  return Fly(sx,sy,z,min(63.,angle),roll=-5+12.*sin(t*1.52)+8.*bloom-6.*hold,
             pitch=-5.4+7.*sin(t*1.34),yaw=4.2*sin(2.14*t),drive=drive,lag=lag)
 if index==2:
  p=out(t,0,1.92,2.31)
  start=1.-out(t,0.,.77,1.82)
  settle=flow(t,.57,1.48,1.76)
  return Fly(.079+.184*p-.263*start,.792+.046*p-.19*settle+.145*start,
             1.79-.58*p+.85*start-.09*settle,angle=11.+11.*p+9.4*start,
             roll=7.-18.*p+4.4*start,drive=.46*sin(p*3.15),lag=.04-.063*start)
 if index==0:
  a,drive,lag=stroke(t,.15)
  settle=out(t,50/60,1.93,2.67)
  lead=flow(t,.34,50/60,1.54) if not alone else 0
  sx=mix(.50,1.15-.306*settle+.011*sin(2.13*t),lead)
  sy=mix(.54,.764-.376*settle+.095*sin(t*1.54),lead)
  return Fly(sx,sy,mix(.469,.201+.007*sin(2.0*t),lead),angle=9.+a*38.,roll=27.+14.*cos(t*1.82),pitch=5.8*sin(t*2.2),yaw=5.53+3.*sin(t),drive=drive,lag=lag,color=1,depth=-.043,saturation=.54*grade)
 if index==1:
  a,drive,lag=stroke(t,-.273)
  settle=out(t,.75,1.54,2.36)
  lead=flow(t,.28,.75,1.47) if not alone else 0
  sx=mix(.506,-.139+.292*settle+.012*cos(t*1.735),lead)
  sy=mix(.507,.318+.204*settle+.11*sin(t*1.94),lead)
  return Fly(sx,sy,mix(.482,.208+.017*sin(2.07*t),lead),angle=6.+44.*a,roll=-22.-13.*sin(t*1.54),pitch=-4.*sin(3.2*t),yaw=-8.6+5.23*sin(2.01*t),drive=drive,lag=lag,color=3,depth=-.087)
def image(r,index,t,grade=1.,alone=False):
 # Aperture and camera are intrinsic to the rendered animation.
 m=subject(index,t,grade,alone)
 top=['FFFAF1','FFFEFE','F2F9FF','FAFCFF'][index]
 base=['F9EADF','ECE9F5','EAF1FD','DFEBF8'][index]
 return r.draw((m,),time=t*.34,top=top,base=base)
def build():
 guard.budget(proj)
 r=Wings(1920,1080,samples=2)
 images=[]
 for i,t in enumerate([.267,.236,.45,1.27]):
  a=image(r,i,t,alone=True)
  save(a,assets/(NAMES[i]+'.png'))
  images.append(a)
 for i in range(8):
  a=image(r,3,.43+i*.86)
  save(cv.resize(a,(512,288),interpolation=cv.INTER_AREA),assets/f'ql{i}.png')
  images.append(a)
 assemble(images,'plates',410)
 del images
 r=Wings(3280,2132,r.ctx)
 save(wallpaper(r),assets/'paper.png')
 print('Prepared',guard.report(proj))
@lru_cache(None)
def stills():
 return [skimage(np.array(Image.open(assets/(s+'.png')))) for s in NAMES]
@lru_cache(None)
def strips():
 return [skimage(np.array(Image.open(assets/f'ql{i}.png'))) for i in range(8)]
if __name__=='__main__':build()
