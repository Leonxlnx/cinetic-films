"""Locate the actual strokes and turning edges to inspect in the compressed master."""
from geometer import *
from dataclasses import dataclass

class Detail(Measure):
 def __init__(self):
  super().__init__()
  self.ink=[]
 def drawPath(self,p,paint):
  if p.isEmpty() or paint.getAlphaf()<.14 or paint.getMaskFilter():return
  # The stroke path, its transformed position, and the leading stack of
  # functions are enough to pick a native detail. Ignore shadows and fills.
  raw=mapped(self.m,p)
  if self.mask is not None and paint.getStyle()==sk.Paint.kFill_Style:
   raw=sk.Op(raw,self.mask,INTER)
  if raw.isEmpty():return
  b=bounds(raw)
  if min(b[2]-b[0],b[3]-b[1])<.2:return
  k=sys._getframe(1)
  layers=[]
  while k is not None and len(layers)<3:
   n=k.f_code.co_name
   if n=='frame':break
   if n not in ['draw','fit','stroke','accent','local','anyface','bridge','turn','shape']:
    layers.append(n)
   k=k.f_back
  color='tone' if paint.getShader() else format(int(paint.getColor()),'08x')
  self.ink.append([','.join(layers),color,[round(x,2) for x in b],p.countPoints()])
def placements():
 obj={}
 for f in [24,147,148,225,228,416,713,971,972,973,1287,1293,1680,1693,1750,1754,1768,1792,
           1998,2002,2111,2249,2250,2486,2493,2508]:
  s=Detail();frame(s,f)
  assert not s.stack
  obj[f]=s.ink
 (ROOT/'work/focus-ink.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
 print('Located',sum(len(items) for items in obj.values()),'shapes',flush=True)
if __name__=='__main__':placements()
