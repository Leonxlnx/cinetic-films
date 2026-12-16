"""Plate reading, grading, matte, and 2.5D scoria.

Indices are absolute camera frames. Images are display-encoded BGR except
for the short-lived BGRA Skia surfaces. Keep processing shot local.
"""
from studio import *
import subprocess as sp
from collections import OrderedDict
NATIVE=False
class Camera:
 def __init__(self):
  self.idx=-1
  self.proc=None
  self.cache=OrderedDict()
 def reset(self):
  if self.proc is not None:
   try:self.proc.terminate()
   except OSError:pass
   self.proc.stdout.close()
   self.proc.wait()
   self.proc=None
 def __call__(self,i):
  if i in self.cache:return self.cache[i]
  if self.proc is None or i<self.idx or i-self.idx>36:
   self.reset()
   self.proc=sp.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-ss','%.6f'%(i/25),'-i',str(R/'plates/ep05.mp4'),'-an','-filter_threads','1','-vf','scale=iw:ih:in_color_matrix=bt709:out_range=full','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=sp.PIPE)
   self.idx=i
  while i>=self.idx:
   b=self.proc.stdout.read(3840*2160*3)
   if len(b)!=3840*2160*3:raise IOError('4K decode at %d'%self.idx)
   img=np.frombuffer(b,dtype=np.uint8).reshape((2160,3840,3))
   self.cache[self.idx]=img
   if len(self.cache)>4:self.cache.popitem(last=False)
   self.idx+=1
  return self.cache[i]
