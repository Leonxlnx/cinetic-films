from projection import *
import collections
track=collections.defaultdict(float)
def read(obj,name):
    f=getattr(obj,name)
    def watch(*a,**kw):
        t=time.perf_counter()
        o=f(*a,**kw)
        track[obj.__name__+'.'+name]+=time.perf_counter()-t
        return o
    setattr(obj,name,watch)
def report(k):
    print(k,{name.split('.')[-1]:round(1000*t) for name,t in track.items()},flush=True)
    track.clear()
def inspect():
    for obj,keys in [
        (D,'poster sky middle_distance wavelets swifts boat viaduct beacon remnant'),
        (E,'station arrival settled_train station_names opening'),
        (D.X,'train reflection draw_transfer'),
        (V.bay,'metro mapview'),
        (V,'scene crossing turning_page prior_chart'),
        (H.Miniature,'draw skimage'),
        (O,'before_app'),
        (U,'sidebar feedback'),
    ]:
        for name in keys.split():read(obj,name)
    with Projector() as p:
        for f in [2238,2238,2148,2357,372,544,1131,1608,1608,1994,2072]:
            guard.budget(P,10)
            start=time.perf_counter()
            p.expose(f,sharp=True)
            track['cost.total']=time.perf_counter()-start
            report(f)
if __name__=='__main__':inspect()

