"""Flag editorial discontinuities for inspection. Differences alone never approve a frame."""
from pathlib import Path
import json,sys,statistics
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle
gentle()
def assess(tag):
    base=ROOT/'research'/tag
    timeline=json.loads((base/'study.json').read_text('utf8'))
    rows=json.loads((base/'movement.json').read_text('utf8'))['values']
    assert [r[0] for r in rows]==list(range(1,timeline['frames']))
    jumps=[];quiet=[];start=None
    for i,(k,e,b,m,c) in enumerate(rows):
        if i<7 or i>=len(rows)-7:continue
        side=[v[1] for v in rows[i-6:i]+rows[i+1:i+7]]
        ratio=e/max(.15,statistics.median(side))
        change=abs(b-rows[i-1][2])
        if e>14 or ratio>3.5 and e>.68 or change>9.:
            jumps.append((k,e,round(ratio,2),round(change,2)))
        if e<.21 and start is None:start=k
        if e>=.21 and start is not None:
            if k-start>=19:quiet.append([start,k-1])
            start=None
    if start:quiet.append([start,rows[-1][0]])
    cuts=[]
    for label,first,stop in timeline['boundaries']:
        row=rows[max(first-1,0):stop-1]
        top=max(row,key=lambda r:r[1])
        cuts.append(dict(name=label,first=first,stop=stop,mean=round(statistics.mean(r[1] for r in row),3),
                        low=min(r[1] for r in row),peak=top[:2],crossing=[r[1] for r in rows[max(first-3,0):first+2]]))
    jumps.sort(key=lambda r:r[2],reverse=True)
    (base/'intervals.json').write_text(json.dumps(dict(cuts=cuts,quiet=quiet,jumps=jumps),indent=2),'utf8')
    print('Quiet',quiet)
    print('Inspect',jumps[:19])
    print('Top',[(r['name'],r['peak'],r['mean']) for r in cuts])
if __name__=='__main__':assess(sys.argv[1])
