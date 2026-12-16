"""Profile representative full-size 60p sections in a single throttled render."""
from master import ROOT,NAMES,FRAMES_AT,prove
from render import encode
from time import perf_counter as clock
import argparse,json,statistics,math
# Weight each contiguous class separately, preserving hard handoff exposure.
SECTIONS=[
    ('Cassette',0,55,18),
    ('Wheel close',55,109,91),
    ('Landscape title',109,218,156),
    ('Chain',218,327,244),
    ('Hairpins',327,436,381),
    ('Stats focus',436,666,538),
    ('Activity hold',666,704,682),
    ('Expand map',704,780,725),
    ('Play approach',780,985,924),
    ('Play transfer',985,1064,1006),
    ('Flyover hold',1064,1255,1128),
    ('Through glass',1255,1364,1347),
    ('Aerial pursuit',1364,1800,1636),
    ('Wheel release',1800,1909,1860),
    ('Rise and summit',1909,2236,2166),
    ('Finish text',2236,2291,2250),
    ('Title hold',2291,2424,2361),
    ('Wipe',2424,2455,2445),
    ('Logo',2455,2504,2475),
    ('Final hold',2504,2673,2579)
]
def run(o):
    assert all(a[2]==b[1] for a,b in zip(SECTIONS,SECTIONS[1:]))
    assert SECTIONS[-1][2]==2673
    o.first=0
    o.last=None
    o.fps=60
    o.out=ROOT/'review'/f'{o.key}-benchmark-{o.width}-{o.samples}.mp4'
    o.segments=[]
    for label,lo,hi,centre in SECTIONS:
        begin=max(lo,min(centre-o.batch//2,hi-o.batch))
        o.segments.append((begin,min(hi,begin+o.batch)))
    o.timings=[]
    start=clock()
    encode(o)
    elapsed=clock()-start
    meta=prove(o.out,len(o.timings),o.width)
    overhead=elapsed-sum(t[2] for t in o.timings)
    blocks={key:0. for key in NAMES}
    summary=[]
    for label,lo,hi,centre in SECTIONS:
        times=[t for k,n,t in o.timings if lo<=k<hi]
        if not times:raise ValueError(label)
        samples=next(n for k,n,t in o.timings if lo<=k<hi)
        mean=statistics.mean(times)
        median=statistics.median(times)
        cost=(hi-lo)*(.72*mean+.28*median)
        summary.append(dict(label=label,range=[lo,hi],samples=samples,mean_s=mean,median_s=median,est_s=cost))
        for name,a,b in zip(NAMES,FRAMES_AT[:-1],FRAMES_AT[1:]):
            blocks[name]+=cost*max(0,min(hi,b)-max(lo,a))/(hi-lo)
        print(f'{label:20s} {samples}x {1./mean:6.2f} fps, estimate {cost/60.:5.2f} min')
    load=max(5.,overhead)
    all_minutes=sum((secs+load)/60. for secs in blocks.values())
    ceiling=(all_minutes+3.)*1.48
    print(f'Observed {len(o.timings)} frames in {elapsed:.1f}s. Setup and encoder tail {overhead:.1f}s')
    print('Per-block minutes',[(name,round((secs+load)/60.,2)) for name,secs in blocks.items()])
    print(f'Projected {all_minutes:.1f} min. High planning estimate {ceiling:.1f} min, exclusive of queue waits.')
    meta.update(key=o.key,segments=o.segments,elapsed_s=elapsed,setup_s=overhead,measures=summary,
                timing=o.timings,base_seconds=blocks,projection_min=all_minutes,high_min=ceiling)
    o.out.with_suffix('.json').write_text(json.dumps(meta,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3a')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--batch',type=int,default=10)
    p.add_argument('--compare',action='store_true')
    o=p.parse_args()
    if o.compare:
        from master import call
        import sys
        call(sys.executable,ROOT/'fast.py','--width','512')
    run(o)
