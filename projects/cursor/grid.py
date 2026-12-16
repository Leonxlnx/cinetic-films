"""Find a native drum lattice and harmonic transitions in the selected track."""
from common import *
import numpy as np
from scipy import signal
from math import *
raw=np.load('refs/all-out-1-pulse.npz')
db,on=raw['db'],raw['on']
weight=on[:,0]*.72+on[:,1]*.19+.09*on[:,3]
sr=200.
if __name__=="__main__":
    for bmp in np.arange(141.975,142.045,.005):
        period=sr*60/bmp
        phase=(np.arange(len(weight))%period)/period
        angles=np.exp(2j*pi*phase)
        total=np.sum(weight*angles)
        print(round(bmp,3),round(abs(total),3),round(float(np.angle(total)/2/pi*60/bmp),5))
    for k in range(0,187,4):
        t=k*4*60/142.
        center=round(t*sr)
        a,b=max(0,center-4),center+int(4*4*period)
        d=10*np.log10(1.e-10+(10**(.1*db[a:b])).mean(axis=0))
        v=[]
        for j in range(0,16):
            ref=round(sr*(t+60*j/142.))
            section=weight[ref:ref+18]
            v.append((np.argmax(section)*5,max(section)))
        print(k,round(t,3),''.join(map(lambda h:'.*@#'[int(min(3.,h[1]*3.))],v)),[int(h[0]) for h in v[:4]],np.rint(d).astype(int).tolist())
