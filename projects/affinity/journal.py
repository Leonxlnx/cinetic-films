"""The magazine spread, shaped columns and live line wrapping."""
from stock import *
from dataclasses import dataclass
import plate
from banks import Bank, active, MAIN
import re
# The frame on the left has a fixed measure. The one touching the photograph has a
# changing one, up to 48 px short of the gutter.
COLUMN_A=(
'South of Memphis, the Mississippi draws a long blue line through tidy squares of farmland. From this far above, you can see where it has changed its mind. A string of crescents records the routes it used to take.',
'Look inside a bend. In the slower water, sand settles onto the bank. On the outside, the current runs faster and carries soil away. As one shore grows and the other retreats, the entire bend shifts sideways.')
COLUMN_B=(
'At the neck of a wide loop, the two arms of the river nearly meet. In a flood, water can cut a new channel across the narrow strip of land.',
'The current takes the shorter route. Both ends of the old channel fill with sand and silt. What remains is an oxbow lake, a river bend with nowhere to go.')
LEFT=65; COL=410; END=910; GAP=31
SIZE=22.3; BASE=404; LEAD=30.5; PARA=19.5
BODY='book'
NEWS=0xfff6f7ed
ARTICLE=0xff16221e

@dataclass(frozen=True)
class Row:
 text:str
 x:float
 y:float
 right:float
 i:int
 j:int
 column:int
 @cached_property
 def run(self):
  return letters(self.text,SIZE,self.x,self.y,BODY,0,False)
 @cached_property
 def words(self):
  parts=[]
  for n,m in enumerate(re.finditer(r'\S+',self.text)):
   start,end=m.span()
   members=tuple(g for g in self.run.clusters if start<=g.start<end)
   p=sk.Path()
   for g in members:p.addPath(g.path)
   left=members[0].left
   wid=members[-1].left+members[-1].advance-left
   item=lt.Ink(p,left,self.y,wid,m.group(),self.i+n)
   parts.append(item)
  return tuple(parts)
 @property
 def width(self):
  return self.run.advance
 @property
 def right_ink(self):
  return self.run.ink[2]

def edge(bank,wrap,y,top=BASE):
 low=y-SIZE*.84
 high=y+SIZE*.25
 if wrap=='square':return min(END,bank.min_x-GAP)
 if wrap=='tight':return min(END,bank.limit(low,high)-GAP)
 return END

@lru_cache(1024)
def cutoff(words,index,pts):
 n=len(words)
 # Whitespace and all kerning are shaped as part of this line.
 low=index;high=n+1
 while high-low>1:
  mid=(low+high)//2
  line=' '.join(words[index:mid])
  if shape(line,BODY).width(SIZE)<=pts:low=mid
  else:high=mid
 if low==index:raise ValueError((words[index],pts))
 return low

def column(bank,wrap='tight',idx=1):
 paragraph=COLUMN_B if idx else COLUMN_A
 x=COL if idx else LEFT
 y=BASE
 offset=0
 for block in paragraph:
  words=tuple(block.split())
  start=0
  while start<len(words):
   right=edge(bank,wrap,y) if idx else COL-39
   stop=cutoff(words,start,round(right-x,2))
   yield Row(' '.join(words[start:stop]),x,y,right,start+offset,stop+offset,idx)
   start=stop
   y+=LEAD
  offset+=len(words)
  y+=PARA

@lru_cache(128)
def layout(bank=MAIN,wrap='tight'):
 return tuple(row for i in [0,1]for row in column(bank,wrap,i))

def explain(bank=MAIN,wrap='tight'):
 print('Wrap',wrap,'node',bank.x(604))
 for idx in [0,1]:
  rows=[r for r in layout(bank,wrap)if r.column==idx]
  print(idx,'lines',len(rows),'bottom',round(rows[-1].run.ink[-1]),'min gap',round(min(r.right-r.right_ink for r in rows),2))
  print('\n'.join(f'{r.y:6.1f} {r.right:5.1f} {r.text}'for r in rows))

def furniture(c,tone=ARTICLE,title='Meander'):
 line(c,LEFT,88,907,88,tone,1.8,False)
 say(c,'River forms',24,LEFT,54,tone,'caption',0)
 say(c,'Lower Mississippi',24,908,54,tone,'caption',1)
 say(c,title,fit(title,693,181,'fold'),LEFT-3,201,tone,'fold',0)
 say(c,'Where the water used to go',39,LEFT,326,tone,'display',0,track=-.026)
 line(c,LEFT,991,909,991,tone,1.8,False)
 say(c,'28',25,LEFT,1030,tone,'caption',0)
 say(c,'Landsat    /    USGS EROS',18.5,909,1030,tone,'ui',1)

def body(c,bank,wrap='tight',tone=ARTICLE):
 for r in layout(bank,wrap):ink(c,r.run,tone)

def spread(c,bank=MAIN,wrap='tight',grade=0,next_grade=None,step=0,
           include_text=True,include_photo=True,print_only=True,sheet=NEWS,locked=False):
 with inside(c,(0,0,W,H),aa=False):
  rect(c,0,0,W,H,sheet)
  if include_text:
   furniture(c)
   body(c,bank,wrap)
  if include_photo:
   with inside(c,bank.clipping(outer=W)):
    if locked:
     assert next_grade is None and step==0
     plate.register(c,grade)
    else:plate.place(c,grade,next_grade,step)
  if not print_only:gutter(c)

def gutter(c,center=960,weight=1):
 # Bound paper darkens at its fold and returns light on the right.
 q=center
 band(c,[(q-23,0),(q,0)],[0x0015261d,alpha(0xff15261d,.035*weight),alpha(0xff15261d,.13*weight)],(q-23,0,23,H),[0,.62,1])
 band(c,[(q,0),(q+32,0)],[alpha(0xff112820,.14*weight),alpha(0xfffffff8,.085*weight),0x00ffffff],(q,0,32,H),[0,.38,1])

def test_sheet():
 for bank,mode in [(MAIN,'square'),(MAIN,'tight'),(active(1),'tight')]:
  explain(bank,mode)
def still():
 s,c=canvas();spread(c,active(1),grade=3,print_only=False); export(s,'proof/first-spread.jpg')
if __name__=='__main__':
 test_sheet()
 still()
