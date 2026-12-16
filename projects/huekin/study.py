"""A single private reference chart. It reads the numerical ledger directly."""
from picture import *
import csv
from collections import defaultdict
def values():
 groups=defaultdict(list)
 with (ROOT/'evidence'/'values.csv').open() as fp:
  for row in csv.DictReader(fp):
   pair=Pair(int(row['ink'][1:],16),int(row['field'][1:],16))
   assert pair.readout==row['label'] and abs(pair.value-float(row['ratio']))<.00000001
   groups[row['action']].append((int(row['frame']),pair))
 return tuple(groups.values())
def sample_date(c,x,y,p):
 with local(c,x,y,1):
  colorpath(c,surround(0,0,511,119,0),p.field)
  write(c,DATE,62,0,0,p.ink,485,-.021)
def readings(c,x,y,p):
 inline(c,web(p.ink),29,x-253,y,TEXT,495,-.016,0,num=True)
 inline(c,web(p.field),29,x-105,y,TEXT,495,-.016,0,num=True)
 readout(c,x+163,y,p,.75)
def chart(c,y,items,lo=1,hi=4.75):
 a,b=items[0][0],items[-1][0]
 x,w=685,550
 def px(f):return x+w*(f-a)/(b-a)
 def py(v):return y+75-151*(v-lo)/(hi-lo)
 k=py(4.5)
 c1,c2=items[0][1],items[-1][1]
 line(c,x,y+92,x+w,y+92,EDGE,1.8)
 line(c,x,k,x+w,k,OK,2,.72)
 write(c,'4.5',27,x-15,k,OK,500,-.009,1,num=True)
 xs=[(px(f),py(q.value)) for f,q in items]
 line_path=polygon(xs,False)
 colorpath(c,line_path,DUSK,.91,2.4)
 for f,q in items:
  disk(c,px(f),py(q.value),3.7,OK if q.value>=4.5 else WARN)
  if (f-a)%10==0:line(c,px(f),y+92,px(f),y+103,TEXT,1.9)
 for f,align in ((a,0),(b,1)):
  inline(c,str(f),26,px(f),y+130,QUIET,487,-.01,align,num=True)
 if lo>4:
  val=max(q.value for f,q in items)
  write(c,f'{val:.3f}',25,x-11,py(val),DUSK,480,-.012,1,num=True)
  lo1=min(q.value for f,q in items)
  inline(c,f'Min. {lo1:.5f}',27,960,y+130,DUSK,490,-.006,.5,num=True)
 else:
  write(c,'1',27,x-15,py(1),DUSK,480,-.012,1,num=True)
  passed=min(f for f,q in items if q.value>=4.5)
  inline(c,f'First pass at {passed}',27,960,y+130,DUSK,490,-.006,.5,num=True)
def study():
 pl=Plate(1920,1410);c=pl.c
 canvas(c,SURFACE)
 brand(c,204,82,62,TEXT,POP)
 write(c,'The Open Studios date',58,960,82,TEXT,449,-.021)
 write(c,'Color study',37,1836,82,QUIET,483,-.019,1)
 line(c,86,153,1834,153,DUSK,2.2)
 titles=['Keep the pink and deepen the text','Keep the text white and deepen the pink','Keep the text white as the hue changes']
 for i,items in enumerate(values()):
  y=365+362*i
  sample_date(c,341,y,items[0][1])
  sample_date(c,1579,y,items[-1][1])
  readings(c,341,y+134,items[0][1])
  readings(c,1579,y+134,items[-1][1])
  inline(c,titles[i],43,87,y-141,TEXT,477,-.019,0)
  inline(c,f'{len(items)} positions',31,1830,y-141,QUIET,455,-.013,1,num=True)
  if i<2:chart(c,y,items)
  else:chart(c,y,items,4.493,4.562)
  line(c,86,y+182,1834,y+182,EDGE,1.9)
 inline(c,'Contrast of the two sRGB colors before encoding',31,88,1335,DUSK,454,-.009,0)
 inline(c,'The last plot magnifies the range around 4.5 to 1',31,1831,1335,QUIET,458,-.009,1)
 pl.save('evidence/measurement.jpg',96)
if __name__=='__main__':study()
