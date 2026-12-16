"""Production planning estimates from actual frame and exposure records.
The environment is shared. These values describe prior jobs and vary under load.
"""
from inputs import *
from receipt import jsonread,save
from statistics import median
import argparse

def summary(rows):
    frames=len(rows)
    samples=sum(r[1] for r in rows)
    spent=sum(r[2] for r in rows)
    return dict(frames=frames,samples=samples,elapsed_s=spent,frames_per_second=frames/spent,
                samples_per_second=samples/spent,median_seconds_per_frame=median(r[2]for r in rows))

def estimate(o):
    import movie,exposure
    from master import CUES,KEYS
    rows=jsonread(V/(o.key+'-timings.json'))['samples']
    original=jsonread(V/'whole1-timings.json')['samples']
    mark=jsonread(V/'mark1.json')
    a,b=mark['begin'],mark['end']
    needle=summary(mark['samples'])
    first=summary(original[a:b])
    latest=summary(rows[a:b])
    factor=needle['samples_per_second']/first['samples_per_second']
    print('Native optical test',round(needle['samples_per_second'],2),'exposures/s.')
    print('Old vs new review in same cut',round(first['samples_per_second'],2),round(latest['samples_per_second'],2),'exposures/s.')
    shots={}
    for i,(start,end) in enumerate(zip(CUES,CUES[1:])):
        job=summary(rows[start:end])
        comparison=summary(original[start:end])
        count=sum(exposure.density(f,movie.samples(f/60.)) for f in range(start,end))
        proxy=job['samples_per_second']
        area=(1920./o.width)**2
        # Absolute timings bound practical choices, not a promise of a speedup.
        recent=count/(proxy/area)
        earlier=count/(factor*comparison['samples_per_second'])
        shots[str(i)]=dict(name=KEYS[i],first=start,last=end-1,exposures=count,reference=job,
                           from_prior_native_s=earlier,from_latest_area_s=recent)
        print(i,KEYS[i],count,'exposures',round(earlier,1),'vs',round(recent,1),'s')
    print('Total',round(sum(x['from_prior_native_s'] for x in shots.values())/60.,2),'vs',
          round(sum(x['from_latest_area_s']for x in shots.values())/60.,2),'min')
    save(V/(o.key+'-planning.json'),dict(proof=o.key,native_test=needle,shots=shots))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='mobile1')
    p.add_argument('--width',type=int,default=960)
    estimate(p.parse_args())

