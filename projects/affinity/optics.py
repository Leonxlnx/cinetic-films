"""Contour-aware safety margins. Numerical paths and single-value observations.

These are preparation tests for the transitions. The measured timings in the
edit map are also checked in the decoded picture after the director's cut.
"""
from stock import *
from headlines import phrase,groups,cloud,middle
import bench as b
import inlet
import system_frame
import controls
import selective
import wind
import composition
import request
import edits
import last
import coda
import os,json,sys
from collections import defaultdict

def values(start,stop,step=.5):
 for t in np.arange(start,stop+step*.49,step):yield float(t)
def intro():
 for t in values(0,115):
  a,d=inlet.opening_banks(t)
  z=inlet.opening_size(t)
  for j,w,dx,dy,phase,top,bottom in inlet.opening_letters(t):
   if phase<.13:continue
   p,q,r,s=w.ink
   q,s=max(q+dy,top),min(s+dy,bottom)
   if s<=q:continue
   yl,yr=CY+z*(q-CY),CY+z*(s-CY)
   x0,x1=CX+z*(p+dx-CX),CX+z*(r+dx-CX)
   yield ('first line left',t,x0-a.limit(yl,yr,False),j)
   yield ('first line right',t,d.limit(yl,yr)-x1,j)
   yield ('first line safe',t,min(x0,W-x1),j)
 for t in values(302,372):
  left,right=inlet.narrow(t)
  gap=inlet.ink_gap(t)
  vis=inlet.reach(t)
  l,r,center=middle('river','bank.')
  _,a,x,z=l.ink
  y,p,rr,w=r.ink
  if vis>a:yield ('river seam',t,left.limit(a,min(z,vis))-(x-gap*.5),0)
  if vis>p:yield ('bank seam',t,y+gap*.5-right.limit(p,min(w,vis),False),0)
  yield ('bank outer',t,W-rr-gap*.5,0)
def macro():
 import selective
 for t in values(558,729):
  words,cy,z=selective.caption(t)
  for i,v in enumerate(words):
   if v.phase<.19:continue
   a,q,r,s=v.ink.ink
   dx=v.dx+31*(1-v.phase)
   yield ('pixel incoming margin',t,min(CX+z*(a+dx-CX),W-CX-z*(r+dx-CX)),i)
   if 600<=t<722:
    top=cy+z*(q-CY+71*(1-v.phase))
    high=selective.bottom(t)+.89*mix(181,0,fluid(t,597,642))
    yield('pixel to nearest edge',t,top-high,i)
 for t in values(1178,1222):
  x,y,z=wind.crop(t)
  upper=composition.wrap_loc(t)[1]
  mode='square'if t<1193 else 'tight'
  rows=wind.journal.column(wind.MAIN,mode)
  for n,line in enumerate(rows):
   a,q,r,v=line.run.ink
   if q*z+y<=upper+4:
    yield('wrap row to inspector',t,upper-(y+v*z),n)
def message():
 four=phrase('request')
 for t in values(1432,1532):
  start,end=0,0
  zoom=request.more_space(t)
  weight=1+.019*ripple(t,1432,1473)
  release=lead(t,1527,1555,.52)
  dx=CX-115*release
  anchor=four.select('river,')
  wide=(anchor.ink[2]-anchor.ink[0])*(zoom-1)*.5+18*request.quote_lift(t)
  l,r=four.ink[0]-wide,four.ink[2]+wide
  begin=dx+(l-CX)*weight
  stop=dx+(r-CX)*weight
  yield('quote margin',t,min(begin,W-stop),0)
  if t>=1498:
   k=edits.silhouette(t)
   upper=CY+2*request.quote_lift(t)+(four.ink[1]-CY+37*request.quote_lift(t))*weight
   lower=CY+2*request.quote_lift(t)+(four.ink[3]-CY+37*request.quote_lift(t))*weight
   yield('quote to new bend',t,k.limit(upper,lower)-stop,0)
 for t in values(1580,1661):
  p=phrase('drag')
  k=edits.silhouette(t)
  x=1543-(1543-825)*edits.drag(t)
  right=p.ink[2]-edits.tangent.margin()
  yield('instruction to point',t,x-21-right,0)
  yield('instruction to bank',t,k.limit(558+p.ink[1]-CY,558+p.ink[3]-CY)-right,0)
def revival():
 for t in values(2014,2105):
  x,y,z=last.question(t)
  p=phrase('blue')
  k=last.BANK.shift(*last.photo_cam(t))
  a,l,r,w=p.ink
  yield('question to bank',t,k.limit(y+(l-CY)*z,y+(w-CY)*z)-(x+(r-CX)*z),0)
  yield('question left',t,x+(a-CX)*z,0)
 for t in values(2114,2224):
  terms=cloud('again',('Still','editable.'),t,(2114,2123),(13,14),early=8,shift=14)
  k=last.BANK.shift(*last.photo_cam(t))
  for j,r in enumerate(terms):
   if r.phase<.02:continue
   a=1-r.phase
   x0=r.ink.ink[0]+r.dx+16*a+(r.ink.ink[0]-r.ink.anchor()[0])*.03*a
   x1=r.ink.ink[2]+r.dx+16*a+(r.ink.ink[2]-r.ink.anchor()[0])*.03*a
   yield('answer left',t,553+.94*(x0-CX),j)
   yield('answer to bank',t,k.limit(247,383)-553-.94*(x1-CX),j)
def each():
 spreads=defaultdict(list)
 for q in (intro,macro,message,revival):
  for key,t,delta,j in q():
   spreads[key].append((float(t),float(delta),int(j)))
 out={}
 for name,xx in spreads.items():
  t,low,index=min(xx,key=lambda r:r[1])
  bad=[r for r in xx if r[1]<0]
  rec=dict(minimum=round(low,3),at=t,part=index,
           failed=[bad[0][0],bad[-1][0],len(bad)]if bad else None)
  print(name,round(low,2),t,rec['failed'],flush=True)
  out[name]=rec
 b.write('tests/type-margins.json',out)

def trace():
 details=[]
 def mark(t,x,y):
  details.append([int(t),int(round(x)),int(round(y))])
 mark(339,middle('river','bank.')[2],537)
 mark(391,417,247)
 mark(491,system_frame.panel_x(491)+4.09*122.25,system_frame.upper(491)+4.09*151.83)
 mark(549,*selective.window_origin(549)[:2])
 mark(673,*selective.retouch.slider_point(673))
 mark(881,547,947)
 mark(1087,933,716)
 x,y,_=wind.Guide(1125).locate(1006)
 mark(1125,x,y-46)
 mark(1193,*composition.location(1193))
 mark(1473,951,535)
 mark(1677,edits.silhouette(1677).x(568),568)
 a=list(edits.words(1828))[7].bounds
 mark(1828,.5*(a[0]+a[2]),.5*(a[1]+a[3]))
 mark(2174,*last.adjustment_point(2174))
 mark(2322,227,coda.CAP+coda.MENU_Z*(3*25.43+12.65))
 dx,dy=coda.leaves.positions(1,1,1,coda.leaves.MODE)[1]
 tx,ty,z=coda.duplicate(2451)
 mark(2451,tx+z*(610+dx),ty+z*(604+dy))
 assert all(0<=x<W and 0<=y<H for _,x,y in details)
 assert len(details)==15
 print('Points',details,flush=True)
 b.write('details.json',details)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 each()
 trace()
