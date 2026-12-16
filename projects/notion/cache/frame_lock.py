"""Transcribe world-space contact error in the actual changing-camera chase."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import json,numpy as np
from cut import *
from stride_revision import toes
from finale_revision import *

def track(b,mini=False):
    if not mini:
        t=(b-52.)*4/7
        phase,rate,airborne=bound(b)
        release=ease(b,67.17,68.61,1.78)
        pose=pulse(b,64.,.71)
        push=ease(b,66.86,69.34,1.76)
        dx=-349+62*sin(t*1.41)+87*pose+1640*push
        th=-6.+4*sin(t*2.7)-10*pose
        size=1.14
        travel=footprints(b,phase)
        stride=366.52
        lift=125*airborne+123*release
    else:
        u=step(b,69.37,74.51)
        dx=mix(-1177.,1236.,u)+79.*sin(pi*2*u)
        phase=(dx+1126.)/326.+.08
        bark=pulse(b,73.09,.24)
        size=.486+.034*bark
        lift=41.*bark
        travel=326./size
        stride=0.
        th=-4.-7.*bark
    feet=toes(phase,th,travel)
    feet[:,0]=(feet[:,0]-(travel*phase if mini else 0.))*size+dx+stride*phase
    feet[:,1]=feet[:,1]*size+lift
    return feet

def sweep(a,z,mini,scale=60):
    frames=np.arange(round(sec(a)*scale),round(sec(z)*scale))
    samples=np.stack([track(beat(j/scale),mini) for j in frames])
    output=[]
    for i,leg in enumerate(('near fore','far fore','near hind','far hind')):
        ok=samples[:,i,1]<.5
        windows=np.flatnonzero(ok&(~np.r_[False,ok[:-1]]))
        for k in windows:
            stop=k
            while stop+1<len(ok) and ok[stop+1]:stop+=1
            r=samples[k:stop+1,i,0]
            if len(r)>1:
                output.append(dict(leg=leg,start=round(beat(frames[k]/scale),4),stop=round(beat(frames[stop]/scale),4),
                                   slide=round(float(np.ptp(r)),3)))
    output.sort(key=lambda t:-t['slide'])
    return output
if __name__=='__main__':
    data={}
    for key,a,z,mini in [('running',53.52,67.41,False),('mini',69.85,74.05,True)]:
        motion=sweep(a,z,mini,120)
        data[key]=motion
        q=np.array([p['slide'] for p in motion]);print(key,len(motion),'median',np.median(q),'p95',np.quantile(q,.95),'max',q.max())
        for shot in motion[:6]:print(shot)
    (D/'prev'/'locked-gait.json').write_text(json.dumps(data,indent=2),'utf8')

