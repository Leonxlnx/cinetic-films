"""Private, isolated comparison of the retained-letter exchange.

Run through queue_run.py, from the project root. All outputs live beside
this source, including the temporary mux plan. The master is untouched.
"""
from reel import *
import render as delivery
import subprocess as sp

class Take(delivery.Job):
    @property
    def cache(self):
        return TRIAL

def ink(c,f):
    surround(c,f)
    for arc in ARCS:strip(c,f,arc)
    heart(c,f)

def evaluate(f):
    for arc in ARCS:
        t=pose(arc,f)
        ul,ur,lr,ll,dx,dy=rim(t)
        yield from [ul,ur,lr,ll]
        yield (t.x-t.a+(2*t.a+2)*t.aperture,t.y)
        fx,fy,roll,reach=spine(t,ul,ll)
        yield (fx,fy)
        yield (fx+282*roll,fy+128*roll)
    yield (common(f),0)
    yield (0,land(f))

def speed(f):
    rate=max(hypot(a-c,b-d) for (a,b),(c,d) in zip(evaluate(f-.5),evaluate(f+.5)))
    if 944<=f<=953: rate=max(rate,31)
    if 971<=f<=979: rate=max(rate,39)
    return rate*1.15

def trial(c,f,curved=True):
    if f<=917 or f>=1001:return BASE(c,f,curved)
    if f>=991:return BASE(c,1001,curved)
    fill(c,PLUM)
    spread=gate(f,944,958,969,983)
    region=center(CX,CY,1360,235+680*spread)
    sample_change(c,f,region,ink,speed(f),shutter=.22,max_samples=54)

def comparison():
    frames=[939,949,952,956,961,965,970,974,977,980,984,993]
    study([f for f in frames for _ in range(2)],cols=4,w=416,fn=trial,
          outfile='choice.jpg',reference=True)

def scored():
    delivery.preflight()
    demo.retitle=trial
    job=Take('turn',1280,14.4,(828,1086),TRIAL/'turn.mp4')
    path=TRIAL/'raster.mp4'
    row=delivery.draw_part(job,job.a,job.b,path)
    assert job.cache==TRIAL and job.output.parent==TRIAL
    delivery.mux(job,[(path,row)])
    sp.run(delivery.FF+['-threads','1','-i',str(job.output),'-f','null','-'],check=True)
    dump(TRIAL/'raster.json',row)
    print(job.output,job.output.stat().st_size,digest(job.output),flush=True)

if __name__=='__main__':
    comparison()
    if 'sheet' not in sys.argv:scored()

