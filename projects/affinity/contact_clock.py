"""Visual contacts at the source, independently of the decoded audio check.

This is a geometry and sample-clock test. A recorded crest need not coincide
with the first pixel of a gesture. A few exact attacks do target first contact
or the point of rest. Surface noise and room tails have a longer envelope.
"""
import bench as b
from stock import *
from headlines import phrase
import inlet,wind,edits,request,binding,retouch,last,system_frame,leaves,tangent
from banks import MAIN

def initial_mask(t):
 a,_=inlet.fold(t)
 bank=MAIN.scale_x(-.36,MAIN.x(CY)).offset(mix(-106,710,a)-MAIN.x(CY))
 face=bank.clipping(False,0,H,-20)
 face.transform(sk.Matrix.MakeAll(0,-16/9,W,1,0,0,0,0,1))
 run=sk.Path(phrase('open').path)
 z=inlet.opening_size(t)
 run.transform(sk.Matrix.MakeAll(z,0,CX-z*CX,0,z,CY-z*CY,0,0,1))
 return not sk.Op(face,run,sk.PathOp.kIntersect_PathOp).isEmpty()
def pencil(t):
 k,_,u=inlet.lower_bank(t)
 return k.x(H*u)-8.35<H
def tip(t):
 left,right=inlet.narrow(t)
 cubic=inlet.river_tip(t,left,right)
 p=sk.Path()
 p.moveTo(*cubic[0])
 p.cubicTo(*cubic[1],*cubic[2],*cubic[3])
 return p.computeTightBounds().bottom()
def reaches(t):
 return tip(t)>phrase('river').select('bank.').ink[1]
def event(lo,hi,fn):
 assert not fn(lo) and fn(hi)
 for j in range(20):
  mid=.5*(lo+hi)
  if fn(mid):hi=mid
  else:lo=mid
 return round(hi,4)

def score():
 marks=b.read('cues.json')
 planned=b.read('tests/timings.json')
 assert [(q['frame'],q['action'])for q in planned]==[(q['frame'],q['action'])for q in marks]
 sample_offset=[round(q['start']*b.RATE)+q['hit']-q['frame']*b.SPF for q in planned]
 assert max(abs(j)for j in sample_offset)==0
 rows=[]
 activities=[
 (119,'Ink first covers an outline',initial_mask),
 (181,'Pencil tip touches the page',pencil),
 (334,'Cap of the photograph reaches the word',reaches),
 (398,'Studio name seated',lambda t:lead(t,372,398,.52)==1),
 (681,'First hue stop',lambda t:retouch.first_values(t)[0]<=-51.),
 (872,'Adjustment reaches the child row',lambda t:binding.child(t)==1),
 (939,'Full text-frame opening height',lambda t:wind.box_bounds(t)[3]>137.998),
 (1473,'Maximum width of the river',lambda t:request.more_space(t)>2.11599),
 (1678,'Blue ink meets the moving mask',lambda t:tangent.cross(t,1)),
 (1704,'Final position of the moving point',lambda t:edits.drag(t)==1),
 (2174,'The returning control reaches zero',lambda t:last.hue(t)>-.0001),
 (2505,'Photograph reaches its vector edge',lambda t:leaves.travel(t)[1]<=0.)]
 for f,name,fn in activities:
  start=event(f-3,f+.01,fn)
  rows.append(dict(frame=f,visible_frame=start,milliseconds=round(1000*(start-f)/b.FPS,3),
                   geometry=name))
  print(f,name,start)
  assert abs(start-f)<1
 result=dict(samples_per_frame=b.SPF,cues=len(planned),greatest_sample_mismatch=0,visual=rows)
 b.write('tests/contact-clock.json',result)
 return result
if __name__=='__main__':score()
