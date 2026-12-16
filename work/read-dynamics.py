from pathlib import Path
import numpy as np,json
def runs(flag):
    flag=np.r_[False,flag,False].astype('i')
    return np.where(np.diff(flag)==-1)[0]-np.where(np.diff(flag)==1)[0]
def summary(f):
    r=json.loads(f.read_text());a=np.array(r['data']);dt=r['fps']
    if not len(a):return
    span=max(.1,r['span'])
    luma=a[:,3]
    med=a[:,0]/span
    ease=np.convolve(med,[.2,.6,.2],'same')
    active=a[:,2]/span
    n=len(med)
    quiet=runs((active<.019)&(a[:,1]<.011))
    hard=runs(active>.43)
    longquiet=quiet[quiet>=4]
    longhard=hard[hard>=3]
    # Distinct waves of visual change. Find strong peaks and merge neighbors within 0.6s.
    hits=(ease[1:-1]>=np.maximum(ease[:-2],ease[2:]))&(ease[1:-1]>np.percentile(ease,67))
    chosen=[]
    for x in sorted(np.where(hits)[0]+1,key=lambda i:-ease[i]):
        if not any(abs(i-x)<7 for i in chosen):chosen.append(x)
    intervals=np.diff([0]+sorted(chosen)+[len(med)])/dt
    strong=np.where(ease>20)[0]
    end=(n-strong[-1])/dt if len(strong) else -1
    return np.array([n/dt,np.mean(active<.019),np.mean(active>.43),np.percentile(med,50),np.percentile(med,95),np.median(intervals),np.percentile(intervals,90),np.max(longquiet,initial=0)/dt,np.max(longhard,initial=0)/dt,end])
rows=[]
for f in sorted(Path('work/dynamics').glob('*.json')):
    x=summary(f)
    if f.stem.startswith('ref'):rows.append(x)
    if x is None:continue
    print(f'{f.stem:10}', ' '.join(f'{v:5.2f}' for v in x))
print('medians   ',' '.join(f'{v:5.2f}' for v in np.median(rows,axis=0)))

