"""Inspect the cost of a single still chosen for review."""
from film import *
import cProfile,pstats,time

def once(pose=1945):
    image=Raster()
    t=time.perf_counter()
    a=time.process_time()
    p=cProfile.Profile()
    p.runcall(image.expose,float(pose))
    print('one still',pose,'cpu',round(time.process_time()-a,3),'wall',round(time.perf_counter()-t,3))
    pstats.Stats(p).strip_dirs().sort_stats('tottime').print_stats(18)
if __name__=='__main__':once(sys.argv[1] if len(sys.argv)>1 else 1945)
