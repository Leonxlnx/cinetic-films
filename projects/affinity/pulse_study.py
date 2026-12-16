"""Phrase study. Run under the workstation gate. Analyses only."""
import bench as b
import numpy as np
from scipy import signal
from scipy.fft import rfft, irfft, next_fast_len
from PIL import Image,ImageFont,ImageDraw
Hz,Hop,F=12000,48,512
def measure(x):
 allbins=np.zeros((len(x)//Hop+1,5),np.float32)
 edges=np.array([0,105,260,630,3600,6001])*F//Hz
 Window=np.hanning(F).astype(np.float32)
 steps=np.lib.stride_tricks.sliding_window_view(np.pad(x,F//2),F)[::Hop]
 for p in range(0,len(steps),480):
  a=abs(rfft(steps[p:p+480]*Window,n=F))/128
  for j,(lo,hi)in enumerate(zip(edges,edges[1:])):
   allbins[p:p+len(a),j]=(a[:,lo:hi]**2).sum(axis=1)**.5
 return allbins
def pulse(levels):
 n=len(levels)
 vals=np.log1p(levels*25)
 flux=np.maximum(vals-np.roll(vals,3,axis=0),0)
 flux[:3]=0
 flux/=np.maximum(np.percentile(flux,99,axis=0),.04)
 curve=(flux*np.array([1.5,1.3,1,1.1,.95])).sum(axis=1)
 centered=curve-curve.mean()
 nfft=next_fast_len(n*2-1)
 ac=irfft(abs(rfft(centered,nfft))**2,nfft)[:n] / np.arange(n,0,-1)
 ac/=ac[0]
 bpm=np.arange(74,149,.01)
 T=60*Hz/Hop/bpm
 values=sum(np.interp(T*k,np.arange(n),ac)*w for k,w in [(1,1),(2,1.1),(3,.7),(4,1.25),(6,.8),(8,1.1),(16,.9),(24,.65)])
 peaks=signal.find_peaks(values,distance=300)[0]
 cand=peaks[values[peaks].argsort()[::-1][:4]]
 top=float(bpm[cand[0]])
 cand=[(round(float(bpm[i]),3),round(float(values[i]),3))for i in cand]
 beats=Hz/Hop*60/top
 phase=np.exp(2j*np.pi*np.arange(n)/beats)
 base=float(np.angle((phase*curve).sum())/(2*np.pi)*60/top)
 if base<-.22:base+=60/top
 return dict(tempo=round(top,3),phase=round(base,4),other=cand),curve
def run(p):
 b.budget()
 x=b.decode(p,Hz,1)[:,0]
 q=measure(x)
 res,v=pulse(q)
 res['song']=p.stem
 res['seconds']=round(len(x)/Hz,4)
 peaks=signal.find_peaks(v,distance=13)[0]
 best=peaks[v[peaks].argsort()[::-1][:20]]
 res['onsets']=[round(float(i)*Hop/Hz,4)for i in sorted(best)]
 np.save(b.P/'tests'/f'{p.stem}.npy',np.c_[q,v].astype(np.float32))
 print(f"{p.stem:20}",res['other'][:3],res['phase'],res['seconds'],flush=True)
 return res
def plot(key):
 a=np.load(b.P/'tests'/f'{key}.npy')
 info=next(v for v in b.read('tests/pulses.json')if v['song']==key)
 beat=60/info['tempo']
 length=info['seconds']
 num=int(np.ceil(length/beat/16))
 img=Image.new('RGB',(1400,num*133),'#232529')
 draw=ImageDraw.Draw(img)
 font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
 for r in range(num):
  t0=r*16*beat+info['phase']
  top=r*133
  draw.text((6,top+18),f'{t0:05.1f}',font=font,fill='#ffffff')
  xp=np.arange(1281)
  t=t0+xp*beat/80
  Y=np.interp(t,np.arange(len(a))*Hop/Hz,a[:,0])*126
  Z=np.interp(t,np.arange(len(a))*Hop/Hz,a[:,5])*9
  P=np.interp(t,np.arange(len(a))*Hop/Hz,a[:,4])*590
  for k in range(1280):
   if t[k]>length:break
   x=64+k
   if k%20==0:draw.line((x,top+3,x,top+129),fill='#737f89' if k%320==0 else '#555765' if k%80==0 else '#333538')
   for y0,y,c in [(124,min(32,P[k]),'#e5ba60'),(89,min(48,Y[k]),'#45b9de'),(47,min(41,Z[k]),'#d5e0bb')]:
    draw.line((x,top+y0,x,top+y0-y),fill=c)
 img.save(b.P/'tests'/f'{key}.png')
def crop():
 # Reduce the private study source at JPEG decode time, and avoid loading all 65M pixels.
 p=b.P/'assets'/'mississippi.jpg'
 with Image.open(p)as im:
  im.draft('RGB',(3600,3600))
  print('Plate',im.size,im.mode,im.info.get('dpi'),flush=True)
  rgb=im.convert('RGB')
  a=np.asarray(rgb)
  rows=(a.max(axis=2)>90).mean(axis=1)
  cols=(a.max(axis=2)>90).mean(axis=0)
  rr=np.flatnonzero(rows>.24)
  cc=np.flatnonzero(cols>.24)
  print('Study bounds',rr.min(),rr.max(),cc.min(),cc.max())
  sq=rgb.crop((int(cc.min()+8),int(rr.min()+8),int(cc.max()-8),int(rr.max()-8)))
  sq.thumbnail((1520,1520),Image.Resampling.LANCZOS)
  sq.save(b.P/'proof'/'plate-test.jpg',quality=96,subsampling=0)
if __name__=='__main__':
 result=[run(p) for p in sorted((b.P/'music').glob('*.mp3'))]
 b.write('tests/pulses.json',result)
 plot('unknown-form')
 crop()
