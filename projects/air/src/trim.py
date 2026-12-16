from gallery_motion import *
from quicklook import TRIM_X,TRIM_Y,LEFT,TOP,HBAR,TRACK,DONE_X,DONE_Y
# Seven seconds of source, two decisions. The rescued first and last instants are also the live source for Final Cut.
ENTER=522
ON=566
EDIT_START=600
EDIT_END=712
DONE=824
RETURN=838
TAKE=908
EVENTS=[
 (522,'Move toward Trim'),(562,'Choose Trim in Quick Look'),(ON,'Quick Look opens the yellow trimming bar'),
 (EDIT_START,'Pick up the first yellow handle'),(654,'Release at 1 second'),
 (EDIT_END,'Pick up the last yellow handle'),(769,'Release at 6 seconds'),
 (DONE,'Choose Done'),(RETURN,'After saving, the duration in Finder is five seconds')]
def trim_info(f):
 # In and out points are the result of holding the respective yellow handle.
 k1=.87*flow(f,603.,638.,1.665)+.13*flow(f,626.,652.,1.27)
 k2=.78*flow(f,715.,749.,1.806)+.22*flow(f,731.,767.,1.66)
 start=k1/7.
 end=1.-k2/7.
 time=(max(0,f-459.)/60 if f<ON else (ON-459.)/60 if f<EDIT_START else start*7. if f<EDIT_END else end*7.)
 return start,end,time
def follow(f,a,b,A,B,arch=0.,speed=1.8):
 p=flow(f,a,b,speed)
 x,y=curve(A,B,p)
 return x,y+arch*sin(pi*p)
def trim_cursor(f):
 a,b,_=trim_info(f)
 icon=(TRIM_X-3.,TRIM_Y-3.)
 left=(LEFT+TRACK*a+2.,TOP+HBAR*.5-5.)
 right=(LEFT+TRACK*b-8.,TOP+HBAR*.5-5.)
 confirm=(DONE_X-6.,DONE_Y-4.)
 if f<ON:
  x,y=follow(f,ENTER,561.,(854.,757.),icon,-61.,1.67)
  return x,y,pulse(f,563.,2.29)
 if f<654:
  x,y=follow(f,568.,599.,icon,left,-46.,1.61)
  return x,y,smooth(f,599.5,603.)
 if f<769:
  x,y=follow(f,657.,711.,left,right,-47.,1.64)
  return x,y,1.-smooth(f,654.,658.)+smooth(f,711.,715.)
 if f<RETURN:
  x,y=follow(f,773.,823.,right,confirm,-41.,1.57)
  return x,y,1.-smooth(f,769.,773.)+pulse(f,825.,2.51)
 x,y=follow(f,864.,906.,(1198.,455.),(THUMBS[3][0]+2.,THUMBS[3][1]-3.),37.,1.84)
 return x,y,smooth(f,907.,910.)
def framing(f):
 if f<550:
  q=flow(f,524.,550.,1.89)
  return View(740.+246.*q,478.-237.*q,1305.-828.*q)
 if f<571:
  p=out(f,550.,575.,1.91)
  return View(986.+5.*p,241.+3.*p,477.-43.*p)
 if f<608:
  p=out(f,569.,602.,2.23)
  return View(733.,475.+11.*p,1283.-126.*p)
 if f<659:
  k=out(f,607.,648.,2.18)
  a,_,_=trim_info(f)
  return View(527.+46.*k+TRACK*a*.33,674.-6.*k,474.+23.*k)
 if f<720:
  # The lens follows the pointer along the same timeline between grips.
  p=flow(f,658.,716.,1.65)
  return View(610.76+298.24*p,668.+6.*p-31.*sin(pi*p),497.+109.*p+112.*sin(pi*p))
 if f<773:
  s=out(f,719.,769.,1.61)
  return View(909.-25.*s,674.+12.*s,606.-76.*s)
 if f<807:
  k=out(f,770.,810.,2.6)
  return View(747.+61.*k,485.-16.*k,1182.-58.*k)
 if f<RETURN:
  k=out(f,806.,831.,2.27)
  return View(1078.-3.*k,270.-33.*k,355.-86.*k)
 t=smooth(f,838.,886.)
 q=flow(f,864.,910.,1.6)
 return View(1172.+11.*t-284.*q,368.+19.*t+310.*q,531.-16.*t+171.*q)
def clipping(c,paper,still,f):
 a,b,t=trim_info(f)
 hand_a=smooth(f,600.,605.)*(1.-smooth(f,654.,660.))
 hand_b=smooth(f,712.,717.)*(1.-smooth(f,769.,775.))
 preview(c,still,strip=takes.strips() if f>=ON else None,progress=t/7.,
     inpoint=a,outpoint=b,paper=paper.fog,play=f<ON,press=pulse(f,563.,2.71),
     handling=hand_a+hand_b,active=int(f>=EDIT_END),hover=smooth(f,552.,558.),
     done=pulse(f,825.,3.41),unfold=out(f,565.,579.,2.62),prepared=True)
def trim_frame(rt,f,view=None,slate=False):
 paper=rt.open.loadpaper()
 v=view or framing(f)
 s,c=v.start(rt.w,rt.h)
 if f<RETURN:
  overlay(c,glass_desktop(paper,2 if rt.w>1200 else 1),0.,0.,1470.,956.)
  a,b,t=trim_info(f)
  still=rt.play(3,t)
  clipping(c,paper,still,f)
 else:
  paper.backdrop(c)
  finder(c,takes.stills(),3,paper.fog,0.,True)
 x,y,z=trim_cursor(f)
 pointer(c,x,y,23.2,z)
 return pixels(s)
class Trim(First):
 def __init__(self,width=1920,quality=2,context=None):
  super().__init__(width,quality,context)
  self.last=None
 def play(self,index,t,alone=False):
  key=(index,round(t,6),alone)
  if self.last and self.last[0]==key:return self.last[1]
  im=super().play(index,t,alone)
  self.last=(key,im)
  return im
 def sample(self,f):
  if f<ENTER:return super().sample(f)
  return trim_frame(self,f)
def study():
 guard.budget(proj)
 rt=Trim(960,2)
 times=[522,536,549,550,562,566,571,582,599,607,608,623,642,654,658,659,676,703,712,720,744,764,772,773,794,806,807,821,836,838,862,876,894,907]
 imgs=[]
 for j,f in enumerate(times):
  t0=time.perf_counter()
  im=rt.sample(f);t1=time.perf_counter()
  print(f,round(t1-t0,3),guard.report(proj) if not j%12 else '',flush=True)
  imgs.append(im)
  if f in [562,584,623,744,838]:save(im,proof/f'trim-{f}.png')
  if len(imgs)==8 or j==len(times)-1:
   assemble(imgs,f'trim{j//8}',536);imgs=[]
if __name__=='__main__':study()
