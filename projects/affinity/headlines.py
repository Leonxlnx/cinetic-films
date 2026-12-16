"""The editable editorial runs. Coordinates include true HarfBuzz sidebearings."""
from stock import *
from dataclasses import dataclass
from math import floor
from functools import lru_cache

LABELS={
 'open':'Design a two-page spread',
 'first':'in one Affinity file.',
 'river':'In Vector, draw the riverbank.',
 'clip':'Clip a photo to the curve.',
 'pixel':'In Pixel, turn the water blue.',
 'color':'The color has its own layer.',
 'wrap':'In Layout, wrap your text',
 'bend':'around every bend.',
 'note':'Then comes the last-minute note.',
 'request':'“More river, please.”',
 'drag':'Drag one point.',
 'crop':'The crop changes.',
 'reflow':'The text reflows.',
 'blue':'And that blue?',
 'again':'Still editable.',
 'print':'Export a PDF for print.',
 'keep':'Keep your layers for the next edit.',
 'title':'One file in Affinity'}
STYLE={
 # nominal height, maximum width, tracking
 'open':(147,1628,-.036),
 'first':(170,1530,-.039),
 'river':(122,1595,-.034),
 'clip':(123,1584,-.038),
 'pixel':(117,1600,-.035),
 'color':(126,1594,-.035),
 'wrap':(137,1541,-.037),
 'bend':(166,1495,-.031),
 'note':(110,1628,-.035),
 'request':(156,1550,-.037),
 'drag':(164,1416,-.038),
 'crop':(149,1450,-.038),
 'reflow':(159,1450,-.038),
 'blue':(169,1464,-.034),
 'again':(180,1470,-.036),
 'print':(135,1474,-.036),
 'keep':(110,1618,-.036),
 'title':(141,1328,-.034)}
@lru_cache(40)
def phrase(name):
 size,span,tr=STYLE[name]
 text=LABELS[name]
 resolution=fit(text,span,size,'display',tr)
 return letters(text,resolution,CX,CY,'display',.5,True,tr)

@lru_cache(80)
def groups(name,parts):
 source=phrase(name)
 selected=kinetic.Phrase(source,parts)
 return selected

def cloud(name,parts,t,times,durations,early=6,shift=18):
 return groups(name,tuple(parts)).at(t,times,duration=durations,lead=early,move=shift)
def typographic_ink(c,words,colors,style='appear',height=92):
 if isinstance(colors,int):colors=[colors]*len(words)
 for k,(w,col)in enumerate(zip(words,colors)):
  if w.phase<=0:continue
  delta=1-w.phase
  if delta==0:
   more(c,w.ink,col,w.dx)
   continue
  if style=='focus':
   more(c,w.ink,alpha(col,w.phase**.4),w.dx+16*delta,-delta*10,1+.03*delta,blur=delta*5)
  elif style=='ink':
   a,b,d,e=w.box
   travel=(d-a)+26
   with inside(c,(a-6,b-18,w.phase*travel,e-b+36)):
    more(c,w.ink,col,w.dx+delta*14,blur=delta*3.4)
  else:
   sign=-1 if k%2 else 1
   a,b,d,e=w.box
   with inside(c,(a-15,b-3,d-a+30,e-b+6)):
    more(c,w.ink,alpha(col,fade(w.phase,.07,.45)),w.dx,dy=sign*delta*(e-b+3),blur=delta*3.)
def held(c,name,col,x=CX,y=CY,z=1):
 with at(c,x,y,z,0,CX,CY):ink(c,phrase(name),col)

def split(run,index):
 """Split at a real shaping-cluster boundary, leaving punctuation attached."""
 if not any(k.start==index for k in run.clusters):raise ValueError((run.text,index))
 left=[k for k in run.clusters if k.start<index]
 right=[k for k in run.clusters if k.start>=index]
 def make(items,txt):
  p=sk.Path()
  for k in items:p.addPath(k.path)
  return lt.Ink(p,items[0].left,run.baseline,items[-1].left+items[-1].advance-items[0].left,txt,items[0].start)
 l=make(left,run.text[:index]);r=make(right,run.text[index:])
 center=(l.ink[2]+r.ink[0])*.5
 return l,r,center

@lru_cache(80)
def middle(name,text):
 run=phrase(name)
 return split(run,run.text.index(text))

def on_wave(c,g,col,x0,y0,height,width,cn=CX,turn=0,stagger=0,focus=0):
 # The paths already include kerning. Bending displaces rigid clusters without stretching.
 for glyph in g.clusters:
  x,y=glyph.anchor(.5,.8)
  a=(x-cn)/width+turn
  offset=height*sin(a)
  tilt=atan2(height*cos(a),width)
  more(c,glyph,col,x0,y0+offset,1,tilt*180/pi,(x,y),blur=focus)

def line_channel(c,name,bank,col1,col2):
 g=phrase(name)
 with inside(c,bank.clipping(False)):ink(c,g,col1)
 with inside(c,bank.clipping(True)):ink(c,g,col2)

def text_audit():
 result={}
 for p,v in LABELS.items():
  g=phrase(p);x,y,r,d=g.ink
  assert x>=140 and r<=1780 and y>300 and d<780
  result[p]=dict(line=v,bounds=[round(k,3)for k in g.ink],clusters=len(g.clusters))
 assert list(LABELS.values())==[r['line']for r in bench.read('edit.json') if 'line'in r]
 return result
if __name__=="__main__":
 print(*[f'{s}   {p["bounds"]}'for s,p in text_audit().items()],sep='\n')
 print('river',middle('river','bank.')[2])
 for k in ['In','Vector','draw','river','bank.']:print(k,phrase('river').select(k).ink)
