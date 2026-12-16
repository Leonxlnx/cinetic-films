from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import subprocess
import numpy as np
from scipy import signal
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(D/'audio/neon.mp3'),'-ac','1','-ar','12000','-f','f32le','-']),'<f4')
hop=60
parts=np.lib.stride_tricks.sliding_window_view(x,512)[::hop]
onsets=[]
window=np.hanning(512).astype('f4')
bands=[]
for n in range(0,len(parts),600):
 p=np.abs(np.fft.rfft(parts[n:n+600]*window))
 onsets.extend(np.log(p*.3+1.))
 bands.extend(np.stack([np.sqrt((p[:,l:h]**2).mean(axis=1)) for l,h in [(1,5),(5,30),(30,70),(70,210)]],axis=1))
p=np.stack(onsets);del onsets
flux=np.sum(np.maximum(0.,np.diff(p,axis=0)),axis=1);flux-=np.mean(flux)
xc=signal.correlate(flux,flux)[len(flux)-1:]
print('Tempo',sorted([(round(float(xc[i]/xc[0]),3),round(12000/int(i),2)) for i in signal.find_peaks(xc)[0] if 57<i<260],reverse=True)[:12])
b=np.stack(bands)
for i in range(0,len(flux),1600):
 chunk=b[i:i+1600]
 print('%3d s, %4d'%(i/200,np.sum(np.maximum(0,flux[i:i+1600]))),np.round((chunk**2).mean(axis=0)**.5,2))
np.savez(D/'cache/tempo.npz',env=b,flux=flux)

