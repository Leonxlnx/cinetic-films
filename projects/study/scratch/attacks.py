"""What the audience hears relative to each annotated sample, after speed and envelope."""
from pathlib import Path
import sys,json,time
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
import tones as score
import numpy as np
from scipy import ndimage
from collections import defaultdict
def kind(c):
    name=c['recording']
    if name.startswith('ui/'):return name.split('/')[-1]
    if name=='bar':return 'bar '+str(round(c['speed']*score.HIT/score.ROOT)) if c['action']!='Low fifth' else 'bar 5 soft'
    if name=='block':return 'block'
    if name=='chalk' and c['attack']==.031:return 'chalk tap'
    return 'bed '+name
def excerpt(row):
    return score.sample(**{k:row[k] for k in ('recording','trim','attack','speed','rms_db','pan','passband','taper','reverse')})
def names(c):
    y,p=excerpt(c)
    if c['attack_sample']-c['start_sample']!=p:raise ValueError(c)
    amp=np.abs(y).max(axis=1)
    power=np.mean(y.astype('d')**2,axis=1)
    peak=amp.max()
    echo={}
    for db in (6,12,18):
        k=np.flatnonzero(amp>=peak*score.db(-db))[0]
        echo['onset_'+str(db)]=int(k-p)
    for n in (1,2,4,8,16):
        j=48*n
        v=ndimage.uniform_filter1d(power,size=j,mode='constant')
        echo['body_'+str(n)]=int(v.argmax()-p)
    echo['peak']=int(amp.argmax()-p)
    return dict(action=c['action'],recording=c['recording'],kind=kind(c),
                start=c['start_sample'],attack=c['attack_sample'],frame=c['frame'],speed=c['speed'],
                source=round(c['attack']*48000),attack_db=round(float(20*np.log10(peak)),3),offsets=echo)
def generate(plan):
    return [names(c) for c in plan]
if __name__=='__main__':
    source=WORK/'scratch'/(sys.argv[1] if len(sys.argv)>1 else 'theorem-d')/'sound'/'cues.json'
    tic=time.monotonic()
    report=generate(json.loads(source.read_text()))
    print('Elapsed',round(time.monotonic()-tic,3))
    (WORK/'scratch'/'acoustics.json').write_text(json.dumps(report,indent=2))
    field=('onset_18','onset_12','peak','body_2','body_4','body_8','body_16')
    print(f'{"Group":18} {"n":>4} '+''.join(f'{k:>16}' for k in field))
    for key in sorted({i['kind'] for i in report}):
        rows=[i for i in report if i['kind']==key]
        def extent(k):
            values=[i['offsets'][k]/48 for i in rows]
            a,b=min(values),max(values)
            return f'{a:.2f}..{b:.2f}' if b-a>.01 else f'{a:.2f}'
        print(f'{key:18} {len(rows):4d} '+''.join(f'{extent(k):>16}' for k in field))
