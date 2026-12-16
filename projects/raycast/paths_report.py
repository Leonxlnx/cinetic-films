"""Cost of one nominated illustration. No image series or encoder."""
from project import *
import film
import time,os
from cProfile import Profile
import pstats

def profile(t):
    stage=film.Raster()
    watch=Profile()
    a=time.time()
    b=time.process_time()
    watch.enable()
    try:stage.expose(t)
    finally:
        watch.disable()
        stage.close()
    print('one illustration',t,'wall',round(time.time()-a,4),'CPU',round(time.process_time()-b,4))
    pstats.Stats(watch).strip_dirs().sort_stats('tottime').print_stats(18)
if __name__=='__main__':profile(float(sys.argv[1]))
