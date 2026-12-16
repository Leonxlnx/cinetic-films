"""Visual music spotting aid. Parse the licensed recording's spectral attacks and phrasing."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from guard import gentle,budget
gentle()
import soundfile as sf
from scipy import signal
import numpy as np
x,sr=sf.read(HERE.parent/'assets/770.mp3',dtype='float32')
x=x.mean(1)
print(sr,len(x)/sr)
blocks=[(25,90),(90,220),(220,650),(650,1800),(1800,4800),(4800,11000)]
a=[]
for lo,hi in blocks:
    y=signal.sosfilt(signal.butter(2,(lo,hi),'bandpass',fs=sr,output='sos'),x)
    y=y[:len(x)//(sr//100)*(sr//100)].reshape(-1,sr//100)
    a.append(np.sqrt((y*y).mean(1)))
a=np.array(a).T
for k in range(3):
    sig=a[:,k]
    z=signal.correlate(sig,sig,mode='full')[len(sig)-1:]
    print(k,z[46:55].argmax()+46,z[180:220].argmax()+180,z[1570:1700].argmax()+1570)
b=60/117
for i in range(0,len(a),int(8*b*100)):
    sig=a[i:i+int(8*b*100)]
    p=signal.find_peaks(sig[:,0],distance=40,height=.05)[0]
    print('%6.2f'% (i/100),np.round(10*np.log10(1e-8+(sig**2).mean(0))).astype(int),np.round(p[:3]/100,2).tolist())
