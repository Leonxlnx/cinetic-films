"""Assemble and audit each delivery sequentially in one queue ticket."""
import bench as b
import os,sys,argparse,gc,time
import film,assurance,lookback,headlines

def batch(name,post=None,mux_only=False,verify_only=False):
 if not os.getenv('CINETIC_JOB_CAPPED'):
  raise RuntimeError('Submit delivery.py through projects/queue_run.py')
 if verify_only and mux_only:raise ValueError('Choose an audit or a remux.')
 if post is not None and name!='native':raise ValueError('The poster comes from the native master.')
 jobs=('test-a','test-b')if name=='proof'else(name,)
 headlines.text_audit()
 for item in jobs:
  b.budget()
  started=time.perf_counter()
  d=film.DELIVERIES[item]
  if not verify_only:film.make(item,only_mux=mux_only)
  checks=assurance.finish(item)
  if d.count==2700:
   import scorecard,compare_print
   scorecard.chart(item)
   compare_print.inspect(d)
  if item=='native' and post is not None:lookback.poster(post)
  print(b.utc(),item,round(time.perf_counter()-started,1),'s elapsed,',
        checks['decoded']['frames'],'frames,',checks['bytes'],'bytes',flush=True)
  gc.collect()
 if name=='proof':
  assurance.alternates()
  lookback.pair()

if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('stage',choices=('proof','test-a','test-b','preview','native'))
 p.add_argument('--poster',type=int)
 p.add_argument('--mux',action='store_true')
 p.add_argument('--verify',action='store_true')
 a=p.parse_args()
 batch(a.stage,a.poster,a.mux,a.verify)
