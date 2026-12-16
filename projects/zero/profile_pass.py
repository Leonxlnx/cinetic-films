"""Separate vector exposure from optical/depth processing on isolated poses."""
from pathlib import Path
import math,sys,contextlib,json,time,statistics
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from exposure import Camera
from stage import Stage
from garden import Garden

class Watch:
    def __init__(self):
        self.items={}
        self.parents=[]
    @contextlib.contextmanager
    def measure(self,label):
        start=time.perf_counter();cpu=time.process_time()
        cost=[0.,0.]
        self.parents.append(cost)
        try:yield
        finally:
            t=time.perf_counter()-start;c=time.process_time()-cpu
            self.parents.pop()
            v=self.items.setdefault(label,[0.,0.,0])
            v[0]+=t-cost[0];v[1]+=c-cost[1];v[2]+=1
            if self.parents:
                self.parents[-1][0]+=t
                self.parents[-1][1]+=c
    def time(self,cls,name):
        fn=getattr(cls,name)
        def timed(instance,*args,**kwargs):
            with self.measure(name):
                return fn(instance,*args,**kwargs)
        setattr(cls,name,timed)

def probe(tag,frames):
    guard.budget(P,10)
    if len(frames)>10:raise ValueError('Keep this diagnostic sparse')
    watch=Watch()
    watch.time(Stage,'begin')
    watch.time(Stage,'cursor')
    watch.time(Stage,'specimen')
    watch.time(Stage,'average')
    original=Stage.average
    def average(stage,bounds,items,draw):
        def sample(t):
            with watch.measure('local ink'):draw(t)
        return original(stage,bounds,items,sample)
    Stage.average=average
    watch.time(Garden,'show')
    watch.time(Garden,'exposed')
    original_draw=Camera.draw
    r=Camera(1920,3,'native')
    try:
        # Force context setup once and leave the first full pose out of totals.
        r.draw(0)
        data={}
        for k in frames:
            watch.items.clear()
            started=time.perf_counter()
            with watch.measure('scene'):
                frame=original_draw(r,k)
            elapsed=time.perf_counter()-started
            items={key:[round(t*1000.,2),round(c*1000.,2),n] for key,(t,c,n) in watch.items.items()}
            value=sorted(items.items(),key=lambda z:z[1][0],reverse=True)
            data[k]=dict(seconds=round(elapsed,4),items=items)
            print(k,round(elapsed,3),' '.join(f'{key} {v[0]}/{v[1]} ms' for key,v in value[:5]),flush=True)
            target=P/'review'/f'{tag}-{k}.jpg'
            cv.imwrite(str(target),cv.cvtColor(frame,cv.COLOR_BGRA2BGR),[cv.IMWRITE_JPEG_QUALITY,97])
        (P/'review'/f'{tag}.json').write_text(json.dumps(data,indent=2))
    finally:r.close()
if __name__=='__main__':probe(sys.argv[1],[int(i) for i in sys.argv[2].split(',')])
