"""Measure bass and snare pulses, phrase edges and melodic centers in the source."""
from fetch import *
import numpy as np
from scipy import signal
import soundfile as sf
def mapscore(name):
 guard.budget(D,10)
 x,sr=sf.read(SOUND/(name+'.mp3'),always_2d=True,dtype='float32')
 x=signal.resample_poly(x.mean(axis=1),12000,sr)
 bins={}
 for k,(lo,hi) in dict(bass=(32,130),mid=(300,1200),snap=(3000,5850)).items():
  z=signal.sosfilt(signal.butter(4,(lo,hi),btype='bandpass',fs=12000,output='sos'),x)
  d=np.sqrt(np.mean(z[:len(z)//60*60].reshape(-1,60)**2,axis=1))
  c=np.diff(np.r_[d[:2],d])
  c=np.clip(c[1:],0,None)
  acf=signal.correlate(c,c,method='fft')
  f=acf[len(c)-1:]
  p=signal.find_peaks(f,distance=4)[0]
  p=p[(p>56)&(p<430)]
  print(k,[(int(i),round(12000/int(i),2))for i in p[np.argsort(-f[p])][:7]])
  bins[k]=d
  z=signal.find_peaks(d,height=d.max()*.28,distance=38,prominence=.05*d.max())[0]
  print([round(int(i)/200,3)for i in z[:38]])
  print(''.join(' .:-=+*#%@'[min(9,int(11*v/d.max()))]for v in d[:len(d)//200*200].reshape(-1,200).max(axis=1)))
 for a in [2,12,30,50,70,90,110,130,160,190,220,245]:
  x2=x[a*12000:(a+8)*12000]
  f=np.abs(np.fft.rfft(x2*np.hanning(len(x2))))[::4]
  p=signal.find_peaks(f,distance=4)[0]
  print(a,' '.join(str(i/2)+'/'+'C Db D Eb E F Gb G Ab A Bb B'.split()[round(69+12*np.log2(i/880))%12]for i in p[np.argsort(-f[p])][:8]))
 np.savez(D/'cache'/(name+'.npz'),**bins)
if __name__=='__main__':mapscore('this')
