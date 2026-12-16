"""Isolated native exposure comparisons at the fastest material and type moves.

A hand-picked set of unscaled crops compares the production exposure to a
finer temporal quadrature and to a shorter, denser photographic shutter.
The purpose of the longer calculation is to locate split strokes or edges.
A small change of focus is an artistic choice, not a reconstruction error.
"""
import bench as b
from cut import Sensor,weights,schedule
from stock import *
from readiness import paper
from PIL import Image
import os,json,sys
import system_frame as s
import composition,retouch,coda,edits,wind

W_PATCH=360
H_PATCH=129
def patches():
 yield 389,423,251,'The Vector handoff'
 yield 438,s.panel_x(438)+267,s.upper(438)+203,'Layers'
 yield 457,826,692,'Incoming photograph'
 yield 504,146,713,'Clipped image'
 for f in (620,667,729):
  x,y,z=retouch.first_location(f)
  l=371 if f==667 else 472
  yield f,x+238*z,y+l*z,'HSL panel'
 yield 860,923,765,'Seating photograph'
 yield 862,831,706,'Seating label'
 yield 927,474,768,'Layers exit'
 for f in (1157,1235):
  x,y,z=composition.wrap_loc(f)
  yield f,x+479*z,y+31*z,'Text wrap panel'
 yield 1174,1192,432,'The rotation'
 yield 1204,312,300,'The paragraph advances'
 yield 1236,724,345,'The article'
 yield 1277,571,541,'Into the type'
 yield 1520,1724,261,'The new bend'
 for f in (1678,1682):
  yield f,*edits.screen(f,1040-430*edits.drag(f),604),'Node'
 yield 1828,630,550,'Changing baseline'
 yield 1942,416,716,'Placed paragraph'
 yield 1996,739,322,'Blue'
 yield 2064,609,956,'Adjustment row'
 yield 2112,481,919,'Recovered slider'
 q=lead(2292,2269,2312,.51)
 y=coda.CAP+(1-q)*(1080-coda.CAP)
 yield 2292,266,y+92*coda.MENU_Z,'Opening PDF'
 yield 2372,1447,533,'Travelling proof'
 yield 2425,1386,719,'Ink opens'
 yield 2481,1361,719,'Ink seats'
 yield 2491,625,622,'Paper closes'
def expose(s,f,n,shutter):
 s.expose(0,f,'A')
 for d,k in weights(n,shutter):
  s.expose(1,f-d,'A')
  s.expose(2,f+d,'A')
  s.cv.addWeighted(s.early,.5,s.late,.5,0,dst=s.early)
  s.cv.addWeighted(s.base,1-k,s.early,k,0,dst=s.base)
 return s.cv.cvtColor(s.base,s.cv.COLOR_BGRA2RGB)

def examine(active):
 records=[]
 cv=b.cv()
 shots=list(patches())
 if active:shots=[p for p in shots if p[0]in active]
 for start in range(0,len(shots),7):
  samples=shots[start:start+7]
  sheet,place=paper(W_PATCH,H_PATCH,4,len(samples))
  for i,(f,x,y,name)in enumerate(samples):
   b.budget()
   x0=int(np.clip(round(x)-W_PATCH//2,0,W-W_PATCH))
   y0=int(np.clip(round(y)-H_PATCH//2,0,H-H_PATCH))
   sensor=Sensor(1920,(x0,y0,W_PATCH,H_PATCH))
   n,size=schedule(f)
   wider=expose(sensor,f,n,size)
   close=expose(sensor,f,17,size)
   short=expose(sensor,f,9,max(.13,min(.191,size*.81)))
   d=cv.absdiff(wider,close).max(axis=2)
   a=float(d.mean())
   b99=float(np.quantile(d,.995))
   peak=int(d.max())
   where=float((d>7).mean())
   record=dict(frame=f,material=name,shutter=size,samples=n,
               mean=round(a,4),p995=round(b99,2),maximum=peak,
               over=round(where,4),x=x0,y=y0)
   records.append(record)
   print(f,name,n,size,round(a,2),b99,peak,round(where,3),flush=True)
   error=cv.convertScaleAbs(d,alpha=5.)
   for j,(im,tag)in enumerate([(wider,'Current'),(close,'Dense exposure'),(short,'Shorter'),(error,'Difference × 5')]):
    place(Image.fromarray(im),i,j,f,tag)
  key='local' if active else 'full'
  sheet.save(b.path('proof')/f'gate-{key}-{start//7+1}.png')
 b.write('tests/gate-'+key+'.json',records)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 examine(set(map(int,sys.argv[1:])))
