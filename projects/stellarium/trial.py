"""Measure native cost and compression in short runs through representative moments."""
from movie import *
# Each row represents a continuous run of an approximate editorial speed.
RUNS=[
 (0,81,12),(81,236,99),(236,326,260),(326,450,339),
 (450,657,537),(657,680,662),(680,754,694),(754,784,764),
 (784,968,942),(968,1039,1009),(1039,1150,1081),(1150,1192,1166),(1192,1269,1221),
 (1500,1641,1550),(1641,1690,1658),(1690,1721,1701),(1721,1755,1741),
 (1755,1798,1764),(1798,1980,1830),(1980,2129,2026)]
TAIL=[(1269,1300,1284),(1300,1380,1341),(1380,1412,1391),(1412,1452,1427),
 (1452,1500,1462),(2129,2157,2140),(2157,2184,2163),(2184,2232,2213),
 (2232,2290,2254),(2290,2350,2314),(2350,2421,2384),(2421,2475,2444),
 (2475,2640,2547)]
def run(o,runs):
    stage=Show(1920,4)
    stage.style=4
    path=V/(o.key+'.mp4')
    n=o.count*len(runs)
    data=[]
    print('GPU',stage.gl.info['GL_RENDERER'],report(ROOT),flush=True)
    total=clock()
    with sp.Popen(proof.command(stage.w,stage.h,None,path,n,o.crf),stdin=sp.PIPE,cwd=ROOT) as p:
        for i,(a,b,k) in enumerate(runs):
            row=dict(run=i,begin=a,end=b,at=k,first=i*o.count)
            t=clock()
            costs=[]
            for j in range(k,k+o.count):
                budget(ROOT)
                sec=clock()
                poses=shutter(j,o.samples)
                raw=stage.expose(poses)
                p.stdin.write(raw.tobytes())
                costs.append((j,len(poses),round(clock()-sec,5)))
                if o.still and j==k+o.count//2:save(raw,V/f'{o.key}-{j:04}.png')
            row['seconds']=clock()-t
            row['samples']=costs
            mean=np.median([cost/count for frame,count,cost in costs[1:]])
            row['projected']=float(mean)*sum(len(shutter(j,o.samples))for j in range(a,b))
            data.append(row)
            print(k,'%.2fs, normally %.1f ms per sample, %.1fs projected'%(row['seconds'],1000.*mean,row['projected']),report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-total
    estimate=sum(r['projected']for r in data)
    (V/(o.key+'-timings.json')).write_text(json.dumps(dict(runs=data,seconds=elapsed,estimate=estimate,sha256=digest(path)),indent=2),encoding='utf8')
    print(path,elapsed,'s',estimate,'s projected for',sum(b-a for a,b,k in runs),'frames',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='native1')
    p.add_argument('--count',type=int,default=10)
    p.add_argument('--still',action='store_true')
    p.add_argument('--samples',type=float,default=1.)
    p.add_argument('--crf',type=float,default=15.)
    p.add_argument('--runs',nargs='*',type=int)
    p.add_argument('--tail',action='store_true')
    o=p.parse_args()
    run(o,(TAIL if o.tail else RUNS) if not o.runs else list(zip(o.runs[::3],o.runs[1::3],o.runs[2::3])))

