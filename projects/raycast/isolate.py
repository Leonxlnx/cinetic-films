"""Request a single design drawing with timing breakdown."""
from project import *
from paint import *
import pstats,time,cProfile
import invites

def single(c):
 q=invites.WIDE
 with move(c,168,250):
  invites.picture(c,q,733)

if __name__=='__main__':
 s,c=dest(W,H,0xf5f4f3)
 t=time.perf_counter()
 process=time.process_time()
 q=cProfile.Profile()
 q.runcall(single,c)
 print('drawn',time.perf_counter()-t,'cpu',time.process_time()-process)
 pstats.Stats(q).strip_dirs().sort_stats('tottime').print_stats(18)
 write_snapshot(s,D/'proof/isolated.png')
