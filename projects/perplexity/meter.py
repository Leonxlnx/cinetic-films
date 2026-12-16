"""Quick spectral note sheet of the 24 kHz musical audition. CPU only."""
from machine import *
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import find_peaks
sr,x=read('ref/arrangement-A.wav')
x=x.astype('f')/32768
hop=sr//120
f=np.lib.stride_tricks.sliding_window_view(x,4*hop)[::hop]
m=np.abs(np.fft.rfft(f*np.hanning(f.shape[1]),axis=1))
freq=np.fft.rfftfreq(f.shape[1],1./sr)
energy=[]
for lo,hi in ((20,175),(175,560),(560,3600),(3600,11000)):
    band=m[:,(freq>=lo)&(freq<hi)]
    res=np.maximum(0,band-np.roll(band,3,axis=0))
    a=np.sqrt(np.sum(res*res,axis=1))
    energy.append(a/np.percentile(a,99))
energy=np.stack(energy,1)
a=energy@np.array([.97,.91,.89,.82])
marks=find_peaks(a,distance=11,prominence=.51,height=.58)[0]
notes=[]
for j in marks:
    fr=(j+1.)/2.
    t=fr/60.
    bin=energy[j]
    notes.append((int(round(fr)),round(t,4),tuple(np.round(100*bin).astype(int))))
lines=[]
for f,t,bar in notes:
    lines.append(f'{f:4d}  {t:07.4f} s   '+' '.join(f'{v:3d}' for v in bar))
Path('ref/attacks.txt').write_text('\n'.join(lines))
for sec in range(0,45,3):
    print(f'{sec:02}-{sec+3:02}',', '.join('%d/%d%s'%(f,sum(bar),'BPMH'[np.argmax(bar)]) for f,t,bar in notes if sec<=t<sec+3 and sum(bar)>70))
