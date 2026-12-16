"""Non-destructive cue assembly for an independent product study.

Music is Trailer by Alexander Nakarada. See credits.md for the source,
attribution and CC BY 4.0 terms. No isolated recording is a deliverable.
"""
import sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
import json,math,subprocess as sp
from functools import lru_cache as memo
import numpy as np
from scipy import signal,ndimage
import soundfile as sf
import pyloudnorm as pyln

F=48000
N=45*F
SPF=800
def sec(t):return int(round(t*F))
def gain(x):return 10.**(x/20.)
def db(x):return 20*np.log10(max(1.e-12,float(x)))
def peak(z):return db(np.max(np.abs(z)))
def rms(z):return db(np.sqrt(np.mean(np.square(z,dtype=np.float64))))
def loud(z):return float(pyln.Meter(F).integrated_loudness(z.copy()))
def write(path,a):sf.write(str(path),a,F,subtype='PCM_24')
def decode(path,left=0,right=None,sr=F):
 args=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1']
 if left:args+=['-ss','%.9f'%left]
 args+=['-i',str(path)]
 if right is not None:args+=['-t','%.9f'%(right-left)]
 args+=['-vn','-sn','-dn','-ac','2','-ar',str(sr),'-f','f32le','pipe:1']
 arr=np.frombuffer(sp.check_output(args),dtype='<f4').reshape(-1,2)
 return np.ascontiguousarray(arr)
def gentle_ramp(size,shape=1.):
 return (.5-.5*np.cos(np.linspace(0,np.pi,size,dtype=np.float32)))**shape
def envelope(n,fadein=.005,fadeout=.02):
 q=np.ones(n,np.float32)
 i=min(n,sec(fadein));j=min(n,sec(fadeout))
 if i:q[:i]*=gentle_ramp(i)
 if j:q[-j:]*=gentle_ramp(j)[::-1]
 return q
def edges(z,fadein=.005,fadeout=.02):
 q=envelope(len(z),fadein,fadeout)
 return z*(q[:,None] if z.ndim==2 else q)
def band(z,lo=0,hi=0,order=2):
 if not lo and not hi:return z
 norm=F/2
 if lo and hi:coeff=signal.butter(order,[lo/norm,hi/norm],btype='bandpass',output='sos')
 elif lo:coeff=signal.butter(order,lo/norm,btype='highpass',output='sos')
 else:coeff=signal.butter(order,hi/norm,btype='lowpass',output='sos')
 return signal.sosfilt(coeff,z,axis=0).astype(np.float32)
def stereo(v):
 if v.ndim==1:return np.column_stack([v,v])
 return v
def mono(v):return v.mean(axis=1) if v.ndim==2 else v
def spread(z,pan=0):
 z=stereo(z)
 return z*np.float32([[math.sqrt(1-pan),math.sqrt(1+pan)]])
def topeak(z,level):
 return z*(gain(level)/max(1e-8,np.max(np.abs(z))))
def torms(z,level):
 return z*gain(level-rms(z))
def speed(z,rate):
 if abs(rate-1)<.00001:return z
 from fractions import Fraction
 q=Fraction(1/rate).limit_denominator(350)
 return signal.resample_poly(z,q.numerator,q.denominator,axis=0).astype('float32')
def add(dst,at,z):
 a=max(0,at);b=min(len(dst),at+len(z))
 if a<b:dst[a:b]+=z[a-at:b-at]
def automate(length,keys):
 xp=[int(x*SPF) for x,v in keys];levels=[gain(v) for x,v in keys]
 return np.interp(np.arange(length),xp,levels).astype('float32')
def norm_probe(z,level=-17.5):
 g=min(level-loud(z),-.8-peak(z))
 return z*gain(g)
@memo(1)
def track_source():
 return decode(R/'sound/trailer.mp3')
FIRST=28.160666666666668
BEAT=60./135.
CUT1=7./60+24.*BEAT
CUT2=7./60+64.*BEAT
def music_ranges(variant='A'):
 # The beat grid comes from transients in this specific recording. Exact sample
 # indices are stored when the selected cue is assembled, with no time stretch.
 if variant=='A':return [(0,FIRST),(CUT1,FIRST+16*BEAT),(CUT2,FIRST+64*BEAT)]
 if variant=='B':return [(0,FIRST+8*BEAT),(7./60+72*BEAT,FIRST+64*BEAT)]
 if variant=='C':return [(0,FIRST),(7./60+8*BEAT,FIRST+16*BEAT),
                         (7./60+48*BEAT,FIRST+32*BEAT),(CUT2,FIRST+64*BEAT)]
 raise ValueError(variant)
