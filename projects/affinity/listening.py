"""Private, level-matched music and physical-material studies for the score."""
import bench as b
import os,json,warnings
import numpy as np
from scipy import signal
from scipy.fft import rfft, rfftfreq
import soundfile as sf
from PIL import Image,ImageDraw,ImageFont
import stage
import turntable as tt

RATE=b.RATE
def matched():
 # Put the downbeats of bars 8, 8 and 12 on the main photographic change.
 offset=(1704-1605)/60
 sources=[('fragment',20.),('unknown-form',8*240/85),('between-moments',1704/60)]
 paths=[(b.P/(f'music/{n}.mp3' if n!='between-moments'else 'private/cutA.wav'),p-offset)
        for n,p in sources]
 out=stage.audition(paths,b.P/'private'/'level.wav',5.35,lufs=-18,gap=.50)
 print('Matched',out,flush=True)
 b.write('tests/level.json',out)

def decibels(x):
 return 20*np.log10(np.maximum(1e-9,x))
def mono(a):
 return np.mean(a,axis=1)
def times(x,n=240):
 # A bank of filtered absolute envelopes every five milliseconds.
 a=mono(x)
 bands=[(35,120),(120,380),(380,1800),(1800,6800),(6800,16500)]
 envelope=[]
 for lo,hi in bands:
  sos=signal.butter(2,[lo,hi],fs=RATE,btype='bandpass',output='sos')
  q=signal.sosfilt(sos,a)
  u=q[:len(q)//n*n].reshape(-1,n)
  envelope.append(np.sqrt(np.mean(u**2,axis=1)))
 return np.stack(envelope,axis=1)
def dbs(x):
 return float(round(20*np.log10(max(.0000001,x)),2))
def energy(env,n=240,interval=.01):
 eps=1e-5
 amp=decibels(np.sqrt((env*env).sum(1)))
 peak=np.max(amp)
 w=np.log1p(env*(8/np.maximum(np.percentile(env,95,axis=0),eps)))
 onset=np.maximum(0,np.diff(w,axis=0,prepend=w[:1])).sum(1)
 score=(amp-peak)*.13+onset
 ix=signal.find_peaks(score,distance=max(2,round(interval*RATE/n)),height=-2.7)[0]
 ix=ix[np.argsort(score[ix])[::-1]]
 return amp,onset,score,ix
def rank(id,file):
 s=b.decode(file)
 env=times(s);db,attack,score,ix=energy(env,interval=.12)
 sample=1/RATE
 period=240/RATE
 peaks=sorted(ix[:32])
 full=np.abs(mono(s))
 first=(db>=np.max(db)-24).argmax()
 return dict(id=id,length=round(len(s)/RATE,5),peak_db=dbs(full.max()),start24=round(first*period,4),
      peak_time=round(sample*np.argmax(full),5),rms_max=round(float(db.max()),2),
      strong=[round(int(k)*period,5)for k in ix[:14]],
      candidates=[dict(at=round(int(k)*period,5),rms=round(float(db[k]),1),score=round(float(score[k]),2))for k in peaks]),env
def field():
 info=[]
 keys=['2213','0363','3233','0221','1534','0245','1385','3407','3404']
 paper=Image.new('RGB',(1416,len(keys)*105+26),(26,26,26))
 font=ImageFont.truetype(str(b.P/'assets'/'inter.ttf'),14)
 d=ImageDraw.Draw(paper)
 emissions=[]
 windows={'2213':(0,1.3),'0363':(0,2.4),'3233':(0,4.2),'0221':(1.7,5.3),'1534':(0,2.1),
          '0245':(0,5.4),'1385':(2.5,7.3),'3404':(2.2,8.0),'3407':(2.,7.35)}
 shelves=[]
 elapsed=0
 for i,j in enumerate(keys):
  b.budget()
  path=b.P/'sounds'/(j+'.wav')
  if not path.exists():continue
  spec,env=rank(j,path)
  y=13+i*105
  X=104;L=1298
  step=len(env)/L
  tick=1 if spec['length']<15 else 2
  for sec in np.arange(0.,spec['length'],tick):
   sx=round(X+sec/spec['length']*L)
   d.line([(sx,y),(sx,y+75)],fill=(80,80,80))
   d.text((sx,y+75),str(int(sec)),fill=(160,160,160),font=font)
  amps=20*np.log10((env+1e-6)/np.max(env))
  colors=((184,230,124),(109,210,210),(74,120,204),(230,153,95),(220,154,199))
  for col in range(L):
   xx=col+X
   a0=min(len(env)-1,round(col*step));a1=min(max(a0+1,round((col+1)*step)),len(env))
   h=amps[a0:a1].max(axis=0)
   for band,v in enumerate(h):
    if v>=-46:
     sy=y+(band+1)*15
     d.line([(xx,sy-.2),(xx,sy-13*(v+46)/46)],fill=colors[band])
  for k in spec['strong'][:8]:
   xx=X+k/spec['length']*L
   d.ellipse((xx-1,y-4,xx+1,y-2),fill=(240,240,240))
  d.text((9,y+8),j,fill=(245,245,245),font=font)
  d.text((9,y+31),str(round(spec['length'],3)),fill=(145,145,145),font=font)
  d.text((9,y+51),str(spec['rms_max']),fill=(145,145,145),font=font)
  info.append(spec)
  start,stop=windows[j]
  x=b.decode(path)
  q=x[int(RATE*start):int(RATE*stop)].copy()
  q=q*(.65/np.max(abs(q)))
  q[:320]*=np.linspace(0,1,320)[:,None]
  q[-480:]*=np.linspace(1,0,480)[:,None]
  shelves.append(dict(sound=j,start=round(elapsed/RATE,5),end=round((elapsed+len(q))/RATE,5),source=start))
  emissions.extend([q,np.zeros((int(.25*RATE),2),np.float32)])
  elapsed+=len(q)+int(.25*RATE)
  print(j,spec['length'],spec['strong'][:3],flush=True)
 b.write('tests/sounds.json',info)
 b.write('tests/shelves.json',shelves)
 sf.write(b.P/'private'/'shelves.wav',np.concatenate(emissions),RATE,'PCM_24')
 paper.save(b.P/'tests'/'shelves.png')
def pitch(x):
 a=mono(x)
 spec=abs(rfft(a*np.hanning(len(a)),n=65536))
 hz=rfftfreq(65536,1/RATE)
 peaks=signal.find_peaks(spec,distance=14)[0]
 idx=peaks[(hz[peaks]>=38)&(hz[peaks]<1500)]
 v=idx[np.argsort(spec[idx])[::-1][:7]]
 return [round(float(hz[i]),1)for i in v]
def tour():
 x=b.decode('private/cutA.wav')
 env=times(x,n=96)
 db,attack,score,ix=energy(env,n=96,interval=.063)
 records=[]
 for j in sorted(ix):
  a=dict(seconds=round(j*.002,4),frame=round(j*.12,3),strength=round(float(score[j]),2),
         peak_db=round(float(db[j]),3),bands=[round(float(v),3)for v in decibels(env[j])])
  records.append(a)
 notes=[]
 for f in [0,71,142,355,568,639,1136,1207,1313,1420,1456,1563,1598,1704,1775,1988,2272,2414,2485,2556,2592,2627,2663]:
  notes.append(dict(frame=f,peaks=pitch(x[f*800:(f+18)*800]),db=dbs(np.sqrt(np.mean(x[f*800:(f+18)*800]**2)))))
 b.write('tests/music.json',dict(events=records,chords=notes))
 print('Tour',len(records),'events',flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 matched()
 field()
 tour()
