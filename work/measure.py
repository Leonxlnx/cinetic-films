from pathlib import Path
import numpy as np,json
exec(Path('work/read-dynamics.py').read_text(encoding="utf-8").split("rows=[]")[0])
data=Path("work/dynamics")
files=sorted(data.glob('ref*.json'))
refs=np.array([summary(f) for f in files])
totals=[len(json.loads(f.read_text())['data']) for f in files]
print('references',len(files),'sampled seconds',round(sum(totals)/12,1),'frames',sum(totals))
for label,a in [('all',refs),('>=35',refs[refs[:,0]>=35]),('>=25',refs[refs[:,0]>=25]),('<25',refs[refs[:,0]<25])]:
    b=np.quantile(a,[.25,.5,.75],axis=0)
    print(label,len(a),'median / upper quartile IQR of spacing and peak')
    print(b[:,[0,1,2,4,5,6,7,8]].round(2).tolist())
def label_log(f):
    r=json.loads(f.read_text());a=np.array(r['data']);dt=r['fps']
    span=max(.1,r['span'])
    luma=a[:,3]
    med=a[:,0]/span
    ease=np.convolve(med,[.2,.6,.2],'same')
    active=a[:,2]/span
    n=len(med)
    quiet=(active<.019)&(a[:,1]<.011)
    hard=active>.43
    hits=(ease[1:-1]>=np.maximum(ease[:-2],ease[2:]))&(ease[1:-1]>np.percentile(ease,67))
    chosen=[]
    for x in sorted(np.where(hits)[0]+1,key=lambda i:-ease[i]):
        if not any(abs(i-x)<7 for i in chosen):chosen.append(x)
    intervals=np.diff([0]+sorted(chosen)+[len(med)])/dt
    def spans(mask):
        z=np.diff(np.r_[False,mask,False].astype('i'))
        pairs=sorted(zip(np.where(z>0)[0],np.where(z<0)[0]),key=lambda p:p[0]-p[1])
        return [[round(p/12,2),round(q/12,2)] for p,q in pairs if q-p>=8][:4]
    return dict(name=r['name'],quiet=spans(quiet),large=spans(hard),peaks=[round(i/12,3) for i in sorted(chosen)],median=round(float(np.median(intervals)),3))
info={f.stem:label_log(f) for f in sorted(data.glob('*.json'))}
Path('work/motion-insights.json').write_text(json.dumps(info,indent=2))
for k,v in info.items():
    if k.startswith('ref'):continue
    print(k,v['quiet'],v['large'],v['median'])

