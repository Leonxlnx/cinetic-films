"""Numerical tests for the runnable example, not a video export."""
from wetland import *
def verify():
    rows=load('assets/surface-tests.json')
    errors=[]
    for u,v,t,a,b in rows:
        x,y=Pressure(t)(u,v)
        errors.append(hypot(a-x,b-y))
    print(len(errors),'cross-language pressure samples, maximum difference',max(errors),'native px')
    assert max(errors)<1.e-8
    for name in ('first','taller','last'):
        timing=EVENTS[name]
        N=timing['frames']
        peak=timing['records'][1]['start']
        amp=timing['records'][1]['from']
        assert vertical(0,name)==0. and vertical(N,name)==0.
        assert vertical(peak,name)==amp
        assert abs(vertical(peak+.01,name)-amp)<.001
        print(name,N,peak,amp,'touches',timing['touches'])
    assert EVENTS['last']['touches']==[35]
    assert EVENTS['other']['touches']==[]
    assert '<h1>'+PROMPT+'</h1>' in read('index.html')
    print(now())
if __name__=="__main__":verify()
