"""Read short sound recordings and locate usable attacks. No rendering."""
from machine import *
import numpy as np
import soundfile as sf
from taps import LABELS,load_file

def analysis(y,sr):
    n=max(1,int(round(sr*.001)))
    a=y[:(len(y)//n)*n].reshape(-1,n)
    rms=np.sqrt(1.e-10+(a*a).mean(1))
    db=np.log10(rms)*20.
    hp=np.diff(y,prepend=0.)
    h=hp[:(len(y)//n)*n].reshape(-1,n)
    top=np.sqrt(1.e-10+(h*h).mean(1))
    row=np.maximum(.0,np.diff(rms,n=1,prepend=0.))+.18*rms
    onset=np.maximum(.0,np.diff(top,n=1,prepend=0.))+.34*top
    def peaks(score,minp=.025):
        selected=[]
        for i in np.argsort(-score):
            if score[i]<score.max()*minp or len(selected)>=12:break
            t=i*n/sr
            if min([1.]+[abs(p-t) for p in selected])<.064:continue
            selected.append(t)
        return ' '.join(f'{t:.4f}/{int(round(db[int(round(t*sr/n))])):d}' for t in sorted(selected))
    print('full',peaks(row))
    print('high',peaks(onset,.026))
def level(y):
    g=20.*np.log10(max(1.e-8,np.sqrt(np.mean(y*y))))
    return round(g,1)
if __name__=="__main__":
    for key in LABELS:
        y,sr=sf.read(load_file(key),dtype='float32',always_2d=True)
        print(key,sr,len(y)/sr,y.shape[1],level(y))
        analysis(y.mean(-1),sr)
    y,sr=sf.read('ref/arrangement-A.wav',dtype='float32')
    print('music one-second rms')
    for j in range(0,45,5):
        print(j,[level(y[sr*sec:sr*(sec+1)]) for sec in range(j,j+5)])
