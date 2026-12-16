from studio import *
import subprocess as sp
from scipy.signal import find_peaks
def source():
 z=sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i',str(R/'sound/trailer.mp3'),'-ac','1','-ar','12000','-f','f32le','pipe:1'])
 return np.frombuffer(z,np.float32)
if __name__=='__main__':
 guard.budget(R,10)
 a=source()
 # 128 bins over 5ms hops
 hop=60
 v=np.lib.stride_tricks.sliding_window_view(a,256)[::hop]
 d=np.abs(np.fft.rfft(v*np.hanning(256).astype('float32')))
 flux=np.clip(np.diff(np.sqrt(d),axis=0),0,None).sum(1)
 out=[]
 for p in find_peaks(flux,distance=30,prominence=np.percentile(flux,77))[0]:
  out.append([round(p/200+.012,3),float(flux[p])])
 out=np.asarray(out)
 peaks=out[:,1]
 print('Track hits (s)')
 for i in range(0,110,10):
  print(i,' '.join('%.3f(%d)'%(t,f) for t,f in out if i<=t<i+10 and f>np.percentile(peaks,30)))
 np.save(str(R/'data/onsets.npy'),out)
 for n in range(90,180):
  phases=np.exp(1j*2*pi*out[:,0]*n/60)
  if abs((phases*peaks).sum())/peaks.sum()>.3:print('BPM',n, np.angle((phases*peaks).sum())/2/pi)


