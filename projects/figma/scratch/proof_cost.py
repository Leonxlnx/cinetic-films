"""Stratified timing by shot on actual neighboring 1080p60 encoded frames."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from edit import frame,shutter
from render import Stage
import time, json
from collections import defaultdict, Counter

def scene(b):
    for end,tag in [(4,'open'),(12.45,'design'),(23.98,'drag'),(38.23,'choose'),(45,'poster'),(47.11,'serve'),(48.74,'through'),(52.55,'net'),(56,'line'),(69.59,'mural'),(70.32,'cursor'),(74.11,'strings'),(75.27,'return'),(83.55,'type'),(96.01,'lock')]:
        if b<end:return tag

fps=60
total=2700
q=2
size=1920
stem=S/(sys.argv[1] if len(sys.argv)>1 else 'full-cost')
def beat(i):return i/fps/B

def sample_index():
    seq=defaultdict(list)
    for i in range(total):
        b=beat(i)
        seq[(scene(b),shutter(b,q))].append(i)
    for (name,n),members in seq.items():
        # Use the middle of continuous stretches, plus the first or last third in
        # longer shots. Always force both closest views and the contact into the reel.
        spans=[]
        for i in members:
            if not spans or spans[-1][-1]+1!=i:spans.append([i])
            else:spans[-1].append(i)
        count=1+(len(members)>110)+(len(members)>260)
        if name in ('strings','serve','mural','net','open'):count=2
        nframes=min(len(members),6 if n>=8 or name in ('line','net','open','strings') else 4)
        chosen=set()
        priority={'open':[.36,2.1], 'mural':[59.51,67.17], 'net':[50.15,51.77], 'strings':[71.84,72.36], 'serve':[45.84,46.94], 'through':[47.97], 'return':[74.63], 'line':[54.08]}.get(name)
        for k in range(count):
            center=(priority[k] if priority else beat(members[min(len(members)-1,int((k+.49)*len(members)/count))]))
            s=min(spans,key=lambda a:abs(min(a,key=lambda j:abs(beat(j)-center))/(fps*B)-center))
            i0=min(max(0,len(s)-nframes),max(0,round(center*fps*B)-s[0]-nframes//2))
            chosen.update(s[i0:i0+nframes])
        for j in sorted(chosen):yield j,scene(beat(j)),n,len(members)/len(chosen)
reel=sorted(sample_index())
assert abs(sum(row[-1] for row in reel)-total)<.00001
print('sample',len(reel),'of',total,flush=True)
rows=[]
class Diagnostic(Stage):
    def photo(self,fn,b,n=1,spread=None):
        k=round(b*fps*B)
        j,name,amount,weight=reel[k]
        tic=time.perf_counter()
        buf=super().photo(fn,beat(j),amount,spread)
        render=time.perf_counter()-tic
        history=dict(self.bench)
        if rows:
            rows[-1]['other']=sum(history[t]-rows[-1]['bench'][t] for t in ('pipe','yield','budget'))
        rows.append(dict(frame=j,shot=name,n=amount,weight=weight,cost=render,bench=history))
        if k+1==len(reel) or reel[k+1][1]!=name:
            print(name,j,'ms',round(1000*render),'x',amount,flush=True)
        return buf

def summarize(rows):
    by=defaultdict(lambda:{'sample':0,'weight':0.,'seconds':0.,'costs':[],'exposures':0})
    for r in rows:
        a=(r['cost']+r.get('other',.01));w=r['weight'];s=by[r['shot']]
        s['sample']+=1;s['weight']+=w;s['seconds']+=a*w;s['costs'].append(a)
        s['exposures']+=r['n']*w
    t=sum(r['seconds'] for r in by.values());expo=sum(r['exposures'] for r in by.values())
    print('projected render %.1fs, %.1f min | %d exposures'%(t,t/60,round(expo)))
    for k,v in by.items():
        print('%-9s %3d frames  %3d sampled  %6.1f s   avg %4.0fms   worst %4.0fms'%(k,round(v['weight']),v['sample'],v['seconds'],1000*v['seconds']/v['weight'],1000*max(v['costs'])))
    stem.with_suffix('.json').write_text(json.dumps({'projected':t,'exposures':expo,'shots':by,'rows':rows},indent=1))

stage=Diagnostic(size,q,'gl')
try:
    stage.film(frame,shutter,str(stem.with_suffix('.mp4')),fps,0,len(reel),13,1,345.)
finally:
    stage.close()
    if rows:summarize(rows)
