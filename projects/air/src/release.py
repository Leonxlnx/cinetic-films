from cut_motion import *
# One exact screen plane links the film-within-the-film to the return to physical hardware.
PULL=2035
EDGE=2175
RETURN=2250
HERO=2368
LOCKUP=2496
HOLD=2545
RELEASE_CUTS=[PRESENT,1875,EDGE,RETURN,HERO,2700]
RETURN_EVENTS=[(1800,'The finished project plays full screen'),(1875,'Cut on the wing stroke to the trimmed shot'),(1925,'Amber enters from the right'),
 (1980,'Pearl enters from the left'),(PULL,'The screen and the projected film share a single plane'),
 (EDGE,'Read the thickness of the display in profile'),(RETURN,'The rear aluminum catches the light'),(HERO,'Return to the finished artwork'),
 (2400,'The three butterflies fold on the guitar'),(2418,'The forewings fan open'),
 (2456,'A second softer stroke'),(LOCKUP,'MacBook Air with M5'),(HOLD,'The final chord rings over the composed view')]
def reveal(f):
 lid=101.2
 t=flow(f,PULL,2163.,1.61)
 show=out(f,PULL,2178.,1.5)
 v=smooth(f,PULL,2116.)
 bias=ramp(f,PULL,2175.)
 target0=lcd(lid,.5,.5)
 target=curve(target0,(.0,81.7,-38.),t)
 return Pose(lid=lid,az=21.4*t+4.7*bias**2,el=11.2-2.58*t+1.65*bias**2,width=290.08+256.72*t+20.6*bias**2,
  target=target,roll=1.3*sin(t*pi)+.21*bias*bias,focal=2.97-.36*t,
  aperture=3.*t,light=.72-.56*show,fit=.00001+.99999*v)
def profile(f):
 t=ramp(f,EDGE,RETURN)
 q=flow(f,EDGE-15.,RETURN+24.,1.43)
 a=out(f,EDGE-20.,RETURN+2.,2.34)
 return Pose(lid=101.2,az=63.+37.*q,el=7.1-3.78*q,width=568.-26.*a-7.*t,target=(0.,90.,-25.+8.*q),
   roll=1.94-.67*t-1.82*q,focal=3.-.37*t,light=.47-1.19*t,focus=-5.,aperture=7.,fit=1.)
def signature(f):
 t=ramp(f,RETURN,HERO)
 q=out(f,RETURN-6.,HERO+7.,1.88)
 a=flow(f,RETURN-37.,HERO+34.,1.36)
 return Pose(lid=101.2,az=108.+48.*q,el=6.9+10.1*a,width=551.+8.*t,
   target=(0.,88.,-12.-52.*t),roll=-1.87+2.42*a,focal=2.33+.47*a,
   light=-.87+1.5*t,aperture=11.-8.*a,focus=6.,rim=-1.93+3.32*t)
def poised(f,mode=1):
 start=HERO if mode==1 else 2418
 rise=out(f,start-4.,2529.,2.07)
 place=flow(f,start+19.,2523.,1.61)
 t=smooth(f,start,HOLD+2.)
 last=smooth(f,2520.,2701.)
 # As the chord rings the lens traces only 2.7 mm more of the product.
 return Pose(lid=101.2,az=(-24.6 if mode==1 else -17.9)*(1.-rise)-.27*(1.-t),
             el=10.4-2.2*rise+1.11*t+.21*last,width=614.+77.*place+2.7*last,
             target=(0.,93.7+24.3*place,-41.-1.*t),roll=-1.24*(1.-rise),
             focal=2.44+.43*t,light=.36+.23*t-.3*rise+.29*last,aperture=4.3*(1.-rise),focus=1.)
def beat(f):
 actors=film.models(234.)
 for j,m in enumerate(actors):
  # All three strokes use the guitar player's accents, with four frames of separation.
  offset=(0.,4.7,-3.5)[j]
  phase=f-offset
  e=1.-smooth(f,2476.,2514.)
  q=pulse(phase,2399.,18.)
  r=pulse(phase,2456.,16.)
  lead=q+.53*r
  velocity=(q*(phase-2399.)/13.+r*(phase-2456.)/19.)
  opened=(9.,23.,21.)[j]
  angle=mix(m.angle,mix(opened,62.,lead),e)
  y=.554+.82*(m.y-.5)
  yield replace(m,y=y+e*(-.021*lead+.004*velocity),angle=angle,
     drive=mix(m.drive,1.33*velocity,e),lag=mix(m.lag,.10*velocity+.045*lead,e),
     roll=m.roll+e*(2.5*lead-3.1*velocity),pitch=m.pitch+e*(3.3*velocity+5.4*lead))
