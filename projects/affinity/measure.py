"""The first line break carries the whole measure along one continuous run.

The complete first paragraph is shaped once. Consecutive windows into the
very same ink print each line. A moving end of a word is also the beginning
of the next window, down to subpixel coordinates. At either extreme every
ink position agrees with the actual Square or Tight setting.
"""
from stock import *
from banks import MAIN
import journal
import os,sys

MODE='word'
GAP=2.7
@lru_cache(1)
def strip():
 text=journal.COLUMN_B[0]
 raw=journal.Row(text,0.,0.,0.,0,len(text.split()),1)
 n=len(raw.words)
 indices=tuple(w.left for w in raw.words)+(raw.run.advance+4.,)
 def stops(flag):
  start=tuple(indices[r.i]for r in journal.column(MAIN,flag)if r.i<n)
  return start+(indices[-1],)
 one,two=stops('square'),stops('tight')
 assert len(one)==6 and len(two)==5
 return raw,one,two+(indices[-1],)
def travel(t,i,mode=None):
 choice=mode or MODE
 if choice=='cut':return float(t>=1193)
 if choice=='sync':return lead(t,1193,1212,.46)
 # The first line catches immediately. The fourth catches a little later
 # and travels farther. Keep their fastest moves below 35 master px/frame
 # for the first two lines and 60 for the last.
 delay=(0.,0.,.85,1.56,2.4,2.4)[i]
 return lead(t,1193+delay,1212.5+delay,.48)
def windows(t,mode=None):
 group,A,B=strip()
 points=[mix(a,b,travel(t,i,mode))for i,(a,b)in enumerate(zip(A,B))]
 return tuple((journal.COL-a,journal.BASE+i*journal.LEAD,e-a)for i,(a,e)in enumerate(zip(points,points[1:])))
def seats(raw,dx,y,width):
 offset=journal.COL-GAP-dx
 ending=offset+width
 for j,w in enumerate(raw.words):
  l,top,r,bottom=w.ink
  if l>=ending:break
  if r<=offset:continue
  left=max(offset,l)
  right=min(ending,r)
  k=clip((right-left)/(r-l))
  # A single word retains its aspect ratio during the handoff. Only
  # its larger share can print, keeping its period on the same line.
  if k<=.5:continue
  shift=(-1 if l<offset else 1)*(1-k)*1.8
  yield j,dx+left,dx+right,y-7.2+shift,k,fade(k,.5,.82)
def whole(c,raw,dx,y,width):
 for j,left,right,cy,k,opacity in seats(raw,dx,y,width):
  w=raw.words[j]
  l,_,r,_=w.ink
  with at(c,(left+right)*.5,cy,k,0,(l+r)*.5,-7.2):
   ink(c,w,alpha(journal.ARTICLE,opacity))

def typeset(c,t):
 if MODE=='cut':
  for row in journal.column(MAIN,'tight'if t>=1193 else'square'):ink(c,row.run,journal.ARTICLE)
  return
 raw,_,_=strip()
 for dx,y,width in windows(t):
  if width<.0001:continue
  if MODE=='word':
   whole(c,raw,dx,y,width)
   continue
  # The clipping intervals account for the narrow ascender of "two" and
  # the very last period simultaneously. Each piece of type appears once.
  with inside(c,(journal.COL-GAP,y-22,width,29)):
   with at(c,dx,y):ink(c,raw.run,journal.ARTICLE)
 # Until this rises, the next paragraph is below the actual floating panel.
 offset=journal.LEAD*(1-lead(t,1204,1218,.50))
 for row in journal.column(MAIN,'tight'):
  if row.i>=len(raw.words):more(c,row.run,journal.ARTICLE,0,offset)

def balance():
 core,A,B=strip()
 maximum_error=0.
 tested=0
 for t,mode in ((1192,'square'),(1217.99,'tight')):
  poses=windows(t)
  for n,row in enumerate(journal.column(MAIN,mode)):
   if row.i>=len(core.words):break
   x,y,width=poses[n]
   for i,w in enumerate(row.words):
    placed=core.words[i+row.i]
    assert placed.text==w.text
    maximum_error=max(maximum_error,abs(x+placed.left-w.left),abs(y-w.baseline))
    l,u,r,v=placed.ink
    assert journal.COL-GAP<x+l<x+r<journal.COL-GAP+width,(w.text,l+x,r+x,width)
    tested+=1
 speeds=np.zeros(5)
 narrow=1e9
 shortest=1e9
 invisible=np.zeros(len(core.words),dtype=float)
 minimum=1e9
 overhang=0.
 last=None
 for t in np.arange(1192,1218,.05):
  pos=windows(t)
  total=0.
  present=np.zeros(len(core.words),dtype=bool)
  current=set()
  for i,(x,y,width)in enumerate(pos):
   if width<-.001:raise ValueError((t,i,width))
   total+=width
   if i<4:shortest=min(shortest,width)
   margin=MAIN.limit(y-18.7,y+5.6)-(journal.COL-GAP+width)
   narrow=min(narrow,margin)
   edge=None
   for j,left,right,cy,k,opacity in seats(core,x,y,width):
    assert j not in current,(t,j)
    current.add(j)
    present[j]=opacity>=.5
    _,up,_,down=core.words[j].ink
    assert .5<k<=1 and y-22<cy+(up+7.2)*k<cy+(down+7.2)*k<y+7
    overhang=max(overhang,journal.COL-left)
    if edge is not None:minimum=min(minimum,left-edge)
    edge=right
    assert edge<=journal.COL+width+.001
  invisible+=.05*(~present)
  assert abs(total-(core.run.advance+4.))<1e-6
  coords=np.array([p[0]for p in pos])
  if last is not None:speeds=np.maximum(speeds,abs(coords-last)*2.52/.05)
  last=coords
 info=dict(registered=tested,peak_error=round(float(maximum_error),8),
           narrowest_main_line=round(float(shortest),4),bank_clearance=round(float(narrow),3),
           longest_word_below_half_ink=round(float(invisible.max()),3),
           widest_overhang=round(float(overhang),4),minimum_between_words=round(float(minimum),3),
           speed=np.round(speeds,3).tolist())
 print('Type measure',info,flush=True)
 assert maximum_error<.001 and narrow>journal.GAP and minimum>=5. and overhang<=GAP+.00001
 bench.write('tests/measure.json',info)

def proof(*picks2):
 global MODE
 from cut import Sensor
 from readiness import paper
 old=MODE
 width=544
 h=147
 camera=Sensor(width,(0,0,width,h))
 picks=(1191,1194,1197,1200,1203,1206,1209,1212,1215,1218)
 versions=picks2 or ('prior','line','cut')
 img,put=paper(width,h,len(versions),len(picks))
 try:
  for i,version in enumerate(versions):
   MODE=version
   for j,f in enumerate(picks):
    if j%5==0:bench.budget()
    put(camera.rgb(f),j,i,f,version)
 finally:MODE=old
 name='continuous'if picks2 else'typeset'
 img.save(bench.path('proof/'+name+'.jpg'),quality=98,subsampling=0)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import measure
 measure.balance()
 measure.proof(*sys.argv[1:])
