from get import *
import subprocess as sp,numpy as np
from scipy import signal
from scipy.io.wavfile import write
for song in sys.argv[1:]:
 y=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i',str(proj/'private'/f'{song}.mp3'),'-ac','1','-ar','16000','-f','f32le','-']),np.float32)
 dur=len(y)/16000
 env=np.abs(y[:len(y)//80*80].reshape(-1,80)).mean(axis=1)
 d=np.clip(env[2:]-env[:-2],0,.15)
 a=signal.fftconvolve(d,d[::-1])[len(d)-1:]
 peaks=signal.find_peaks(a,distance=4)[0]
 print(song,dur,'bpm',[round(12000/i,3) for i in sorted(peaks[(peaks>72)&(peaks<167)],key=lambda i:-a[i])[:4]], 'intensity',np.round(np.array([e.mean()*1e3 for e in np.array_split(env,int(dur//4))])).astype(int))
 mix=[]
 for s in [0,14,54,78,100,130,153,dur-10,dur-5]:
  z=y[round(s*16000):round((s+4.8)*16000)].copy()
  z[:600]*=np.linspace(0,1,600); z[-600:]*=np.linspace(1,0,600)
  mix.append(z)
 print([(round(i/200,3),round(float(d[i]),3)) for i in signal.find_peaks(d,height=.035,distance=35)[0][:21]])
 for i in range(3):write(proj/'proof'/f'{song}{i}.wav',16000,(np.clip(np.concatenate(mix[i*3:i*3+3]),-1,1)*32766).astype(np.int16))

