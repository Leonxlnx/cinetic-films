"""Benchmark isolated native art surfaces and compare color precision. No encoded frames are made."""
from ink import *
import reply,ink,collections
FRAMES=(62.,186.,338.,468.,699.,737.,1037.,1699.,2093.,2274.)
TOOLS=('path','line','text','bitmap','box','field','circle')
original=ink.paint
def nondither(*args,**kw):
 p=original(*args,**kw)
 p.setDither(False)
 return p
def run(f,paint0):
 stats=collections.defaultdict(float)
 class Tester(Desk):pass
 def measure(key):
  base=getattr(Desk,key)
  def watch(self,*args,**kw):
   start=time.perf_counter()
   result=base(self,*args,**kw)
   stats[key]+=time.perf_counter()-start
   return result
  return watch
 for k in TOOLS:setattr(Tester,k,measure(k))
 ink.paint=paint0
 d=Tester(1920)
 start=time.perf_counter()
 reply.scene(d,f)
 stats['all']+=time.perf_counter()-start
 data=d.rgba()
 ink.paint=original
 return data,{k:round(v*1000.,1) for k,v in stats.items() if v>=.002}
def inspect(frames):
 for f in frames:
  guard.budget(proj,10)
  a,first=run(f,original)
  b,second=run(f,nondither)
  delta=np.abs(a.astype('i2')-b.astype('i2'))
  print(int(f),first,'vs',second,'mean,max error',round(float(delta.mean()),3),int(delta.max()),flush=True)
if __name__=='__main__':inspect(FRAMES)
