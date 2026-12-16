"""Contact-sheet equivalents for the sound work. Private isolated auditions only."""
from common import *
from cut import *
from scipy import ndimage
import csv
TAKES=[1530,2998,2376,3194,2384,1125,2997,2371,558,1311,2100]
def source(i):
    x,r=sf.read(f'sound/take-{i}.wav',dtype='float32')
    if x.ndim==2:x=x.mean(axis=1)
    if r!=SR:x=signal.resample_poly(x,SR,r)
    return x
def envelope(y):
    # Inspect one millisecond neighborhoods without zero-phase pre-ringing.
    n=48
    use=len(y)//n*n
    v=y[:use].reshape(-1,n)
    rms=np.sqrt(1.e-10+(v*v).mean(axis=-1))
    d=y[1:]-y[:-1]*.945
    d=np.r_[d,0.][:use].reshape(-1,n)
    high=np.sqrt(1.e-10+(d*d).mean(axis=-1))
    return rms,high
def logdb(x):return np.round(20*np.log10(np.maximum(1.e-10,x)),2)
def markers(y):
    rms,edge=envelope(y)
    s=rms*.54+edge*.46
    loc=int(s.argmax())
    lines=signal.find_peaks(s,height=.042*max(s),distance=74)[0]
    best=sorted(sorted(lines,key=lambda k:-s[k])[:11])
    points=[]
    for i in best:
        above=np.where(s[:i+1]<=.09*s[i])[0]
        if len(above):start=int(above[-1])+1
        else:start=0
        points.append((int(i),int(start),float(logdb(s[i]))))
    return dict(duration=len(y)/SR,peak=int(loc),rmsdb=float(logdb(np.sqrt((y*y).mean()))),points=points)
def save_short(y,path):
    x=signal.resample_poly(np.asarray(y),1,2)
    sf.write(path,x,24000,subtype='PCM_16')
def reel(keys,name):
    reel=[]
    spans=[]
    for t in keys:
        if isinstance(t,tuple):
            i,lo,hi=t
            y=source(i)[sample(lo):sample(hi)]
        else:
            i,lo=t,.0
            y=source(i)
            hi=len(y)/SR
        begin=sum(len(v) for v in reel)
        y=y*.79/np.max(abs(y))
        amount=min(480,len(y)//3)
        y[:amount]*=np.linspace(.0,1.,amount)
        y[-amount:]*=np.linspace(1.,.0,amount)
        reel.extend((y,np.zeros(sample(.27),np.float32)))
        spans.append([i,lo,hi,round(begin/SR,3),round((begin+len(y))/SR,3)])
    save_short(np.concatenate(reel),'refs/'+name+'.wav')
    print(name,spans,flush=True)
    return spans
def music():
    from meter import feature
    score=assemble('dry')
    y=signal.resample_poly(score.mean(axis=-1),1,4)
    db,on=feature(y)
    lo=on[:,0]*.71+on[:,1]*.24+.05*on[:,2]
    hi=on[:,3]*.28+on[:,4]*.72
    all=on.mean(axis=1)
    rows=[]
    for k in range(101):
        t=LEAD+k*BEAT
        target=round(t*200)
        values=[]
        for band in [lo,hi,all]:
            a,b=max(0,target-11),target+11
            z=a+int(np.argmax(band[a:b]))
            values.extend((round(z/200.,4),round(float(band[z]),4)))
        rows.append([k,round(t,4),frame(k),*values])
    with open('refs/music-map.csv','w',encoding='utf-8',newline='') as f:
        out=csv.writer(f)
        out.writerow(('beat','seconds','frame','lowHit','lowStrength','highHit','highStrength','mixedHit','mixedStrength'))
        out.writerows(rows)
    print('strong',sorted(sorted(rows,key=lambda a:-a[-1])[:9]),flush=True)
def main():
    gated()
    report={}
    for i in TAKES:
        y=source(i)
        data=report[str(i)]=markers(y)
        print(i,round(data['duration'],3),data['peak'],data['points'][:7],flush=True)
    report['A']=reel(TAKES[:5],'brushes')
    report['B']=reel(TAKES[5:10],'actions')
    total=report['2100']['duration']
    pts=[]
    for t,_,db in sorted(report['2100']['points'],key=lambda x:x[-1],reverse=True):
        if any(abs(t-p)<950 for p in pts):continue
        pts.append(t)
    report['C']=reel([(2100,max(0.,p*.001-.39),min(total,p*.001+.59)) for p in sorted(pts[:7])],'rope')
    save('refs/onsets.json',report)
    music()
    print(pulse(),flush=True)
if __name__=="__main__":main()
