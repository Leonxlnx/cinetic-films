"""Measure movement of visible edges during the actual camera exposure."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import film,conversation as ui,openbook
from paper import *
from clockwork import *
import json

def positions(t):
    x,y,z=ui.lens(t)
    def world(a,b):return (x+(a-ui.X0)*z,y+(b-ui.Y0)*z)
    points={}
    for k,X,Y in [('plus',192.,472.),('mic',2292.,472.),('arrow',2468.,472.),('brain',1940.,472.),
        ('think',2004.,472.),('end',2161.,472.),('camera',2574.,472.),('study',336.,472.)]:
        points[k]=world(X,Y)
    content=ui.release(t)
    u=591.+607.*content
    v=472.-1007.*content-500.*ease(t,9.189,9.656,1.806)
    if 5.983<t<9.656:
        count=min(25,1+int((t-5.983)*25.))
        for i in range(count):
            points[f'word{i:02}']=world(u+i*46.,v)
    if t<5.2:
        for i in range(10):
            points[f'enter{i:02}']=world(295.+i*31.,472.)
            if t>=4.073:points[f'choice{i:02}']=world(326.+i*35.,245.)
    if t>9.15:
        for i in range(21):points[f'guide{i:02}']=world(171.+66.*i,-226.)
    return points

def sweep(first,last,fn):
    reports=[]
    for f in range(first,last+1):
        t=f/FPS
        dt=EXPOSURE/FPS*.5
        a,m,b=[fn(tt) for tt in (t-dt,t,t+dt)]
        travel=0.;which=None
        for key in m.keys()&a.keys()&b.keys():
            x,y=m[key]
            if not(-72.<x<1992. and -68.<y<1148.):continue
            u,v=a[key];r,s=b[key]
            d=hypot(u-x,v-y)+hypot(x-r,y-s)
            if d>travel:travel=d;which=key
        n=film.sample_count(t,2)
        reports.append(dict(frame=f,t=round(t,5),travel=round(travel,3),samples=n,
                            pitch=round(travel/n,3),motion=which,
                            goal=max(1,ceil(travel/2.54))))
    return reports

def edges(t):
    a,b,h,x,y,v,bow,lean=openbook.sheet_pose(t)
    out={}
    for j in range(8):
        p=j/7.
        out[f'leading{j}']=(x+lean*p,y+p*v)
        out[f'trailing{j}']=(a+lean*p,b+p*h)
    return out

def report():
    tests={'composer':sweep(205,700,positions),'page':sweep(2395,2491,edges)}
    for name,data in tests.items():
        print(name)
        for key in ['travel','pitch']:
            print('by',key,[(q['frame'],q['travel'],q['samples'],q['pitch'],q['motion']) for q in sorted(data,key=lambda d:d[key],reverse=True)[:8]])
        print('additional taps',sum(max(0,r['goal']-r['samples']) for r in data))
    (S/'exposure.json').write_text(json.dumps(tests,indent=2))
    seq=[]
    for f in range(528,552):
        t=f/FPS
        x,y,z=ui.lens(t)
        v=y-1007.*z*ui.release(t)
        seq.append(round(v))
    print('visible baseline',seq)
if __name__=='__main__':report()
