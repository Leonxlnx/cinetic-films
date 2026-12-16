"""Selected design decisions at native scale and subframe exposure."""
from paper import *
import render as movie
import reader,artreview,origin,vent,ironwork,finish
import sheet,elevation
import csv,time
def design_checks():
 guard.budget(R,10)
 print('Prompt ends',sheet.file_grid(),'closing dots',finish.last_dot(0),finish.last_dot(1))
 for f in [58,221,438,1074,1274,1554,1714,1735,2133,2420,2547,2561,2592]:
  if f<=221:q=origin.drop_position(f)
  elif f<=438:q=sheet.drop_file(f)
  elif f in (1074,1274):q=(elevation.tick(12 if f==1074 else 31),927 if f==1074 else 898)
  elif f<2000:q=ironwork.spotpos(f)
  elif f<=2133:q=finish.LEVEL,finish.HOT_Y
  else:q=finish.settle_point(f,0)
  print(f,tuple(round(k,1) for k in q))
 a=movie.Page(864,0,False)
 b=movie.Page(864,1,False)
 for f in (476,478,520,662,848,855,2304,2363,2420,2592):
  guard.budget(R,10)
  p1=a(f);p2=b(f)
  delta=cv.norm(p1,p2,cv.NORM_INF)
  shared=f<477 or 855<=f<2305
  if shared:assert delta==0
  if f in (520,662,2420,2592):assert delta>72
  print(f,'delta',delta)
 items=[(542,0),(542,1),(725,0),(725,1),(825,0),(842,0),(1105,0),(1460,0)]
 strip=np.full((4*270,960,3),40,np.uint8)
 for j,(f,v) in enumerate(items):
  p=b if v else a
  im=p(f)[:,:,:3]
  y=j//2*270;x=j%2*480
  strip[y:y+270,x:x+480]=cv.resize(im,(480,270),interpolation=cv.INTER_AREA)
 print(store('contrasts.jpg',strip,98))
def native_stills():
 a=movie.Page(1920,0,True)
 t0=time.monotonic()
 for f,key in [(58,'opening'),(149,'cloud'),(906,'fragment'),(1554,'seat'),(1715,'trusses'),(1871,'split'),(2221,'scene')]:
  guard.budget(R,10)
  p=a(f)
  if f>149:movie.camera_off()
  print(key,'%.2f'%(time.monotonic()-t0))
  print(store(key+'-full.jpg',p,99))
  preview=cv.resize(p,(944,531),interpolation=cv.INTER_AREA)
  print(store(key+'-small.jpg',preview,97))
  t0=time.monotonic()
 movie.camera_off()
def chronology():
 from source import soup
 from datetime import date,datetime
 table=soup('caldera').select('table')[0]
 cells=[[td.get_text(' ',strip=True) for td in tr.select('td')] for tr in table.select('tr')]
 actual=[]
 corrections=[]
 for row in cells:
  if len(row)<6 or not row[0].isdigit():continue
  i=int(row[0])
  if ', 2025' not in row[1]:continue
  begin=datetime.strptime(row[1].split(' -')[0],'%B %d, %Y').date()
  pause=row[2].split(' -')[0]
  if ', ' not in pause:pause+=', 2025';corrections.append(i)
  end=datetime.strptime(pause,'%B %d, %Y').date()
  actual.append((i,begin,end,int(row[5])))
 assert actual==episodes(),(len(actual),actual[:1])
 assert set(i for i,d,e,h in actual)==set(range(4,40))
 print('USGS rows cross-check',len(actual),'inferred end-date year',corrections,flush=True)
if __name__=='__main__':
 chronology();design_checks();native_stills();reader.bundle();reader.tests()


