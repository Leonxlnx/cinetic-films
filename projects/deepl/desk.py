"""Two-channel 48 kHz edit desk. Internal samples are float32 and linear.
A sound is registered to its salient contact, not to the start of its file.
"""
from band import *
from dataclasses import dataclass
from scipy.ndimage import maximum_filter1d
import pyloudnorm as pyln

F32=np.float32
def stereo(a):
 x=np.asarray(a,dtype='f')
 if x.ndim==1:return np.column_stack((x,x))
 if x.ndim!=2 or x.shape[1]!=2:raise ValueError('mono or stereo only')
 return x
def mono(a):
 s=np.asarray(a,dtype='f')
 return s.mean(axis=1) if s.ndim==2 else s
def pan(a,q):
 # Equal energy relative to centre, with only modest stereo positions.
 q=np.asarray(q,dtype='f')
 if q.ndim>0 and len(q)!=len(a):raise ValueError('time-varying pan length mismatch')
 x=stereo(a).copy()
 x[:,0]*=np.sqrt(1.-q)
 x[:,1]*=np.sqrt(1.+q)
 return x

def put(y,x,n,gain=1.):
 # Put sample zero of x on sample n of y. Negative positions are cropped.
 l=max(0,n);r=min(len(y),n+len(x))
 if l<r:y[l:r]+=x[l-n:r-n]*gain
def room(a,amount=.1,seed=5):
 # Short, decorrelated early reflections and an open, damped tail.
 if not amount:return stereo(a)
 x=stereo(a)
 d=np.random.default_rng(seed)
 length=secs(.24)
 tt=np.arange(length,dtype='f')/S
 ir=d.standard_normal((length,2),dtype='f')
 ir=bp(ir,168,5690,3)
 ir*=((1-np.exp(-tt*58))*np.exp(-tt*31))[:,None]
 ir[:secs(.011)]*=0
 ir/=np.sqrt(np.sum(ir**2,axis=0,keepdims=True))
 ir*=.645
 for j,dt in enumerate([[.0104,.0197,.0268,.0378],[.0082,.0183,.0334,.0483]]):
  for i,s in enumerate(dt):ir[secs(s),j]+=(-1)**i*.46*(.84**i)
 out=signal.fftconvolve(x,ir,axes=0).astype('f')*float(amount)
 out[:len(x)]+=x
 return out
def move_to_peak(a,k,radius=.025):
 n=secs(radius)
 l=max(0,k-n);r=min(len(a),k+n)
 if l>=r:raise ValueError(k)
 return l+int(np.argmax(np.abs(mono(a)[l:r])))
def edge_at(a,k,window=.018):
 # Short-time attack detection, robust to one-sample MP3 overshoots.
 lo=max(0,k-secs(window));hi=min(len(a),k+secs(window))
 x=mono(a[lo:hi])
 w=secs(.00092)
 e=np.sqrt(np.maximum(0.,np.convolve(x*x,np.ones(w)/w,'same')))
 v=np.maximum(e[w:]-e[:-w],0.)
 return lo+int(np.argmax(v))+w//2
def burst_level(x,hit,ms=75):
 m=mono(x)
 k=secs(ms*.001)
 # The most active interval touching the accent.
 l=max(0,hit-k);r=min(len(m),hit+k)
 power=np.r_[0.,np.cumsum(np.asarray(m[l:r],dtype='f8')**2)]
 if r-l<=k:return rms(x[l:r])
 return float(np.sqrt(np.max(power[k:]-power[:-k])/k))
def enveloped(a,points):
 t=np.arange(len(a),dtype='f')/S
 e=np.interp(t,[p[0] for p in points],[p[1] for p in points],left=0,right=0).astype('f')
 return a*e if a.ndim==1 else a*e[:,None]

