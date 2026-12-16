"""Final lettering rehearsal. These are isolated illustrations and vector tests."""
from layout_checks import window
from studies import board
from assembly import *
import geometer, json, zipfile, hashlib

def signature_check():
 # Draw the press graphic once in its original path order with its original
 # per-path winding rules. Compare to the merged outline used during motion.
 from xml.etree import ElementTree as ET
 raw=(ROOT/'ref/DeepL.svg').read_bytes()
 package=zipfile.ZipFile(ROOT/'ref/logo.zip')
 choices=[name for name in package.namelist() if name.lower().endswith('.svg') and package.read(name)==raw]
 assert choices
 A=vector('DeepL.svg')
 size=decision.WIDTH
 base=sk.Surface(544,268)
 ink=sk.Surface(544,268)
 c=base.getCanvas();c.clear(WHITE);c.translate(272,134);c.scale(size/A.w,size/A.w);c.translate(-A.x,-A.y)
 count=0
 for part in ET.fromstring(raw).iter():
  if part.tag.split('}')[-1]!='path':continue
  pen=Outline();parse_path(part.attrib['d'],pen)
  if part.attrib['class']=='cls-2':pen.p.setFillType(sk.PathFillType.kEvenOdd)
  c.drawPath(pen.p,paint(0xff0f2b46))
  count+=1
 c=ink.getCanvas();c.clear(WHITE)
 logo(c,width=size,x=272,y=134)
 a=pixels(base).astype(np.int16);b=pixels(ink).astype(np.int16)
 d=abs(a-b)
 ys,xs=np.where(np.min(a[:,:,:3],axis=2)<140)
 diff=np.max(d[:,:,:3],axis=2)
 result=dict(sha256=hashlib.sha256(raw).hexdigest(),archive_entry=choices,paths=count,
  large_changes=int(np.sum(diff>10)),mean_abs=round(float(diff.mean()),7),peak=int(d.max()),
  width=float(A.w),height=float(A.h),center_offset=[(int(xs.max())+int(xs.min())+1-544)/2,
  (int(ys.max())+int(ys.min())+1-268)/2])
 (ROOT/'work/mark-source.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print('Signature',result,flush=True)
 assert result['large_changes']<100 and max(map(abs,result['center_offset']))<1.
def studies():
 signature_check()
 window('f-hook',[967,969,970,971,972,973,974,975,976,977,978,979],frame,(804,257,1033,678),6,1.)
 window('leave-I',[530,533,536,539,542,545],frame,(247,335,777,620),3,.86)
 window('article-ready',[1727,1731,1736,1739,1742,1745],frame,(1039,407,1280,664),3,1.3)
 board('earlier-reads',[62,125,129,134,321,332,339,405,529,542,555,620],frame,4,383)
 board('f-word',[945,953,962,970,975,979,984,1000,1038],frame,3,452)
 board('conservation',[(f,m) for m in (0,2,6,7) for f in (1883,1900,1920,1944)],
    lambda c,p:gift.settle(c,p[0],True,p[1]),4,409)
 board('registered',[1680,1694,1704,1717,1731,1757,1790,1838,1878,1892,1920,1954],frame,4,409)
def mechanics():
 # The current setup differs in four independent stretches. Sample at twice
 # projection rate there and inspect the problematic margins at the ends.
 for i,(l,r) in enumerate([(116,146),(298,350),(519,570),(943,999),(1680,1746),(1843,1967)]):
  guard.budget(ROOT,10)
  geometer.inspect(l,r,.5,'changed'+str(i))
def first_action():
 import recipient,runpy
 runpy.run_module('recipient',run_name='__main__')
 runpy.run_module('answerback',run_name='__main__')
 check={}
 for style in range(1,6):
  flags=[]
  for t in np.arange(618,648,.5):
   canvas=geometer.Measure()
   recipient.trial(canvas,(t,style))
   ink,hits=canvas.check()
   if hits:flags.append([t,hits])
  check[style]=flags
  print('Recipient',style,'risk count',len(flags),flags[:1])
 (ROOT/'work/recipient-inspection.json').write_text(json.dumps(check,indent=2),encoding='utf-8')
def holding():
 # The moment when a fractional-width change becomes fully still.
 ink=sk.Surface(544,268)
 c=ink.getCanvas();c.translate(272-X,134-Y)
 c.clear(WHITE);decision.frame(c,HOLD)
 exact=pixels(ink).astype(np.int16)
 reads=[]
 for t in (2586,2587,2588):
  c.clear(WHITE);decision.frame(c,t)
  diff=abs(exact-pixels(ink).astype(np.int16))
  reads.append([t,int(diff.max()),int(np.sum(diff>0))])
 print('Last impression',reads,flush=True)
if __name__=='__main__':
 studies()
 holding()
 first_action()
 mechanics()
 import inkcheck,focus
 focus.placements()
 inkcheck.inspect()
