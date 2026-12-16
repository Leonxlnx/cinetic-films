"""A batch of native, scored excerpts and a conservative master-time estimate.
Each excerpt has the same exposure rules, compression and dimensions as a master.
Use the serial queue from the workspace. Requires cache/score.wav.
"""
from pathlib import Path
import sys,time,json,math,statistics
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
import render as r
from clockwork import T,FPS,FRAMES

# Each category lists the half-open range for one proof and the shots it models.
# Adjacent ranges in the same shot use a common render cost model.
SAMPLES={
    'felt':((7,49),[(0.,4.)]),
    'lift':((711,764),[(24.,36.)]),
    'metal':((1596,1659),[(52.,68.),(72.,76.)]),
    'dust':((2265,2332),[(76.,83.)]),
    'lock':((2661,2734),[(83.,r.FINISH_THREE)]),
    'labels':((457,490),[(5.9,7.3),(15.41,16.38),(18.76,20.57),(38.93,40.06)]),
    'repeat':((1273,1328),[(43.74,45.01),(47.11,48.63)]),
    'type':((349,393),[(4.,5.9),(7.3,15.41),(16.38,18.76),(20.57,24.),(36.,38.93),
                       (40.06,43.74),(45.01,47.11),(48.63,52.),(68.,72.),(r.FINISH_THREE,100.1)])
}
def category(i):
    beat=i/(T*FPS)
    groups=[a for a,(_,ranges) in SAMPLES.items() if any(lo<=beat<hi for lo,hi in ranges)]
    if len(groups)!=1:raise RuntimeError('Bad estimate category '+str(i))
    return groups[0]

def estimate(receipts):
    per={}
    for name,obj in receipts.items():
        rows=obj['frames']
        n=len(rows)
        overhead=(obj['wall']-sum(x['cost'] for x in rows))/n
        costs=[x['cost']/x['samples'] for x in rows if category(x['frame'])==name]
        spread=statistics.quantiles(costs,n=4)
        per[name]=[statistics.mean(costs),max(spread[-1],statistics.mean(costs)),overhead]
    result=[]
    blocks=[]
    for a,d in zip(master.CUTS,master.CUTS[1:]):
        subtotal=[0.,0.]
        counts=[]
        for i in range(a,d):
            label=category(i)
            if label not in per:continue
            n=r.shutter(i/(T*FPS))
            counts.append(n)
            avg,hi,base=per[label]
            subtotal[0]+=avg*n+base
            subtotal[1]+=hi*n+base
        result.append(dict(bounds=[a,d],samples=sum(counts),seconds=subtotal[0],upper_seconds=subtotal[1]*1.17))
    return dict(per_sample=per,parts=result,minutes=sum(x['seconds'] for x in result)/60.,
                upper_minutes=sum(x['upper_seconds'] for x in result)/60.)

def main(directory):
    directory.mkdir(exist_ok=True,parents=True)
    records={}
    p=master.PARAM
    studio=r.Studio(p['width'],p['quality'])
    r.prepare_stage(studio);r.prepare_resonator(studio)
    original=r.photo
    cache=directory/'speed.json'
    def measured(studio,sec,samples):
        t=time.perf_counter()
        rgb=original(studio,sec,samples)
        cost=time.perf_counter()-t
        stats.append(dict(frame=round(sec*FPS),samples=samples or r.shutter(sec/T),cost=cost))
        return rgb
    try:
        r.photo=measured
        for name,((first,last),ranges) in SAMPLES.items():
            dest=directory/(name+'.mp4')
            stats=[]
            t=time.perf_counter()
            r.film(studio,dest,first,last,FPS,p['crf'],p['samples'],False,p['preset'])
            total=time.perf_counter()-t
            streams=master.check_video(dest,last-first,p['width'],True)
            err=master.verify_pts(dest,last-first)
            records[name]=dict(frames=stats,wall=total,bounds=[first,last],streams=streams,pts=err)
            print(name,len(stats),'frames',round(total,1),'seconds',round(len(stats)/total,2),'fps',flush=True)
            data=dict(proofs=records,recipe=p,signature=master.signature(),estimate=estimate(records))
            cache.write_text(json.dumps(data,indent=2),encoding='utf8')
    finally:r.photo=original
    print(json.dumps(data['estimate'],indent=2))
if __name__=='__main__':main(master.ROOT/'cache'/'native')