camera4=Camera()
@memo(14)
def proxy(i):return cv.imread(str(R/'plates/small'/('%03d.jpg'%i)))
def plate(i,zoom=1,x=.5,y=.5,width=1920,full=None):
 i=max(0,min(749,int(i+.0001)))
 raw=(camera4 if (NATIVE if full is None else full) else proxy)(i)
 h,w=raw.shape[:2];height=round(9*width/16)
 scale=zoom*width/w
 left=max(0,min(1-1/zoom,x-.5/zoom))
 top=max(0,min(1-1/zoom,y-.5/zoom))
 # affine crop at subpixel precision, with box prefilter below half rate
 if scale<=.50001:
  ratio=4 if scale<.26 else 2
  raw=cv.resize(raw,(w//ratio,h//ratio),interpolation=cv.INTER_AREA)
  scale*=ratio;w//=ratio;h//=ratio
 matrix=np.float32([[scale,0,(.5-w*left)*scale-.5],[0,scale,(.5-h*top)*scale-.5]])
 return cv.warpAffine(raw,matrix,(width,height),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
# A single look. Shadows separate into indigo and steel. Reds roll gently to warm white.
knots=[0,12,24,32,40,52,66,82,104,133,164,203,231,247,255]
curves=np.array([
 [4,7,13,20,29,44,63,86,117,148,174,205,225,238,245],
 [3,5,8,11,17,28,44,62,90,121,150,185,208,223,236],
 [2,3,5,7,10,16,24,39,65,112,159,208,238,250,255]],np.float32)
MIX=np.float32([[1.05,.17,-.22],[-.10,1.08,.02],[-.025,-.105,1.13]])
@memo(1)
def transform():
 from scipy.interpolate import PchipInterpolator
 return PchipInterpolator(knots,curves,axis=1)(np.arange(256)).T.astype('float32')
@memo(256)
def grade_lut(amount):
 v=np.clip(np.rint(transform()*amount+np.arange(256)[:,None]*(1-amount)),0,255).astype('uint8')
 return v.reshape(256,1,3)
def grade(raw,amount=1.,warm=1.):
 if not amount:return raw
 p=amount
 mix=np.eye(3,dtype=np.float32)*(1-p)+MIX*p
 t=cv.LUT(cv.transform(raw,mix),grade_lut(round(amount,4)))
 if warm<.99999:
  gray=cv.cvtColor(t,cv.COLOR_BGR2GRAY)
  red=t[:,:,2].astype(np.int16)-t[:,:,0]
  take=np.clip((red-18)*2,0,255).astype(np.uint8)
  a=np.zeros_like(t);a[:,:,1]=take;a[:,:,2]=take
  t=cv.addWeighted(t,1.,a,-.137*(1-warm),0)
 return t
def export_cube(size=33):
 path=R/'Kilauea.cube'
 b,g,r=np.mgrid[0:size,0:size,0:size].reshape(3,-1)/(size-1.)
 values=np.clip(np.column_stack([b,g,r])@MIX.T,0,1)*255
 lut=transform()
 vals=np.column_stack([np.interp(values[:,i],np.arange(256),lut[:,i]) for i in [2,1,0]])/255
 with path.open('w',encoding='ascii') as fp:
  fp.write('TITLE "Kilauea | Cinetic"\n# Full-range display-referred Rec. 709 RGB to Rec. 709 RGB\n')
  fp.write(f'LUT_3D_SIZE {size}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n')
  np.savetxt(fp,vals,fmt='%.7f')
 return path
def halation(img,amount):
 # Spill originates in camera highlights, spreading through the illuminated gas.
 if amount<=0:return img
 h,w=img.shape[:2]
 sm=cv.resize(img,(max(96,w//7),max(54,h//7)),interpolation=cv.INTER_AREA)
 mask=cv.subtract(sm[:,:,2],130)
 a=cv.GaussianBlur(mask,(0,0),1.7)
 b=cv.GaussianBlur(mask,(0,0),7.8)
 glow=cv.addWeighted(a,.47,b,.86,0.)
 spread=cv.merge([glow*.038,glow*.105,glow*.245]).astype(np.uint8)
 return cv.addWeighted(img,1.,cv.resize(spread,(w,h)),amount,0.)
@memo(2)
def sparks(seed=845):
 rng=np.random.default_rng(seed)
 n=1260
 z=rng.uniform(0,1,n)
 # x, initial y, lateral impulse, upward impulse, drift, focal distance
 return (rng.uniform(.566,.708,n),rng.uniform(.506,.625,n),rng.normal(0,.068,n),
         rng.uniform(.14,.43,n)*(.85+.75*z),rng.normal(.046,.025,n),z,
         rng.uniform(0,5,n),rng.uniform(1.05,3.8,n),rng.lognormal(-.14,.48,n),rng.random(n))
def ash(c,f,zoom,x,y,amount,seed=845,lens=0):
 # Parabolic fragments drawn in perspective. A small subset has sufficient
 # momentum to pass the near focus plane. Exposure scales with speed.
 if amount<=0:return
 sx,sy,ux,uy,wind,z,offset,lifetime,rnd,rot=sparks(seed)
 sec=f/60
 age=np.remainder(sec+offset,4.)
 t=age/lifetime
 x0=max(0,min(1-1/zoom,x-.5/zoom));y0=max(0,min(1-1/zoom,y-.5/zoom))
 depth=(1.+z**6*1.6*t+lens*2*z**4*t)
 rx=sx+(ux+wind*t)*t*depth+.003*t*np.sin(rot*20+age*7)
 ry=sy-uy*t*depth+.63*t*t+.004*t*np.cos(rot*10+age*3)
 xx=(rx-x0)*1920*zoom
 yy=(ry-y0)*1080*zoom
 q=np.clip((1.-t)*2,0,1)*np.clip(t*16,0,1)*np.clip((.65-ry)*16,0,1)
 phi=np.sin(age*12+rot*5)*.8+rot*6.28
 rr=rnd*(.55+.16*z+.38*z**4)*zoom
 opacity=(.78+.22*np.cos(rot*75+age*8))*q*amount
 sel=np.where((t<1)&(opacity>.06)&(xx>-50)&(xx<1970)&(yy>-50)&(yy<1130))[0]
 for i in sel:
  px,py,r,a=float(xx[i]),float(yy[i]),float(rr[i]),float(opacity[i]);p=rot[i]
  if z[i]>.926 and t[i]>.27:
   # photographed defocus shrinks the hot central reflection
   radius=min(26,r*(.5+5*float(z[i]**20)*t[i])*(1+lens))
   ring(c,px,py,radius*1.5,0xff6122,.075*a)
   ring(c,px,py,radius,0xff6424,.32*a)
   ring(c,px,py,radius*.7,0xffb64c,.17*a)
  else:
   dx=float((ux[i]+2*wind[i]*t[i])*depth[i]*1920*zoom/lifetime[i]/60)
   dy=float((-uy[i]*depth[i]+1.26*t[i])*1080*zoom/lifetime[i]/60)
   dx=.40*dx+.62*r*cos(phi[i]);dy=.40*dy+.62*r*sin(phi[i])
   if r>1:ring(c,px,py,r*3.1,0xf84115,.16*a)
   line(c,px,py,px-dx,py-dy,0xff531e if p<.48 else 0xff882c,max(.65,r*1.35),a*.92)
   if r>1.17:line(c,px,py,px-dx*.88,py-dy*.88,0xffdb94,max(.48,r*.7),a*.85)
def ember_pass(img,f,zoom,x,y,amount,lens=0):
 if not amount:return img
 h,w=img.shape[:2]
 bg=cv.cvtColor(img,cv.COLOR_BGR2BGRA);s=sk.Surface(bg,colorType=sk.kBGRA_8888_ColorType)
 c=s.getCanvas();c.scale(w/W,h/H)
 ash(c,f,zoom,x,y,amount,lens=lens)
 return cv.cvtColor(bg,cv.COLOR_BGRA2BGR)
def title(c,a=1,track=19.5,baseline=242):
 tx(c,'KĪLAUEA',960,baseline,75,0xfff2db,.5,0,track,a)
def image(i=161,f=120,z=1.13,x=.511,y=.5,width=1920,look=1.,particles=1.,glow=.86,text=0.,full=None,lens=0.,tracking=19.5,baseline=242):
 bg=plate(i,z,x,y,width,full)
 bg=halation(grade(bg,look),glow)
 if text:
  h,w=bg.shape[:2]
  arg=cv.cvtColor(bg,cv.COLOR_BGR2BGRA)
  s=sk.Surface(arg,colorType=sk.kBGRA_8888_ColorType)
  c=s.getCanvas();c.scale(w/W,h/H);title(c,text,tracking,baseline)
  raw=cv.cvtColor(arg,cv.COLOR_BGRA2BGR)
  # Use a luminance key for brilliant spray in front of the intertitle.
  lum=cv.cvtColor(bg,cv.COLOR_BGR2GRAY)
  a=np.clip((lum.astype(np.int16)-122)*5,0,255).astype(np.uint8)
  a=cv.merge([a,a,a])
  bg=cv.add(cv.multiply(bg,a,scale=1/255),cv.multiply(raw,255-a,scale=1/255))
 return ember_pass(bg,f,z,x,y,particles,lens)
if __name__=='__main__':
 guard.budget(R,10)
 print(export_cube())
 im=image(162,652,1.09,.536,.495,1920,1.,1,.87,1.,True)
 camera4.reset();print(store('first-grade.jpg',im,98))


