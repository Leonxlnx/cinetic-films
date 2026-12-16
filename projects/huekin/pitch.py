"""Document pitched language, edit joints and the first prominent strikes."""
from audio import *
NAMES="C C# D Eb E F F# G Ab A Bb B".split()
def note(f):
 m=round(69+12*math.log2(f/440))
 return NAMES[m%12]+str(m//12-1)
def instrument(x):
 y=np.abs(np.fft.rfft(mono(x)*np.hanning(len(x)),65536))
 f=np.arange(len(y))*RATE/65536
 peaks=signal.find_peaks(y,distance=11)[0]
 low=sorted([(float(y[k]),f[k]) for k in peaks if 36<f[k]<180],reverse=True)[:2]
 high=sorted([(float(y[k]),f[k]) for k in peaks if 180<f[k]<1100],reverse=True)[:3]
 return ' '.join(f'{note(freq)}({freq:.1f})' for _,freq in low+high)
def shifts(k,x):
 t=row(len(x))
 z=np.abs(mono(x))
 n=24
 a=z[:len(z)//n*n].reshape(-1,n)
 p=np.sqrt(np.mean(a*a,axis=-1))
 e=np.where(dbv(p/peak(p))>-18)[0][0]
 return f'{k} +{e*1000*n/RATE:.1f} ms'
if __name__=='__main__':
 grains()
 for name in ('D','E'):
  x=phrases(name)
  sf.write(DIR/f'option-{name}.wav',x*.8,RATE,subtype='PCM_16')
  if name=='D':
   for i in [0,1,2,3,4,5,7,8,10,12,16,19,24,26,28,30,32,34,36,38,40,41,42,44,47,48,50,52,54,56,60,64,68,72,76,80,84,86,88,90,92,93,94]:
    a=clock(B*i)
    q=x[a:clock(B*(i+.98))]
    print(i,round(i*B*60),instrument(q),round(dbv(RMS(q)),2),shifts(i,q))
   print('peak',peak(x),dbv(RMS(x)))
