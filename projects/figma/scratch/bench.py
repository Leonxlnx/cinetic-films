"""Time individual raster operations on representative still cards."""
import sys,time,inspect
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from edit import frame
from render import Layer
from collections import Counter
import argparse
class Proxy:
    def __init__(self,c):self.c=c
    def __getattr__(self,key):
        x=getattr(self.c,key)
        if not key.startswith('draw') and not key.startswith('saveLayer'):return x
        def call(*args,**kwargs):
            s=sys._getframe(1)
            where=[]
            for j in range(3):
                if s is None:break
                name=Path(s.f_code.co_filename).name
                where.append(name.split('.')[0]+'.'+s.f_code.co_name+'.'+str(s.f_lineno))
                s=s.f_back
            a=time.perf_counter()
            out=x(*args,**kwargs)
            cost['/'.join(where)]+=1000*(time.perf_counter()-a)
            return out
        return call

class Fake:
    def __init__(self,w):
        self.layers=(Layer(w,w*9//16),Layer(w,w*9//16))
        self.c,self.fg=[Proxy(l.c) for l in self.layers]
        self.scale=w/1920.
        self.rack=0.
        self.q=0
    def one(self,b):
        self.center=b
        self.rack=0.
        for lay in self.layers:lay.begin()
        frame(self,b)
        for lay in self.layers:lay.end()
    def paper(self,*args,**kwargs):pass
    def ball(self,*args,**kwargs):pass

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--width',type=int,default=640)
    a.add_argument('--beats',type=float,nargs='+',default=[3.,4.2,6.65,8.64,9.9,11.43,13.7,16.98,19.1,20.7,22.94,24.5,26.8,29.3,31.7,33.2,35.8,37.7,40.5,42.84,46.6,48.34,54.45,58.74,63.4,68.1,72.3,79.8,83.5,90.1])
    opts=a.parse_args()
    g=Fake(opts.width)
    for b in opts.beats:
        guard.budget(ROOT)
        cost=Counter()
        a=time.perf_counter()
        g.one(b)
        print(f'{b:5.2f}: {(time.perf_counter()-a)*1000:6.1f}ms '+', '.join(k+'='+str(round(v,2)) for k,v in cost.most_common(3) if v>.2),flush=True)
