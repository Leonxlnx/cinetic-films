"""Beat-aligned music edit for 45 seconds. Run 'band.py listen' through the queue
to make private listening comparisons and show attack locations in 60 Hz frames.
"""
from paper import ROOT,guard
import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d
import soundfile as sf
from functools import lru_cache
import sys,math,json
import subprocess as sp

S=48000
SPF=800
N=45*S
BAR=S*4*60/135
TAKE='skyscraper-samba.mp3'
SCORE=ROOT/'sound'/TAKE
def at(f):return int(round(f*SPF))
def secs(s):return int(round(s*S))
def read(p,start=0,length=None):
 args=['ffmpeg','-hide_banner','-nostats','-loglevel','error','-threads','1','-filter_threads','1']
 if start>0:args+=['-ss',str(start)]
 args+=['-i',str(p),'-vn']
 if length is not None:args+=['-t',str(length)]
 args+=['-ac','2','-ar',str(S),'-f','f32le','-']
 return np.frombuffer(sp.check_output(args),dtype='<f4').reshape(-1,2).copy()
def dump(path,a,rate=S,pcm=False):
 sf.write(str(ROOT/path),a,rate,subtype='PCM_24' if pcm else 'FLOAT')
def listen(path,arr,rate=18000):
 y=np.concatenate(arr,axis=0)
 y=signal.resample_poly(y,rate,S,axis=0)
 gain=.81/max(.01,np.abs(y).max())
 sf.write(str(ROOT/'review'/(path+'.wav')),y*gain,rate,subtype='PCM_16')
def db(g):return np.power(10.,np.asarray(g)*.05)
def invdb(v):return 20*np.log10(np.maximum(1.e-10,v))
def rms(a):return float(np.sqrt(np.mean(np.asarray(a,dtype='f8')**2)))
def peak(a):return float(np.max(np.abs(a)))
def h(u):return u*u*(3-2*u)
def lin(n):return np.linspace(0,1,n,dtype=np.float32)
def cut(a,head=.003,tail=.004):
 y=a.copy()
 n=min(len(y),secs(head))
 if n:
  v=h(lin(n))
  y[:n]*=v if y.ndim==1 else v[:,None]
 n=min(len(y),secs(tail))
 if n:
  v=h(1-lin(n))
  y[-n:]*=v if y.ndim==1 else v[:,None]
 return y
def bp(a,hp=None,lp=None,N=2):
 args=('bandpass',[hp,lp]) if hp and lp else ('highpass',hp) if hp else ('lowpass',lp)
 sos=signal.butter(N,args[1],btype=args[0],fs=S,output='sos')
 return signal.sosfilt(sos,a,axis=0).astype('f')
def chord(a,highest=2):
 # Strongest bass pitches and pitch classes in a local window.
 names='C C# D Eb E F F# G Ab A Bb B'.split()
 p=a.mean(axis=1)
 s=np.abs(np.fft.rfft(p*np.hanning(len(p)),n=65536))
 f=np.arange(len(s))*S/(2*(len(s)-1))
 keys=(f>=41.1)&(f<1710)
 midi=np.round(69+12*np.log2(f[keys]/440.0)).astype(int)
 pc=midi%12
 a0=np.bincount(pc,weights=np.power(s[keys],1.6)/(f[keys]/261.)**-.21,minlength=12)
 notes=''.join(names[k]+' ' for k in np.argsort(a0)[::-1][:highest])
 v=np.where((f>42)&(f<170),s,0.)
 k=int(np.argmax(v))
 if f[k]<40:return '-'
 m=int(round(69+12*np.log2(f[k]/440.)))
 bass=names[m%12]+str(m//12-1)
 return bass+'/'+notes[:-1]
def measured_peaks(a,ms=12,threshold=.26):
 y=np.abs(a).max(axis=1)
 peaks=signal.find_peaks(y,height=peak(y)*threshold,distance=max(int(ms*S/1000),1))[0]
 return peaks
def attitude(full):
 print('file',len(full)/S,'s /',invdb(peak(full)),'dBFS /',invdb(rms(full)),'dB RMS')
 onset=np.max(np.abs(full[:S]),axis=1)
 for db0 in [-80,-60,-40,-20,-10]:
  k=np.argmax(onset>db(db0))
  print(f'First {db0:2} dBFS {int(k)/S:0.6f} seconds = {k/SPF:0.2f} frames')
 for start in [0,.15,.3,1,14.18,28.41,35.6,42.55,71.04,84.6,85.3,85.9,86.4,86.8,87.34,87.66,88,88.5]:
  s=full[secs(start):secs(start+.22)]
  print(f'{start:5.2f}  peak {invdb(peak(s)):6.1f}  rms {invdb(rms(s)):6.1f}  {chord(s)}')
def aligned(full,k):
 # A splice just before the beat. Find the strongest compatible overlap.
 one,two,three=(round(BAR*b) for b in (8,16,24))
 cut0,old,new=((one,0,one) if k==1 else (two,one,three))
 src0=full[cut0+old-secs(.128):cut0+old]
 src1=full[cut0+new-secs(.128):cut0+new]
 def corr(a,b):return float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b)))
 # Search only for a suitable location, not for new timing of either source.
 win=[]
 for ms in (32,48,64,80):
  for back in range(10,104-ms,2):
   lo=secs(.128-(back+ms)*.001);hi=secs(.128-back*.001)
   a,b=src0[lo:hi],src1[lo:hi]
   w=np.hanning(len(a))[:,None]
   energy=invdb(rms(a)/max(.00001,rms(b)))
   c=corr(a*w,b*w)
   metric=c-.019*abs(energy)+.002*ms
   win.append((round(metric,3),back,ms,round(energy,2),round(c,2)))
 print('joint',k,cut0,'best',sorted(win,reverse=True)[:5])
 return max(win)
