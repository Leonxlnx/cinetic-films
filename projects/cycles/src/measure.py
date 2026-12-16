"""Score listening map for Emergent Phenomena, with independent transient and beat estimates."""
from audition import *
RATE=16000
def sample(a,s,t,fade=.016,sr=RATE):
 y=a[round(max(0,s)*sr):round(t*sr)].copy()
 ramp=np.sin(np.linspace(0,np.pi/2,round(fade*sr)))**2
 y[:len(ramp)]*=ramp;y[-len(ramp):]*=ramp[::-1]
 return y
def export(name,a,sr=RATE):
 for k,b in enumerate(range(0,len(a),20*sr)):
  write(proof/f'{name}-{k}.wav',a[b:b+20*sr],sr)
def grid():
 guard.budget(proj,10)
 a=mono(private/'t135.mp3',RATE)
 length=len(a)/RATE
 fl,band=flux(a,RATE,400)
 # flux window is 15ms, curves peak within first ~5ms of an attack
 t=np.arange(len(fl))*.0025+.01125
 flags=signal.find_peaks(fl,height=1.6,distance=14)[0]
 blows=sorted([(round(float(t[j]),4),round(float(fl[j]),3)) for j in flags])
 (proof/'hits.json').write_text(json.dumps(blows))
 print('start',blows[:17],'ending',blows[-15:])
 # phase and candidate beats
 phs=dict()
 for lo,hi in [(0,len(a)/RATE),(15,112),(112,230),(230,length)]:
  m=(t>=lo)&(t<hi)
  dots=[]
  for step in (1.875,1.875/2,1.875/4,1.875/8,1.875/16):
   _,edges=np.histogram(t[m]%step,int(round(step*400)))
   b=edges[1:]
   score=signal.fftconvolve(np.histogram(t[m]%step,edges,weights=fl[m]**1.25)[0],signal.windows.gaussian(19,3.8),'same')
   strongest=np.argsort(score)[::-1]
   pts=[]
   for j in strongest:
    tm=float((edges[j]+edges[j+1])*.5)
    if all(abs(tm-p[0])>min(step*.11,.081) for p in pts):pts.append([round(tm,4),round(float(score[j])/score.max(),3)])
    if len(pts)==5:break
   dots.append((step,pts))
  phs[lo]=dots
 print('phase',phs[0],flush=True)
 root=phs[0][2][1][0][0]
 # tonal characterization in two-bar phrases
 hop=int(3.75*RATE)
 W=16000
 dat=[]
 for i,start in enumerate(np.arange(root,length-1.,3.75)):
  clip=a[int(start*RATE):int(start*RATE)+hop]
  if len(clip)<W:continue
  energies=20*np.log10(1e-6+np.sqrt(np.mean(clip**2)))
  x=np.lib.stride_tricks.sliding_window_view(clip,W)[::4000]*np.hanning(W)
  ps=np.mean(np.abs(np.fft.rfft(x,axis=1)),axis=0)
  k=signal.find_peaks(ps[25:645],distance=4)[0]+25
  arr=k[np.argsort(-ps[k])[:9]]
  frequencies=[int(v) for v in arr]
  score=[round(float(sum(ps[j:k])/sum(ps)),4) for j,k in zip([0,72,270,820,4000],[72,270,820,4000,8001])]
  word=''
  for j in range(32):
   ts=start+j*3.75/32.
   basis=fl[(ts-.024<=t)&(t<ts+.031)]
   word+=' .:oX#@'[min(6,int(.65*basis.max(initial=0.)))]
  dat.append([i,round(float(start),5),round(float(energies),2),frequencies,score,word])
 (proof/'structure.json').write_text(json.dumps(dict(phase=phs,phrases=dat),indent=1))
 early=np.concatenate([sample(a,0.,20.),sample(a,22.,32.),sample(a,39.,49.)])
 export('form-a',early*.75)
 body=np.concatenate([sample(a,s,s+5) for s in [56.,69.,88.,105.,122.,143.,172.,195.]])
 export('form-b',body*.75)
 late=np.concatenate([sample(a,s,s+5) for s in [211.,228.,245.,259.,273.,293.,302.,310.]])
 export('form-c',late*.75);export('form-d',sample(a,313.,333.)*.75)
 print('done')
if __name__=='__main__':grid()
