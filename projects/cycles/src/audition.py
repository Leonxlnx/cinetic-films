from obtain import *
import subprocess as sp,wave,math
from PIL import Image,ImageDraw
import numpy as np
from scipy import signal
def board(prefix,items):
 width=770;h=502
 canvas=Image.new('RGB',(width*2,h*((len(items)+1)//2)),(10,11,15))
 pen=ImageDraw.Draw(canvas)
 for j,name in enumerate(items):
  p=ref/f'{name}.png'
  if not p.exists():continue
  im=Image.open(p).convert('RGB')
  w0,h0=im.size
  im.thumbnail((width-10,h-25),Image.Resampling.LANCZOS)
  x=width*(j%2);y=h*(j//2)
  canvas.paste(im,(x+int((width-im.width)/2),y+int((h-24-im.height)/2)))
  pen.text((x+12,y+h-20),f'{name}    {w0} x {h0}',fill='#D4D5EE')
  im.thumbnail((1380,860),Image.Resampling.LANCZOS)
  im.save(proof/(name+'.jpg'),quality=94,subsampling=0)
 canvas.save(proof/f'ref-{prefix}.jpg',quality=92,subsampling=0)
def ui():
 board('a',['triage-0','intelligence-0','intelligence-1','intelligence-4','intelligence-5','requests-3'])
 board('b',['cycle-0','cycle-2','cycle-4','requests-0','github-8','github-13'])
 board('c',['intercom-3','intercom-4'])
def mono(path,rate):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-i',str(path),'-vn','-ar',str(rate),'-ac','1','-f','f32le','-']),np.float32)
def write(path,a,sr):
 with wave.open(str(path),'wb') as out:
  out.setparams((1,2,sr,0,'NONE','not compressed'))
  out.writeframes(np.int16(np.clip(a,-1.,1.)*32487).tobytes())
def flux(a,rate,hop_hz=200):
 hop=round(rate/hop_hz)
 w=hop*6
 sw=np.lib.stride_tricks.sliding_window_view(a,w)[::hop]
 hann=np.hanning(w).astype('f4')
 ff=[]
 for i in range(0,len(sw),500):
  e=np.abs(np.fft.rfft(sw[i:i+500]*hann,axis=1))
  ff.append(np.stack([np.log1p(e[:,i:j].mean(axis=1)) for i,j in [(0,3),(3,7),(7,18),(18,55),(55,115),(115,w//2+1)]],axis=1))
 bands=np.vstack(ff)
 k=np.maximum(0.,np.diff(bands,axis=0)).sum(axis=1)
 return k/(np.std(k)+1e-7),bands
def tempo(fl):
 x=fl-np.mean(fl)
 c=signal.correlate(x,x,mode='full',method='fft')[len(x)-1:]
 c=c[:2040]/c[0]
 bpm=np.arange(74.,177.,.02)
 period=12000/bpm
 score=np.zeros_like(period)
 for k,weight in [(1,.95),(2,1.1),(3,.69),(4,1.14),(6,.51),(8,.81),(.5,.46)]:
  score+=np.interp(period*k,np.arange(len(c)),c)*weight
 chosen=[]
 for _ in range(4):
  j=np.argmax(score)
  chosen.append([round(float(bpm[j]),2),round(float(score[j]),2)])
  score[np.abs(bpm-bpm[j])<4]=-100
 return chosen
def review(i):
 p=private/f't{i}.mp3'
 if not p.is_file():return
 sr=16000
 y=mono(p,sr)
 duration=len(y)/sr;fl,band=flux(y,sr)
 blocks=[]
 for j in range(0,len(y)-sr,2*sr):
  part=y[j:j+2*sr];r=np.mean(part*part)**.5
  pos=fl[j//80:j//80+400]
  blocks.append([round(float(20*np.log10(1.e-7+r)),1),round(float(np.mean(pos)),3)])
 tempo_est=tempo(fl)
 loud=max(x[0] for x in blocks)
 cutoff=max(int(len(y)/sr*.9),0)
 ending=max(0.,(np.flatnonzero(np.abs(y)>.028)[-1]+1)/sr)
 energy=np.array(blocks)[:,1]
 early=float(np.argmax(energy[:max(2,len(energy)//4)]))
 middle=float(np.argmax(energy[len(energy)//3:int(len(energy)*.8)]))+len(energy)//3
 s1=max(0.,early*2.-.3)
 s2=max(s1+6.,min(ending-7.,middle*2.))
 starts=[s1,s2,max(ending-3.48,0)]
 parts=[]
 for a in starts:
  t=y[int(a*sr):int((a+4.0)*sr)]
  t=t.copy()*min(.97/(np.max(np.abs(t))+1e-6),.153/(np.mean(t*t)**.5+.0001))
  r=np.linspace(0.,1.,int(.02*sr));t[:len(r)]*=r;t[-len(r):]*=r[::-1]
  parts.extend([t,np.zeros(1760)])
 write(proof/f'song-{i}.wav',np.concatenate(parts),sr)
 row=dict(seconds=round(duration,3),last=round(ending,3),start=starts,tempo=tempo_est,level_2s=blocks)
 (proof/f'song-{i}.json').write_text(json.dumps(row),encoding='utf-8')
 levels=" .:-=+*#@"
 print(i,round(duration,1),tempo_est,'levels',''.join(levels[max(0,min(8,int(8+(v[0]-loud)*.43)))] for v in blocks[::2]),flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:
  guard.budget(proj,10)
  if name=='ui':ui()
  else:review(int(name))
