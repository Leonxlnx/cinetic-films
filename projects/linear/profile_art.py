"""Tiny contact-cost diagnostics. Does not export images or video."""
from projection import *
import cProfile,pstats,io,os

def note(label,fn,prof=False):
    a=time.perf_counter();b=time.process_time()
    if prof:
        st=cProfile.Profile(time.thread_time)
        st.enable()
    fn()
    if prof:
        st.disable()
    ms=1000*(time.process_time()-b)
    wall=1000*(time.perf_counter()-a)
    print(label,round(ms,2),'cpu ms',round(wall,2),'wall ms',flush=True)
    if prof:
        out=io.StringIO()
        pstats.Stats(st,stream=out).sort_stats('tottime').print_stats(10)
        print(out.getvalue()[:1250],flush=True)

def find():
    with Projector() as p:
        for i,k in enumerate([77,372,544,634,938,1131,1608,1994,2072,2238,2491]):
            guard.budget(P,10)
            def apply():
                p.expose(k,sharp=True)
            note(str(k)+' load',apply)
            note(str(k)+' steady',apply)
            if k in (372,1131,2238):note(str(k)+' profile',apply,True)
            if k in (544,634,2238):
                np.copyto(p.accum,p.one,casting='safe')
                note(str(k)+' accumulate',lambda:cv.add(p.accum,p.one,dst=p.accum,dtype=cv.CV_16U))
                note(str(k)+' divide',lambda:cv.convertScaleAbs(p.accum,dst=p.one,alpha=.5))
if __name__=='__main__':find()

