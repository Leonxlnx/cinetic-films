"""Listen to and measure every original, then choose its short contact sections by ear."""
from music import *
from field import FOLIO
import itertools

def clean(y,peak=.9):
 return y*peak/(np.max(abs(y))+1.e-7)
def cents(h):
 semis=12.*math.log2(h/440.)+69.
 midi=round(semis)
 note='C C# D Eb E F F# G Ab A Bb B'.split()[midi%12]
 return note+str(midi//12-1)
def partial(y,sr,limit=2200.,n=4):
 clip=y[:round(sr*.9)]
 nfft=sr
 spec=np.abs(np.fft.rfft(clip*np.hanning(len(clip)),nfft))
 spec[:40]=0
 idx=signal.find_peaks(spec[:round(limit)],distance=17)[0]
 idx=sorted(idx,key=lambda i:-spec[i])[:n]
 return ' '.join(f'{i}({cents(i)})' for i in idx)
def contacts(a,rate,period=.00175):
 n=round(rate*period)
 chunks=a[:(len(a)//n)*n].reshape(-1,n)
 powers=np.sqrt(np.mean(chunks*chunks,axis=1))
 peaks=np.max(np.abs(chunks),axis=1)
 dbs=20*np.log10(1e-8+powers/np.max(powers))
 peaks_db=20*np.log10(1.e-8+peaks/np.max(peaks))
 deriv=np.diff(dbs,prepend=dbs[0])
 onset=(np.maximum(deriv,0.)+1.1)*np.clip((dbs+40.)/40.,0.,1.)
 candidates=signal.find_peaks(onset,distance=round(.032/period),prominence=.91)[0]
 candidates=sorted(candidates,key=lambda i:-onset[i])[:14]
 times=[(round(float(i*n*1e3/rate),2),round(float(dbs[i]),1)) for i in sorted(candidates)]
 idx=signal.find_peaks(peaks_db,distance=round(.04/period),prominence=6.)[0]
 loud=sorted(idx,key=lambda i:-peaks_db[i])[:10]
 pts=[(round(float(i*n*1e3/rate),2),round(float(peaks_db[i]),1)) for i in sorted(loud)]
 strong=np.flatnonzero(peaks_db>-25.)
 lo=round(float(n*strong[0]/rate),5);hi=round(float(n*strong[-1]/rate),5)
 return dict(onset=times,attack=pts,extent=(lo,hi))
def sources():
 takes=[];records={}
 for code in FOLIO:
  path=private/f'fx{code}.wav'
  m=decode(path,48000)
  y=np.mean(m,axis=1)
  info=contacts(y,48000)
  n0=round(info['extent'][0]*48000)
  tone=partial(y[n0:n0+24000],48000)
  print(code,'sec',round(len(y)/48000.,3),'first/last',info['extent'],'pitch',tone,'peak t,dB',info['attack'],flush=True)
  records[code]=dict(duration=len(y)/48000.,tone=tone,**info)
  sample=clean(y)
  takes.append(resample(sample,1,3))
 gap=np.zeros(7200,dtype='f4')
 audio=[];count=0
 for i,take in enumerate(takes):
  if list(FOLIO)[i]=='2650':take=take[:57200]
  if count+len(take)>275000:
   write(proof/'field-a.wav',np.concatenate(audio),16000)
   count=0;audio=[]
  print('listen',list(FOLIO)[i],round(count/16000.,3))
  audio.extend([take,gap]);count+=len(take)+len(gap)
 write(proof/'field-b.wav',np.concatenate(audio),16000)
 (proof/'raw-contacts.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
def variants():
 sr=16000;x=source(sr,False);segments=[]
 for i,(lead,tail,lift) in enumerate([(19,100,5.9),(29,0,5.9),(31,-21,5.9),(31,-16,7.7)]):
  spec=[(b,o,d,t,h) if b!=14 else (14,0,lift,lead,tail) for b,o,d,t,h in ARR['ee']]
  ARR['candidate']=spec
  aud=weave(x,'candidate',sr)[:,0]
  q=round(14*BAR*sr)
  if i==3:
   # Reserve an intentional dry breath before the return.
   v=np.arange(len(aud))
   gain=np.interp(v,[q-2400,q-980,q-240,q-23],[1.,.12,.11,1.])
   aud*=gain
  clip=aud[round(q-.73*sr):round(q+2.49*sr)].copy()
  clip[:240]*=np.linspace(.0,1.,240);clip[-720:]*=np.linspace(1.,.0,720)
  segments.extend([clip,np.zeros(9800,dtype='f4')])
  print('break',i,round(float(level(aud[q-110:q+220])),2))
 write(proof/'brakes.wav',clean(np.concatenate(segments)),sr)
 # At the bar level get the harmonic centers and mark strong transients for the movement edit.
 aud=weave(x,'ee',sr)[:,0]
 fl,b=flux(aud,sr)
 for j in range(21):
  mid=j*BAR
  seg=aud[round((mid+.065)*sr):round((mid+.87)*sr)]
  s=round(mid*200);stop=round((mid+BAR)*200)
  f0=fl[s:stop]
  idx=signal.find_peaks(f0,distance=21)[0]
  selected=sorted(idx,key=lambda i:-f0[i])[:6]
  print(f'f{j*129:04}',partial(seg,sr,850,3),[round((s+i+3)*.3,1).item() for i in sorted(selected)])
if __name__=='__main__':
 guard.budget(proj,10)
 if 'fx' in sys.argv:sources()
 if 'breaks' in sys.argv:variants()
