from base import *
from audition import capture
import numpy as np
import soundfile as sf
from scipy import signal
def pair(tag,when,n=12,name='study',mono=False,edit=None):
    f=24000 
    if edit:
        y=np.vstack([capture(AUDIO/(tag+'.mp3'),s,d,f) for s,d in edit])
    else:y=capture(AUDIO/(tag+'.mp3'),when,n,f)
    high=signal.sosfilt(signal.butter(2,80,'high',output='sos',fs=f),y,axis=0)
    avg=np.sqrt((high**2).mean())
    y*=.116/avg
    y*=min(1.,.959/abs(y).max())
    y[:180]*=np.linspace(.0,1.,180)[:,None]
    y[-6240:]*=np.linspace(1.,.0,6240)[:,None]
    dst=SEE/(tag+'-'+name+'.wav')
    if mono:
        y=signal.resample_poly(y.mean(axis=1),2,3)
        f=16000
    sf.write(dst,y,f)
    print(tag,dst.name,len(y)/f,flush=True)
if __name__=='__main__':
    for t in ('h8','i2','i1'):
        p=AUDIO/(t+'.mp3')
        duration=sf.info(p).duration
        bar=240./dict(h8=122,i2=105,i1=120)[t]
        times=[bar*round(duration*point/bar)for point in (.07,.27,.39,.66,.85)]
        for k,x in enumerate([times[:3],times[3:]+[duration-bar-.274]]):
            pair(t,x[0],name='sections'+str(k),mono=True,edit=[(a,bar)for a in x])
        print('bars',t,times,duration-bar-.274,duration)
    pair('h8',63.173,name='finalist',mono=True)
    pair('i2',55.04,name='finalist',mono=True)
    pair('i1',53.923,name='finalist',mono=True)
