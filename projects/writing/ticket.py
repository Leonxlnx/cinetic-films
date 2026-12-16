"""Resume the next verified shot(s) within one queue ticket.

All image and audio operations go through master.main. The iterator only decides
when to return the shared GPU between independent shots.
"""
from inputs import *
from master import CUES,KEYS,main
from receipt import jsonread
from time import perf_counter as clock
from statistics import median
import argparse

class Work:
    def __init__(self,options):
        self.key=options.key
        self.crf=options.crf
        self.budget=options.seconds
        self.plan=jsonread(V/'mobile1-planning.json')['shots']
        self.join=False
        self.shots=self
        self.path=C/('native-'+self.key)
    def __repr__(self):
        return f'{self.key} · up to {self.budget} s, checked between complete shots'
    def estimate(self,j,rates):
        shape=self.plan[str(j)]
        elapsed=[]
        for i,seconds in rates[-3:]:
            old=self.plan[str(i)]
            first=seconds*shape['exposures']/old['exposures']
            second=seconds*shape['from_latest_area_s']/old['from_latest_area_s']
            elapsed.append(.63*first+.37*second)
        return .62*elapsed[-1]+.38*median(elapsed)
    def __iter__(self):
        start=clock()
        rates=[]
        for i,key in enumerate(KEYS):
            path=self.path/f'{i}-{key}.mp4'
            receipt=path.with_suffix('.json')
            if path.exists()and receipt.exists():
                # This also revalidates the input hashes before resuming.
                yield i
                continue
            if rates:
                expected=self.estimate(i,rates)
                spent=clock()-start
                print('Next shot',i,'estimate',round(expected,1),'s, ticket elapsed',round(spent,1),'s',flush=True)
                if spent+expected*1.14+8>self.budget:
                    print('Checkpoint',i,'ready for another ticket.',flush=True)
                    return
            t=clock()
            yield i
            job=jsonread(receipt)
            assert job['begin']==CUES[i] and job['end']==CUES[i+1]
            rates.append((i,clock()-t))
        if rates and clock()-start>self.budget-80.:
            print('All shots checked. Returning the queue before assembly.',flush=True)
            return
        self.join=True
    def forecast(self):
        for rate in ('from_prior_native_s','from_latest_area_s'):
            completed=[]
            batch=[]
            rates=[]
            for j in range(len(KEYS)):
                if rates:
                    next_time=self.estimate(j,rates)
                    if sum(v for i,v in rates)+next_time*1.14+8>self.budget:
                        completed.append((batch,round(sum(v for i,v in rates))))
                        batch=[]
                        rates=[]
                batch.append(j)
                rates.append((j,self.plan[str(j)][rate]))
            completed.append((batch,round(sum(v for i,v in rates))))
            print(rate,completed)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='a')
    p.add_argument('--seconds',type=int,default=705)
    p.add_argument('--crf',type=float,default=14.85)
    p.add_argument('--forecast',action='store_true')
    work=Work(p.parse_args())
    if '--forecast'in sys.argv:work.forecast()
    else:
        if (V/('master-'+work.key+'.json')).exists():raise FileExistsError('Existing assembled candidate. Use verify.py.')
        main(work)
        if work.join:print('Joined master',work.key,flush=True)