@dataclass
class Sound:
 samples:np.ndarray
 hit:int=0
 label:str=''
 def __post_init__(self):
  self.samples=stereo(self.samples)
  self.hit=int(self.hit)
  if not 0<=self.hit<len(self.samples):raise ValueError((self.label,self.hit,len(self.samples)))
  if not np.isfinite(self.samples).all():raise ValueError('non-finite sample')
 def db(self,dB=-28,limit=-10):
  g=min(db(dB)/max(1.e-7,burst_level(self.samples,self.hit)),
        db(limit)/max(1.e-7,peak(self.samples)))
  return Sound(self.samples*float(g),self.hit,self.label)
 def turn(self,place=0,ambience=.07,seed=5):
  return Sound(room(pan(self.samples,place),ambience,seed),self.hit,self.label)
 def flip(self):
  return Sound(self.samples[::-1].copy(),len(self.samples)-self.hit-1,self.label+' reversed')
 def colour(self,hp=None,lp=None):
  return Sound(bp(self.samples,hp,lp),self.hit,self.label)
 def current(self):
  return invdb(peak(self.samples)),invdb(burst_level(self.samples,self.hit))

def layers(sounds,label=''):
 # Each layer knows where its own contact goes within the gesture.
 # Delay is in milliseconds relative to the main picture contact.
 pts=[(x,secs(dt*.001)-x.hit) for x,dt in sounds]
 a=min(0,min(s for x,s in pts));b=max(1,max(s+len(x.samples) for x,s in pts))
 y=np.zeros((b-a,2),dtype='f')
 for x,s in pts:put(y,x.samples,s-a)
 return Sound(y,-a,label or ' and '.join(x.label for x,s in pts))

def integrated(x):
 meter=pyln.Meter(S,filter_class='DeMan')
 return float(meter.integrated_loudness(np.asarray(x,dtype='f')))
def true_samples(track):
 # Sample-peak curve with 4x interpolation in bounded blocks.
 x=stereo(track)
 window=signal.firwin(149,.25,window=('kaiser',9.)).astype('f')
 pad=128
 step=128000
 peaks=np.empty(len(x),'f')
 for start in range(0,len(x),step):
  stop=min(len(x),start+step)
  a=max(0,start-pad);b=min(len(x),stop+pad)
  c=signal.resample_poly(x[a:b],4,1,axis=0,window=window)
  raw=c[(start-a)*4:(stop-a)*4]
  peaks[start:stop]=np.max(abs(raw).reshape(-1,8),axis=1)
 return peaks
def tame(tp,limit,ms=1.,release=37.,anticipate=3.4,knee=.7):
 samples=round(ms*S/1000);tail=(-len(tp))%samples
 pk=np.pad(tp,(0,tail)).reshape(-1,samples).max(axis=1)
 req=invdb(pk)-limit
 z=np.clip((req+knee*.5)/knee,0.,1.)
 d=np.where(req>=knee*.5,req,.5*knee*z*z)
 # Explicitly limit the envelope slope before each transient and after it.
 # Short peak hold preserves the bound through the anti-zip smoothing.
 d=maximum_filter1d(d,9,mode='nearest')
 back=math.exp(-ms/anticipate)
 fwd=math.exp(-ms/release)
 for k in range(len(d)-2,-1,-1):d[k]=max(d[k],d[k+1]*back)
 for k in range(1,len(d)):d[k]=max(d[k],d[k-1]*fwd)
 d=gaussian_filter1d(d,1.15,mode='nearest')
 f=np.interp(np.arange(len(tp),dtype='f')/samples-.5,np.arange(len(d)),d).astype('f')
 return f
def master(x,target=-14.62,ceiling=-1.98,verbose=True):
 guard.budget(ROOT,10)
 x=stereo(x)
 raw=integrated(x);tp=true_samples(x)
 if verbose:print('raw',raw,'LUFS,',invdb(peak(tp)),'dBTP,',invdb(peak(x)),'dBFS')
 g=target-raw
 for i in range(3):
  trim=tame(tp,ceiling-g)
  y=x*db(g-trim)[:,None]
  level=integrated(y)
  if verbose:
   print('pass',i+1,round(float(g),3),'dB, maximum trim',round(float(trim.max()),2),
     'dB over',round(float((trim>.14).mean()*100),2),'%,',round(level,3),'LUFS')
  if abs(level-target)<.025:break
  g+=target-level
 truepk=invdb(peak(true_samples(y)))
 if verbose:print('master',round(level,3),'LUFS,',round(float(truepk),3),'dBTP',
        'side correlation',round(float(np.corrcoef(y.T)[0,1]),4))
 return y.astype('f')