@lru_cache(maxsize=12)
def lockup(width,wording='MacBook Air with M5'):
 a=width/1920
 h=round(280*a)
 s,c=surf(width,h)
 c.scale(a,a)
 text(c,wording,960.,158.,69.2,'18191A',2,.5,kern=-.038)
 im=pixels(s)
 return im
def title(plate,f):
 a=out(f,LOCKUP,HOLD,2.57)
 if not a:return plate
 # The only super is one line, over the object that the film has demonstrated.
 mask=lockup(plate.shape[1])
 # Move in the pre-multiplied plate so the final few tenths of a pixel settle smoothly.
 unit=plate.shape[1]/1920.
 top,bottom,left,right=[round(u*unit) for u in (74,195,499,1421)]
 dy=(1.-a)*9.*unit
 y=floor(dy)
 u=dy-y
 layer=mask[top:bottom,left:right].astype('f4')
 if u:layer=layer*(1.-u)+u*mask[top-1:bottom-1,left:right].astype('f4')
 portion=plate[y+top:y+bottom,left:right,:3]
 alpha=layer[:,:,3:4]*(a/255.)
 portion[:]=np.clip(portion*(1.-alpha)+layer[:,:,:3]*a+.5,0.,255.).astype('u1')
 return plate
class Release(Cut):
 def __init__(self,width=1920,quality=2,context=None):
  super().__init__(width,quality,context)
  self.full=None
  self.saved=None
 def photo(self,style=0):
  if self.saved and self.saved[0]==style:return self.saved[1]
  art=self.open.wi
  if style==2:
   actors=(Fly(.5,.53,.683,angle=9.,roll=-1.27,drive=.31),)
  else:
   frame=234 if style==0 else 369
   actors=tuple(replace(m,y=.554+.82*(m.y-.5)) for m in film.models(frame))
  tex=art.draw(actors,time=.9,base='E4EDF6',gpu=True)
  tex.build_mipmaps();self.saved=style,tex
  return tex
 def finale(self,f,angle=0,style=0):
  if f>=HERO:
   if f<2514:
    tex=self.open.wi.draw(tuple(beat(f)),time=.9,base='E4EDF6',gpu=True)
    tex.build_mipmaps()
    self.saved=None
   else:tex=self.photo(style)
   camera=poised(f)
   if angle:camera=replace(camera,az=(-20. if angle==1 else 17.))
   im=self.open.rt.draw(camera,tex)
   return title(im,f)
  if f>=RETURN:return self.open.rt.draw(signature(f))
  if not self.full:
   self.wings=None
   self.last=None
   self.full=Wings(self.w,self.h,ctx=self.ctx,samples=2 if self.q>=2 else 1)
  frame=min(374.,f-PRESENT)
  if f<PULL:return film.output_frame(self.full,frame)
  tex=film.output_frame(self.full,frame,gpu=True)
  tex.build_mipmaps()
  return self.open.rt.draw(profile(f) if f>=EDGE else reveal(f),tex)
 def sample(self,f):
  if f<PRESENT:return super().sample(f)
  return self.finale(f)
def study():
 guard.budget(proj)
 rt=Release(1152,2)
 times=[1800,1810,1839,1874,1875,1943,2003,2034,2035,2058,2079,2098,2125,2146,2174,2175,2202,2236,2249,2250,2272,2304,2342,2367,2368,2380,2407,2421,2460,2511,2610,2699]
 pictures=[]
 for j,f in enumerate(times):
  im=rt.sample(f)
  if f in [1800,2035,2125,2174,2236,2304,2460,2699]:save(im,proof/f'finish-{f}.png')
  print(f,guard.report(proj) if not j%12 else '',flush=True)
  pictures.append(im)
  if len(pictures)==8:
   assemble(pictures,f'finish{j//8}',536);pictures=[]
 for i in [0,1,2]:
  for style in [0,1,2]:
   pictures.append(rt.finale(2610.,i,style))
 assemble(pictures,'name-test',576)
 print('Checked',guard.report(proj),flush=True)
if __name__=='__main__':study()
