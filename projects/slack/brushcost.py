"""Per-brush timing on one isolated exposure, without rendering a sequence."""
from pathlib import Path
import sys,time,functools
from collections import Counter
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import studio as st

cost=Counter()
count=Counter()

def measure(fn):
    @functools.wraps(fn)
    def measured(*a,**kw):
        start=time.perf_counter_ns()
        out=fn(*a,**kw)
        t=(time.perf_counter_ns()-start)*1e-6
        if fn.__name__=='box':name='rect '+str(tuple(round(i,1) for i in a[3:5]))+' blur '+str(kw.get('blur',0))
        else:name=fn.__module__+'.'+fn.__name__
        cost[name]+=t;count[name]+=1
        return out
    return measured

def wrap(mod,functions):
    for name in functions.split():
        if hasattr(mod,name):setattr(mod,name,measure(getattr(mod,name)))

wrap(st,'disc mark line box ui printline')
import journal,team,duet
wrap(team,'avatar')
wrap(duet,'edition duet')
import room
wrap(room,'menu body people controls frame_bg gradient')
import sharedview
wrap(sharedview,'active viewport screenbar sidebar')
import sharing
wrap(sharing,'glaze gift share')
from stock import Stage,sk,crc
if __name__=='__main__':
    guard.budget(D,10)
    print('Mipmap methods',[x for x in dir(sk.Image) if 'mip' in x.lower()])
    frame=int(sys.argv[1])
    stage=Stage(1920,False)
    if '--warm' in sys.argv:
        t0=time.perf_counter()
        stage.draw(frame)
        print('warmup',time.perf_counter()-t0,flush=True)
        cost.clear();count.clear();stage.count=0
    t0=time.perf_counter()
    img=stage.frame(frame)
    print('elapsed',time.perf_counter()-t0,'samples',stage.count,crc(img))
    if '--save' in sys.argv:
        import cv2
        cv2.imwrite(str(D/'cache'/f'proof-cost-{frame}.png'),img)
    for k,total in cost.most_common(24):
        print(f'{k:<42} {total:10.2f} ms total {count[k]:4} calls')
