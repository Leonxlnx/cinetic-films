"""Lightweight timing measurements of the unedited recording."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
B=60/123
def timing():
    guard.budget(P,10)
    r=sf.SoundFile(str(P/'music/horizons-1.mp3'))
    rate=r.samplerate
    bins=round(.004*rate)
    env=[];low=[];high=[]
    print(rate,len(r)/rate)
    for x in r.blocks(blocksize=bins*420,dtype='float32'):
        y=x.mean(axis=1)
        n=len(y)//bins
        if n<1:continue
        y=y[:n*bins].reshape(n,bins)
        low.extend(abs(y.mean(axis=1)))
        env.extend(np.sqrt(np.mean(y*y,axis=1)))
        high.extend(np.abs(np.diff(y)).mean(axis=1))
    s=np.arange(len(env))*bins/rate
    env=np.array(env);low=np.array(low);high=np.array(high)
    np.savez_compressed(P/'review'/'timing.npz',s=s,env=env,low=low,high=high)
    for x in [env,low,high]:
        onset=np.ediff1d(np.convolve(x,[.25,.25,.25,.25],mode='same'),to_begin=0)
        strongest=s[np.argsort(-onset)[:150]]
        bins=np.linspace(0,B,41)
        score=np.histogram(strongest%B,bins)[0]
        print('phase',np.round([z for z in bins[np.argsort(-score)[:4]]],3),score.max())
    print('first peak',s[np.argmax(env>.005)],'last',s[np.where(env>.001)[0][-1]])
    for bar in range(int(s[-1]//(4*B))+1):
        m=(s>=bar*B*4)&(s<(bar+1)*B*4)
        spike=[int(np.round(np.max(y[m])*1000)) for y in [low,high]]
        mean=[int(np.round(np.mean(y[m])*1000)) for y in [env,low,high]]
        print(f'{bar:3d} {bar*B*4:6.2f}',*mean,*spike,'|'+'='*int(mean[0]/4))
if __name__=='__main__':timing()