def extract(arr,offset,start,length):
 at=sec(offset)+start
 z=arr[at:at+length]
 if len(z)!=length:raise ArithmeticError('Track source range ended early')
 return z
def underscore(variant='A',left=0,right=45):
 src=track_source()
 bounds=music_ranges(variant)
 a=sec(left);b=sec(right)
 result=extract(src,bounds[0][1],a,b-a).copy()
 for j,(transition,offset) in enumerate(bounds[1:]):
  # Complete the change BEFORE the next downbeat, preserving only one attack.
  x0=sec(transition-.155);x1=sec(transition-.019)
  if b<=x0:continue
  start=max(x0,a);end=min(x1,b)
  if start<end:
   blend=gentle_ramp(x1-x0)[start-x0:end-x0,None]
   result[start-a:end-a]=result[start-a:end-a]*(1-blend)**.79+extract(src,offset,start,end-start)*blend**.79
  after=max(a,x1)
  if b>after:result[after-a:]=extract(src,offset,after,b-after)
 if left==0:
  fade=sec(.085)
  result[:fade]*=gentle_ramp(fade)[:,None]
 if right==45:
  fade=sec(.81)
  result[-fade:]*=gentle_ramp(fade)[::-1,None]
 return result.astype('float32')
def sample_track():
 # Tiny matched excerpts for choosing the editorial order.
 guard.budget(R,10)
 for name in ('A','B'):
  selections=[]
  for a,b in [(0,3.98),(10.1,11.67),(27.2,29.52),(31.49,32.91),(39.52,44.99)]:
   z=underscore(name,a,b)
   selections.extend([edges(z,.012,.04),np.zeros((sec(.24),2),np.float32)])
  z=np.concatenate(selections,axis=0)
  z=norm_probe(z,-18.5)
  print('Study',name,'LUFS',round(loud(z),3),'peak',round(peak(z),2))
  write(R/f'review/order-{name}.wav',z)

@memo(20)
def recorded(name):
 if name=='vent':return decode(R/'plates/ep05.mp4')
 options=list((R/'sound').glob(name+'.*'))
 if not options:raise FileNotFoundError(name)
 raw,sr=sf.read(str(options[0]),dtype='float32',always_2d=True)
 if sr!=F:
  d=math.gcd(F,sr)
  raw=signal.resample_poly(raw,F//d,sr//d,axis=0).astype('float32')
 return stereo(raw[:,0]) if raw.shape[1]==1 else raw
def excerpt(name,a=0,b=None,rate=1,lo=65,hi=15600,flip=False,fi=.002,fo=.023,collapse=True):
 z=recorded(name)
 a=sec(a)
 b=sec(b) if b is not None else len(z)
 z=z[a:b]
 if collapse:z=mono(z)
 if flip:z=z[::-1]
 if rate!=1:z=speed(z,rate)
 return edges(band(z,lo,hi),fi,fo)
def body(z,pre=.0034):
 v=np.max(np.abs(z),axis=1) if z.ndim==2 else np.abs(z)
 active=np.flatnonzero(v>=v.max()*.028)
 if not len(active):return z
 q=z[max(0,active[0]-sec(pre)):min(len(z),active[-1]+sec(.12))]
 return edges(q,.0008,.022)
def sample_foley():
 guard.budget(R,10)
 sources=['pencil_write','pencil_erase','fire-1','bing1','bong1','clink1_0','clink2','clink3','thud2','thud3','vent']
 sample=[]
 for name in sources:
  z=recorded(name)
  start=sum(map(len,sample))/F
  top=mono(z)[:sec(3)]
  if name=='vent':top=mono(z)[sec(6):sec(7.7)]
  if name=='vent':top=band(top,45,11500)
  q=top[:len(top)//960*960].reshape((-1,960))
  env=np.max(np.abs(q),axis=1)
  peaks=signal.find_peaks(env,distance=4,prominence=max(1e-4,env.max()*.13))[0]
  take=peaks[np.argsort(-env[peaks])[:6]]
  print(name,'source',round(len(z)/F,3),'peak',round(peak(top),2),'rms',round(rms(top),2),'@',round(start,3),
        'peaks',' '.join('%.2f'%(k*.02) for k in take))
  sample.extend([edges(topeak(top,-6.8),.002,.021),np.zeros(sec(.164),np.float32)])
 write(R/'review/field.wav',np.concatenate(sample))
if __name__=='__main__':
 sample_track();sample_foley()


