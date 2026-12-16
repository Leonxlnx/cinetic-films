"""Observe work done for a few isolated high-cost poses."""
from expose import *
from collections import Counter
import psutil
class Meter:
 def __init__(self,canvas):
  self.real=canvas;self.time=Counter()
 def __getattr__(self,key):
  actual=getattr(self.real,key)
  def measured(*a,**kw):
   label=key
   if key.startswith('draw'):
    caller=sys._getframe(1)
    if caller.f_code.co_name in ('draw','poly','rect','rule','stroke'):
     caller=caller.f_back
    label+=':'+caller.f_code.co_name+':'+str(caller.f_lineno)
   start=time.perf_counter()
   result=actual(*a,**kw)
   self.time[label]+=time.perf_counter()-start
   return result
  return measured
def money(points):
 k=Exposure(table={});u=Meter(k.c);k.c=u
 start=time.perf_counter()
 proc=psutil.Process()
 def stamp():return sum(proc.cpu_times()[:2])
 print('Process CPU. Wall. (ms) and largest canvas operations in one pose.')
 for f in points:
  t=time.perf_counter();a=stamp();u.time.clear()
  k.pose(f)
  b=stamp();elapsed=time.perf_counter()-t
  largest=[(op,round(val*1000,3)) for op,val in u.time.most_common(5)]
  print(f,round(1000*(b-a)),round(elapsed*1000,2),largest,flush=True)
if __name__=='__main__':money([int(s) for s in sys.argv[1:]])
