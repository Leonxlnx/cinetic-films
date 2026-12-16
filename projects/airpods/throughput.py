"""Production timing by editorial region. Output a short silent probe and shot costs.

Run through queue_run.py. The per-shot time estimates include the encoder and
the extra exposures on the fast Control Center push. A simple median is biased
if the sampled passage uses a different shutter than the rest of the sequence.
"""
from render import *
from build import info
import argparse,json,statistics

SECTIONS=[
    ('Open',0,124,[16,93]),
    ('Street',124,229,[154]),
    ('Warm',229,431,[261,385]),
    ('Screen',431,660,[455,585,620]),
    ('Push',660,677,[660]),
    ('Cancel',677,897,[689,765,838]),
    ('Turn',897,985,[916,964]),
    ('Wire',985,1060,[991,1028]),
    ('Portal',1060,1126,[1066,1109]),
    ('Remix',1126,1342,[1169,1245,1303]),
    ('Flood',1342,1444,[1365,1425]),
    ('Reflection',1444,1724,[1459,1537,1656,1697]),
    ('Duet',1724,1992,[1754,1889,1931]),
    ('Lines',1992,2216,[2034,2171]),
    ('Landing',2216,2376,[2242,2312,2351]),
    ('Lid',2376,2491,[2389,2450]),
    ('Hold',2491,LENGTH,[2569])
]

class Timings:
    def __init__(self,width,samples,temporal,count):
        self.film=Film(width,samples)
        self.lens=self.film.lens
        self.batches=[]
        self.targets=[]
        self.frames=[]
        self.timeline=[]
        for tag,start,stop,tests in SECTIONS:
            key=lambda f:len(plan(f/FPS/BEAT,temporal,FPS,width))
            idx=list(range(start,stop))
            total=sum(key(f) for f in idx)
            local=[f for anchor in tests for f in range(anchor,min(stop,anchor+count))]
            self.targets.append((tag,len(idx),total,len(local),sum(key(f) for f in local)))
            for f in local:
                self.batches.append(tag)
                self.frames.append(f)
    def frame(self,t,temporal):
        n=round(t*FPS)
        now=time.monotonic()
        self.timeline.append(now)
        tag=self.batches[n]
        if n==0 or tag!=self.batches[n-1]:print(tag,f'f{self.frames[n]}',round(now-self.timeline[0],3),flush=True)
        return self.film.frame(self.frames[n]/FPS,temporal)
    def totals(self,end):
        times=np.diff(self.timeline+[end])
        frames=len(self.frames)
        tail=times[-1]-np.median(times[-5:-1])
        times[-1]-=tail
        costs={}
        start=0
        for tag,count,total,batch,exposures in self.targets:
            dt=float(times[start:start+batch].sum())
            # The encoder and readback are paid once per output frame.
            # The remaining costs track the number of shader exposures.
            ratio=total/exposures*.77+count/batch*.23
            expected=dt*ratio
            costs[tag]=dict(span=count,samples=total,bench_frames=batch,bench_samples=exposures,
                bench_seconds=round(dt,3),expected_seconds=round(expected,3),expected_fps=round(count/expected,3))
            start+=batch
        estimate=sum(k['expected_seconds'] for k in costs.values())+tail
        return dict(frames=frames,exposures=sum(t[-1] for t in self.targets),total_samples=sum(t[2] for t in self.targets),
                    bench_seconds=round(end-self.timeline[0],3),flush_seconds=round(tail,3),
                    estimate_seconds=round(estimate,3),upper_seconds=round(estimate*1.48+90,3),sections=costs)

def benchmark(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    master=Timings(args.width,args.samples,args.temporal,args.count)
    out=folder/'timing.mp4'
    opts=argparse.Namespace(out=str(out),first=0,stop=len(master.frames),stride=1,sound=None,
                           crf=args.crf,temporal=args.temporal)
    render(master,opts)
    result=master.totals(time.monotonic())
    result['video']=info(out)[0]
    print(json.dumps(result,indent=2),flush=True)
    (folder/'timing.json').write_text(json.dumps(result,indent=2),'utf8')
    if args.touch:
        opts.out=str(folder/'switch.mp4')
        opts.first=597
        opts.stop=708
        opts.sound='monitor.wav'
        render(master.film,opts)
        print(info(opts.out),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--temporal',type=int,default=7)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--count',type=int,default=12)
    p.add_argument('--touch',action='store_true')
    p.add_argument('--name',default='meter-d')
    benchmark(p.parse_args())
