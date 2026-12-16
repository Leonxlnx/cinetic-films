"""Measure camera and pointer displacement from the actual editor keyframes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prototype as p
from common import *
from edit import shutter,exposure
from types import SimpleNamespace
import csv
g=SimpleNamespace(c=None,fg=None,center=0.,rack=0.,mouse=(0.,0.))
p.canvas=p.rail=p.toolbar=p.panel=p.connection=p.interaction=p.poster=lambda *a,**kw:None
def point(g,cam,b,clicks,pos,*args):g.mouse=cam.at(*pos)
p.pulse_click=point
def mouse(c,x,y,*args,**kwargs):g.mouse=(x,y)
p.cursor=mouse
prev=None
rows=[]
for j in range(113,1266):
    b=j/(B*FPS);g.center=b
    if b<12.45:k=0;cam=p.to_prototype(g,b)
    elif b<23.98:k=1;cam=p.wire(g,b)
    elif b<38.23:k=2;cam=p.detail(g,b)
    else:
        k=3;p.preview(g,b);cam=p.Cam(960,540,1.+.017*(1.-ramp(b,38.22,39.58)))
    if prev is not None and prev[0]==k:
        _,w,m=prev
        def dis(x,y):
            X,Y=cam.at(w.x+(x-960)/w.z,w.y+(y-540)/w.z)
            return hypot(X-x,Y-y)
        a=max(dis(x,y) for x in (0,1920) for y in (0,1080))
        v=hypot(g.mouse[0]-m[0],g.mouse[1]-m[1]) if b<43.68 else 0.
        n=shutter(b,2)
        rows.append((j,b,n,a,v,exposure(b),max(a,v)*exposure(b)/n))
    prev=(k,cam,g.mouse)
with (S/'velocities.csv').open('w',newline='') as fp:
    wr=csv.writer(fp)
    wr.writerow(['frame','beat','samples','edge px','cursor px','exposure','spacing px'])
    wr.writerows(rows)
for pred in [lambda r:r[2]==1 and max(r[3:5])>3,lambda r:r[-1]>4.5]:
    runs=[]
    for r in rows:
        if not pred(r):continue
        if not runs or runs[-1][-1][0]!=r[0]-1:runs.append([])
        runs[-1].append(r)
    print('ranges',len(runs))
    for group in runs:
        best=max(group,key=lambda p:p[-1])
        print('%6.2f-%6.2f  f%4d  cam%5.1f  mouse%5.1f  taps%2d spacing%5.1f'%(group[0][1],group[-1][1],best[0],best[3],best[4],best[2],best[-1]))
print('temporal samples',sum(shutter(j/(B*FPS),2) for j in range(2700)))
