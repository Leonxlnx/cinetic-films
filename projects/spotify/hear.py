import sys, os, re, hashlib, subprocess, json, urllib.parse
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
from scipy import signal
guard.budget(H)
for name in sys.argv[1:]:
    p=H/'recordings'/f'{name}.mp3'
    x,sr=sf.read(p,dtype='float32')
    x=x.mean(axis=1)
    n=round(.01*sr)
    db=20*np.log10(1e-8+np.sqrt(np.mean(np.square(x[:(len(x)//n)*n].reshape(-1,n),dtype='float64'),axis=1)))
    on=np.maximum(0,np.diff(np.maximum(db,-48)))
    corr=signal.correlate(on-on.mean(),on-on.mean(),mode='full')[len(on)-1:]
    peaks,_=signal.find_peaks(corr[35:70],distance=3)
    print(name,round(len(x)/sr,3),[round(6000/(p+35),2) for p in sorted(peaks,key=lambda p:-corr[35+p])[:4]])
    d=np.sqrt(np.mean(np.square(x[:(len(x)//sr)*sr].reshape(-1,sr),dtype='float64'),axis=1))
    print("  "+''.join(' .:~=+vXX##4%%%$RH'[min(17,max(0,int(np.log10(1e-10+a)*13+23)))] for a in d))
    peaks=np.array([np.sum(d[i:i+7]) for i in range(len(d)-7)])
    a=1; b=np.argmax(peaks[10:])+10; peaks[max(0,b-28):b+28]=0
    c=np.argmax(peaks[20:])+20
    when=[a,*sorted([b,c]),len(d)-7]
    print('windows',when)
    arr=[]
    for t in when:
        y=x[t*sr:(t+7)*sr].copy()
        y[:500]*=np.linspace(0,1,500)
        y[-2000:]*=np.linspace(1,0,2000)
        arr.append(y)
    y=signal.resample_poly(np.concatenate(arr),16000,sr)
    sf.write(H/'review'/f'{name}.wav',y/(np.max(abs(y))+.001)*.9,16000)