def sequence(full,splices=((17,48),(17,48)),trim=False):
 # 0..8 then 16..24 and 40..48 with the band's own tail.
 n8,n16,n24=(round(BAR*b) for b in (8,16,24))
 music=np.empty((N,2),'f')
 music[:n8]=full[:n8]
 music[n8:n16]=full[n8+n8:n16+n8]
 music[n16:]=full[n16+n24:N+n24]
 for (joint,k),(back,length) in zip([(n8,n8),(n16,n24)],splices):
  l=joint-secs((back+length)*.001);r=joint-secs(back*.001)
  q=h(lin(r-l))[:,None]
  # Near-equal power for the different harmony.
  mix=(1-q)*music[l:r]+q*full[l+k:r+k]
  music[l:r]=mix*(1+.58*q*(1-q))
  music[r:joint]=full[r+k:joint+k]
 if trim:
  n=secs(44.15);m=secs(44.937)
  music[n:m]*=h(1-lin(m-n))[:,None]
  music[m:]=0
 return music
def stop(music,start_f=1600,restore_f=1706.666,kind=1,level=1.):
 # Hold for the writer's intervention. Pick up on the next bar.
 y=music.copy()
 if not kind:return y
 start=at(start_f)
 restore=at(restore_f)
 # The first option lets the preceding chord ring in a small stereo space.
 soft=secs(.082)
 length=restore-start
 print('break',kind,'from',start,'to',restore,flush=True)
 if kind==1:
  w=secs(.047)
  y[start-w:start]=music[start-w:start]*h(1-lin(w))[:,None]
  y[start:restore]=0
  # The room is made of the complete recorded band, without artificial notes.
  amount=1.0
  for i,(l,r,dB) in enumerate([(81,93,-10),(118,136,-11),(196,186,-15),(287,301,-20),
     (397,374,-25),(495,469,-27),(678,610,-30),(755,834,-32)]):
   for j,dt in enumerate((l,r)):
    r0=start+secs(dt*.001)
    l0=r0-soft
    copy=music[start-soft:start,j]*np.hanning(soft).astype('f')
    y[l0:r0,j]+=copy*db(dB)
 elif kind==2:
  w=secs(.11)
  y[start-w:start]*=h(1-lin(w))[:,None]
  y[start:restore]=0.
  tail=secs(.42);room=bloom(music[start-secs(.19):start],tail)
  y[start:start+tail]+=room.astype('f')
 elif kind==3:
  w=secs(.125)
  duration=secs(.275)
  y[start-w:restore]=0
  p=lin(duration)
  old=np.arange(start-w,start-w+duration)
  times=start-w+np.cumsum(1.-h(p),dtype='f8')
  for j in (0,1):y[start-w:start-w+duration,j]=np.interp(times,old,music[old,j])*(1-p**3)
 elif kind==4:
  w=secs(.085)
  duration=secs(.27)
  y[start-w:start+duration]=0
  floor=db(-16.8)
  y[start-w:start]=music[start-w:start]*(floor+(1-floor)*h(1-lin(w)))[:,None]
  y[start:restore]=music[start:restore]*floor
 k=secs(.072)
 q=h(lin(k))[:,None]
 y[restore-k:restore]+=q*(music[restore-k:restore]-y[restore-k:restore])
 if level<1:y[start:restore]*=level
 return y
def bloom(piece,length):
 ir=np.random.default_rng(42).standard_normal((length,2),dtype='f')
 ir=bp(ir,105,6350)
 ir*=((1-np.exp(-lin(length)*70))*np.exp(-lin(length)*5.5))[:,None]
 ir/=np.sqrt(np.sum(ir**2,axis=0,keepdims=True))
 near=signal.fftconvolve(piece,ir,axes=0)[len(piece)-1:]
 return cut(near*.40,.009,.12)
def variants(full,splices):
 m=sequence(full,splices,True)
 print('closing',len(m)/S,invdb(rms(m[-secs(.1):])))
 for j,(f,ff) in enumerate([(1493.3,1600),(1600.,1706.667)]):
  a=[]
  for k in (0,1,2,3):
   y=stop(m,f,ff,k)
   lo=at(f)-secs(.82);hi=at(ff)+secs(.66)
   a.append(cut(y[lo:hi].mean(axis=1),.012,.045))
   a.append(np.zeros(secs(.16),'f'))
  listen('break'+str(j),a)
 chords=[]
 for b in range(24):
  notes=[]
  for t in (0,1,2,3):
   a=round((b+t/4)*BAR)
   notes.append(chord(m[a+secs(.022):a+secs(.344)]))
  chords.append(notes)
  print(f'{b:2} {b*BAR/SPF:5.1f} | '+' '.join(k.ljust(11) for k in notes))
 if splices:
  listen('cross',[cut(m[at(a):at(b)].mean(axis=1),.013,.018) for a,b in [(710,984),(1550,1830),(2460,2700)]])
def study():
 guard.budget(ROOT,10)
 full=read(SCORE)
 attitude(full)
 splices=[]
 for k in (1,2):
  best=aligned(full,k)
  splices.append(tuple(best[1:3]))
 print('splices',splices)
 guard.budget(ROOT,10)
 variants(full,splices)
if __name__=='__main__':study()

