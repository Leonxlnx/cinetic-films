from machine import *
import numpy as np
import soundfile as sf
from scipy import signal
from scipy.fft import rfft,irfft
from pprint import pprint

def inspect(name):
    y,sr=sf.read('sounds/'+name+'.mp3',dtype='float32')
    y=y.mean(1)
    if sr!=24000:y=signal.resample_poly(y,24000,sr)
    sr=24000
    sf.write("ref/full-"+name+".wav",y,sr)
    vals=[]
    for lo,hi in [(28,102),(115,255),(310,1800),(4300,10300)]:
        x=signal.sosfilt(signal.butter(4,[lo,hi],fs=sr,btype='band',output='sos'),y)
        power=np.mean(x[:len(x)//120*120].reshape(-1,120)**2,axis=1)
        vals.append(np.sqrt(power))
    vals=np.array(vals).T
    vals/=np.percentile(vals,97,axis=0)
    # 5 ms onset envelope
    onset=np.maximum(vals-np.roll(vals,3,axis=0),0)
    beat=onset[:,0]*1.4+onset[:,1]*.72+onset[:,2]*.55+onset[:,3]*1.23
    corr=signal.fftconvolve(beat,beat[::-1])[len(beat)-1:]
    peaks=signal.find_peaks(corr,distance=4)[0]
    peaks=sorted([p for p in peaks if 64<p<1100],key=lambda p:-corr[p])[:13]
    print(name,[(round(p*.005,3),round(12000/p,2),round(float(corr[p]/corr[0]),2)) for p in peaks])
    # harmonic sum estimates tempo between 70 and 176 bpm
    t=np.arange(68.,171.,.01)
    score=np.sum([np.interp(i*12000/t,np.arange(len(corr)),corr) for i in range(1,21)],axis=0)
    print('tempo',t[np.argmax(score)])
    pm=signal.find_peaks(beat,distance=24,prominence=.65)[0]
    print('onsets',[(int(p)*.005,round(float(beat[p]),1)) for p in sorted(pm,key=lambda i:-beat[i])[:12]])
    np.savez("ref/"+name+".npz",bands=vals,on=beat)
    for i in range(0,len(beat)//200,8):
        text=[]
        for j in range(i,i+8):
            v=vals[j*200:j*200+200]
            if len(v):text.append("".join(str(min(9,int(k))) for k in (v.mean(0)*9)))
        print(i,' '.join(text))
if __name__=="__main__":
    for n in sys.argv[1:] or ['stellar']:inspect(n)
