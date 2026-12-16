from pathlib import Path
import time,math

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
RATE=48000
C=Path(__file__).resolve().parents[1]/'cache'
ROOT=Path(__file__).resolve().parents[2]/'assets/kenney-interface'
POINTER=((16.74,.94,-.02),(20.497,.89,.1),(27.476,1.08,.24),(32.672,1.13,.225))
def xfx(name,speed,pan,gain):
    y,r=sf.read(ROOT/(name+'.ogg'),always_2d=True)
    hz=round(r*speed)
    common=math.gcd(RATE,hz)
    s=resample_poly(y.mean(axis=1),RATE//common,hz//common)[:round(.08*RATE)]
    s[:5]*=.5-.5*np.cos(np.linspace(0,np.pi,5))
    s[-84:]*=.5+.5*np.cos(np.linspace(0,np.pi,84))
    s=s/max(1.e-9,abs(s).max())
    return gain*s[:,None]*np.sqrt([1.-pan,1.+pan])
def contacts():
    root=C/'master/score.wav'
    if (C/'before-pointer/score.wav').exists():root=C/'before-pointer/score.wav'
    data,rate=sf.read(root,dtype='float32')
    assert rate==RATE
    trials=['locked','click_001','click_005','tick_001','tick_002','switch_006']
    all=[]
    for name in trials:
        takes=[];sonics=[]
        for i,(beat,speed,pan) in enumerate(POINTER):
            at=round((.041+beat*60/85)*RATE)
            patch=data[at-14400:at+20160].copy()
            gain=.13
            if name!='locked':
                add=xfx(name,speed,pan,gain)
                patch[14400:14400+len(add)]+=add
            patch[:480]*=np.linspace(0.,1.,480)[:,None]
            patch[-480:]*=np.linspace(1.,0.,480)[:,None]
            t=patch[14400:14400+3840]
            levels=[20*np.log10(abs(t).max()),20*np.log10(abs(t[:576]).std())]
            sonics.append([round(float(v),1) for v in levels])
            takes.extend([patch,np.zeros((int(.088*RATE),2))])
        print(name,sonics)
        all.append(np.vstack(takes))
    folder=C/'choices'
    sf.write(folder/'A.wav',np.vstack(all[:3]),RATE)
    sf.write(folder/'B.wav',np.vstack(all[3:]),RATE)
if __name__=='__main__':contacts()

