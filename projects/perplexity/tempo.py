from machine import *
import numpy as np
from scipy import signal
from pathlib import Path
import soundfile as sf
def inspect(fname,tempo):
 d=np.load('ref/'+fname+'.npz')
 y=d['bands'];beat=d['on']
 print(fname,len(beat)/200)
 for k in np.arange(0,len(beat)/200,11.27):
    x=beat[round(k*200):round((k+11.27)*200)]
    p=signal.find_peaks(x,distance=14,prominence=.05)[0]
    p=np.sort(p[np.argsort(-x[p])[:13]])
    e=y[p+round(k*200)]
    bands=np.argmax(e*e,axis=1)
    print(f'{k:05.2f}'," ".join(f'{(v/200+round(k*200)/200):5.3f}{"KHCS"[b]}{int(round(arr*10)):02d}' for v,b,arr in zip(p,bands,x[p])))
 # Search for a stable eighth grid in different regions
 for k in np.arange(0,len(beat)/200,11.27):
    m0=round(k*200);m1=round((k+11.27)*200)
    v=beat[m0:m1]
    sub=np.arange(.173,.180,.00005)
    time=(np.arange(len(v))+m0)/200
    strength=np.sum(v[:,None]**1.5*np.exp(-2j*np.pi*time[:,None]/sub),0)
    q=np.argmax(abs(strength))
    print('%7.3f %7.3f %7.3f %6.3f'%(k,sub[q]*8,15/sub[q],np.angle(strength[q])*sub[q]/-6.283))
if __name__=="__main__":inspect("stellar",85.23)
