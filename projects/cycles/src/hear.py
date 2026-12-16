from audition import *
RATE=16000
TRACK=424
def mag(v):return np.sqrt(np.mean(v**2))+1e-8
def hear(a,begs,dur,name,sr=RATE):
 y=[]
 for z in begs:
  p=a[round(z*sr):round((z+dur)*sr)].copy()
  p*=min(.93/(1e-7+np.abs(p).max()),.155/mag(p))
  n=round(.018*sr);r=np.sin(np.linspace(0,np.pi/2,n))**2
  p[:n]*=r;p[-n:]*=r[::-1]
  y.append(p);y.append(np.zeros(round(.16*sr)))
 out=np.concatenate(y)
 write(proof/(name+'.wav'),out,sr)
 print(name,' '.join('%.2f'%s for s in begs),flush=True)

def analysis():
 guard.budget(proj,10)
 a=mono(private/('t%d.mp3'%TRACK),RATE)
 seconds=len(a)/RATE
 print('length',seconds,flush=True)
 f,bands=flux(a,RATE,400);time=(np.arange(len(f))+.5)/400+.01
 cuts=signal.find_peaks(f,height=np.percentile(f,93),distance=21)[0]
 strongest=[(round(float(time[k]),4),round(float(f[k]),3)) for k in cuts]
 # Phase locked for quarter through sixteenth note ranges.
 bpm_vals=np.arange(109.8,110.22,.002)
 est=[]
 for k in [1,2,4,8]:
  peaks=np.array(strongest)
  z=np.exp(2j*np.pi*k/60*bpm_vals[:,None]*peaks[:,0])
  dot=z@(peaks[:,1]**1.5)
  pp=np.argmax(abs(dot));q=float(bpm_vals[pp]);phase=float(np.angle(dot[pp])/(2*np.pi)%1*60/q/k)
  est.append((q,phase))
 print('tempo phase',est,flush=True)
 # bar map with low, middle, high energies, transients, and tonal centers
 tempo=round(np.median(np.array(est)[:,0]),2)
 slot=60/tempo
 offset=est[0][1]
 bars=[]
 for i,start in enumerate(np.arange(offset,seconds-slot*2,slot*4.)):
  y=a[round(start*RATE):round((start+slot*4)*RATE)]
  rms=20*np.log10(mag(y))
  seg=RATE//2
  w=np.lib.stride_tricks.sliding_window_view(y,seg)[::2400]*np.hanning(seg)
  spec=np.mean(np.abs(np.fft.rfft(w,axis=1)),axis=0)
  peaks=signal.find_peaks(spec[15:690],distance=4)[0]+15
  pitch=[int(k*2) for k in peaks[np.argsort(-spec[peaks])[:6]]]
  bands=[round(float(sum(spec[j:k])/spec.sum()),4) for j,k in zip([0,44,114,470,1800],[44,114,470,1800,4001])]
  word='';onsets=[]
  for j in range(16):
   at=start+j*slot/4.
   ix=round((at-.01)*400)
   v=f[max(0,ix-14):ix+18]
   hit=float(v.max(initial=0.))
   word+=' .:-+oX#@'[min(8,int(hit*.84))]
   onsets.append(round(hit,2))
  bars.append([i,round(float(start),5),round(float(rms),2),pitch,bands,word,onsets])
 (proof/'techform.json').write_text(json.dumps(dict(tempo=tempo,phase=offset,est=est,bars=bars,hits=strongest)),encoding='utf-8')
 for name,ids in [('a',[1,8,15,20]),('b',[26,34,41,46]),('c',[52,59,68,76]),('d',[84,95,101,110]),('e',[115,120,128,134]),('f',[139,144,148,151])]:
  hear(a,[offset+i*slot*4 for i in ids],4.46,'tech-'+name)
 guard.budget(proj,10)
if __name__=='__main__':analysis()
