"""Unified film clock. One unit is 1/60 s. All poses remain sample-able."""
import bench as b
from stock import *
from dataclasses import dataclass
from bisect import bisect_right
from functools import lru_cache
import coda
import edits
import exchange
import dotgain

def show(c,t,variant='A'):
 if variant=='B' and 1498<=t<1968:
  edits.show(c,t,True)
 else:coda.show(c,t)

# This is an exposure sheet, not a resampling table. Every temporal sample is
# an independent calculation of the scene at a fractional frame. The main 
# gestures are exposed more briefly than the hand-offs surrounding them.
# Frame, sample count at 1080p, shutter fraction, most important motion.
SHEET=(
 (0,3,.37,'paper opens'),
 (13,5,.31,'first line sets'),
 (42,1,0,'fold appears'),
 (97,3,.35,'upper edges lift'),
 (108,7,.21,'ink closes'),
 (129,5,.29,'file name gathers'),
 (151,1,0,'the file'),
 (169,3,.33,'the Pen draws down the opening'),
 (211,1,0,'the path'),
 (237,3,.32,'the page releases'),
 (245,7,.24,'copper to paper'),
 (263,5,.28,'the studio sets'),
 (289,1,0,'riverbank'),
 (302,3,.31,'line and photo'),
 (363,1,0,'river | bank'),
 (371,3,.29,'Vector lifts'),
 (382,7,.22,'rail and brush'),
 (401,3,.32,'tangent'),
 (417,5,.29,'Layers arrive'),
 (426,7,.191,'the label rail travels with the panel'),
 (448,7,.218,'placing the photo'),
 (452,9,.15,'the copper print moves under the panel'),
 (465,5,.21,'photo arrives'),
 (469,3,.31,'the image row under drag'),
 (490,1,0,'the drop zone'),
 (496,9,.158,'clipping'),
 (511,1,0,'the clipped image'),
 (539,3,.143,'discrete cell growth'),
 (558,1,0,'Pixel resolves'),
 (576,5,.257,'Pixel to a sentence'),
 (603,3,.287,'the cyan channel'),
 (611,7,.188,'dials opening under the wheel'),
 (615,9,.145,'the moving dial scale'),
 (626,7,.17,'limits of the cyan range'),
 (632,3,.239,'the selected channel'),
 (636,1,0,'the actual color front'),
 (656,3,.245,'follow the handle'),
 (663,7,.163,'bring in the saturation adjustment'),
 (677,3,.222,'expose the luminosity adjustment'),
 (685,1,0,'the three new values'),
 (715,5,.222,'inspector begins to close'),
 (722,7,.189,'thin rules leave the picture'),
 (737,3,.21,'color fills the frame'),
 (746,5,.28,'pulling out the color plate'),
 (774,3,.29,'blue type seats'),
 (794,1,0,'the separated layer'),
 (824,3,.33,'opening the panel'),
 (841,5,.241,'the crop finds its thumbnail'),
 (852,9,.162,'aerial detail sits in its frame'),
 (865,5,.211,'thumbnail takes the full image'),
 (867,3,.31,'HSL finds its place'),
 (884,1,0,'the hierarchy'),
 (912,5,.276,'a frame out of the selected row'),
 (943,3,.334,'the frame takes more words'),
 (983,1,0,'a composed line'),
 (997,3,.316,'baseline turns into shoreline'),
 (1038,1,0,'first long curve'),
 (1073,3,.309,'two lines over one bank'),
 (1078,5,.25,'ink crosses the edge into the photograph'),
 (1097,3,.309,'fresh line arrives'),
 (1118,1,0,'breaking the phrase'),
 (1141,3,.314,'break across the fold'),
 (1149,7,.181,'Text Wrap arrives'),
 (1165,5,.227,'ninety degrees to the composing stick'),
 (1170,7,.191,'the turn'),
 (1180,5,.235,'the landing'),
 (1186,1,0,'the text wrap inspector'),
 (1194,3,.226,'the text measure opens'),
 (1198,7,.169,'press the same ink across the line endings'),
 (1209,5,.203,'the final measure'),
 (1214,1,0,'the rows settle'),
 (1215,3,.315,'Tight releases the line'),
 (1223,5,.27,'the complete spread'),
 (1229,9,.174,'the panel releases the words'),
 (1240,5,.223,'the page opens'),
 (1253,1,0,'first arrangement'),
 (1269,5,.226,'move to a single letter'),
 (1276,9,.151,'through the a'),
 (1293,3,.325,'a space for the insertion'),
 (1325,1,0,'the inserted word'),
 (1390,7,.204,'from ink to paper'),
 (1418,3,.29,'the request'),
 (1442,3,.395,'more river'),
 (1482,1,0,'the open phrase'),
 (1498,3,.303,'the requested bend'),
 (1533,5,.278,'the selected node'),
 (1579,1,0,'one point'),
 (1649,3,.314,'drag begins'),
 (1665,5,.245,'handles and type fold together'),
 (1697,3,.32,'drag ends'),
 (1731,1,0,'the crop changes'),
 (1752,3,.28,'fifteen words'),
 (1791,5,.25,'three line changes'),
 (1817,7,.203,'three words cross the column'),
 (1836,5,.218,'the new clause lands'),
 (1855,3,.311,'the new breaks'),
 (1879,1,0,'registered copy'),
 (1916,3,.314,'from one column'),
 (1928,5,.234,'into print'),
 (1964,1,0,'the composition'),
 (1978,5,.248,'finding blue'),
 (1989,7,.196,'blue leaves the body text'),
 (2006,5,.223,'the question settles'),
 (2014,3,.34,'the live question'),
 (2056,5,.197,'the adjustment row comes back'),
 (2072,3,.264,'setting in the page'),
 (2078,1,0,'the same row'),
 (2097,3,.315,'return to the setting'),
 (2102,7,.173,'second slider travels up'),
 (2116,3,.277,'question answered'),
 (2134,1,0,'cyan recovers'),
 (2155,3,.279,'the thumb'),
 (2204,1,0,'the true print color'),
 (2218,5,.235,'from blue to the spread'),
 (2261,3,.343,'the PDF preset'),
 (2278,7,.185,'press formats open'),
 (2308,3,.276,'print is chosen'),
 (2315,1,0,'the press proof'),
 (2354,3,.273,'a single print leaves'),
 (2387,3,.336,'paper, ink, color and type'),
 (2404,5,.247,'the vector and source open'),
 (2418,7,.178,'the separated color front'),
 (2439,5,.235,'the ink impression reaches its edge'),
 (2446,1,0,'the layered source'),
 (2464,3,.243,'the plates return'),
 (2471,7,.176,'ink registers on the river'),
 (2489,5,.228,'the point seats'),
 (2505,1,0,'fully aligned'),
 (2510,5,.295,'the shared folio'),
 (2543,3,.362,'the signature opens'),
 (2574,1,0,'settle'),
 (2592,1,0,'locked'),
 (2700,1,0,'out'))
STARTS=tuple(v[0]for v in SHEET)
assert all(a<b for a,b in zip(STARTS,STARTS[1:]))

def title_exposure(f,size):
 # At 1286 the left edge of the e crosses 232 pixels per frame.
 # A 202 degree exposure smooths the outer strokes while preserving
 # the a in the centre. Allow roughly two pixels per sample there.
 gain=fade(f,1276,1282)*(1-fade(f,1289,1294))
 width=.151+.409*gain
 half=max(4,round(size*(4.+28.*gain)))
 return 1+2*half,width

def schedule(f,size=1,style='film'):
 a,n,shutter,subject=SHEET[bisect_right(STARTS,f)-1]
 if style=='sharp' or n==1:return 1,0
 if style=='wide':return min(11,n+4),.571
 if style=='light':
  return {3:1,5:3,7:3,9:5}[n],shutter
 if style!='film':raise ValueError(style)
 if 1277<=f<1295:return title_exposure(f,size)
 if 2354<=f<2387:return 3,.273
 if size<=.49:
  n={3:1,5:3,7:3,9:5}[n]
 elif size<.8:n={3:3,5:3,7:5,9:7}[n]
 return n,shutter

@lru_cache(60)
def weights(count,extent):
 if count<=1:return ()
 # Slightly center-weighted. Sum normalized at each addition. Identical pixels
 # survive a pass exactly even at the edge of a long held phrase.
 div=count//2
 previous=1.
 taps=[]
 for i in range(1,div+1):
  z=i/(div+.5)
  current=2*(1-.59*z*z)
  ratio=current/(current+previous)
  taps.append((z*extent*.5,ratio))
  previous+=current
 return tuple(taps)

class Sensor:
 """Direct pixels in compositor order. The returned array is reused every call."""
 def __init__(self,width=1920,rect=None,style='film'):
  assert width%16==0
  self.size=width/W
  self.width=width
  self.height=width*9//16
  self.style=style
  x,y,w,h=rect or (0,0,width,self.height)
  self.rect=x,y,w,h
  self.cv=b.cv()
  self.base=np.empty((h,w,4),np.uint8)
  self.early=np.empty_like(self.base)
  self.late=np.empty_like(self.base)
  self.num=0
  info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
  self.views=[]
  for p in (self.base,self.early,self.late):
   surf=sk.Surface.MakeRasterDirect(info,p,p.strides[0])
   cv=surf.getCanvas()
   cv.translate(-x,-y)
   cv.scale(self.size,self.size)
   self.views.append((surf,cv))
 def expose(self,i,t,variant):
  surf,c=self.views[i]
  c.save()
  try:show(c,max(0.,min(t,2699.99)),variant)
  finally:c.restore()
  self.num+=1
 def still(self,f,variant='A',style=None):
  count,width=schedule(f,self.size,style or self.style)
  self.expose(0,f,variant)
  # Delay quantisation until the sum is complete for the long exposure.
  # Each fractional pose includes the actual type, page, image and masks.
  if count>11:
   acc=self.base.astype(np.float32)
   for delta,gain in weights(count,width):
    self.expose(1,f-delta,variant)
    self.expose(2,f+delta,variant)
    self.cv.accumulateWeighted(self.early,acc,gain/(2.-gain))
    self.cv.accumulateWeighted(self.late,acc,gain*.5)
   self.cv.convertScaleAbs(acc,dst=self.base)
   return self.base
  for delta,gain in weights(count,width):
   self.expose(1,f-delta,variant)
   self.expose(2,f+delta,variant)
   self.cv.addWeighted(self.early,.5,self.late,.5,0,dst=self.early)
   self.cv.addWeighted(self.base,1-gain,self.early,gain,0,dst=self.base)
  return self.base
 def rgb(self,f,variant='A',style=None):
  import PIL.Image
  mat=self.still(f,variant,style)
  return PIL.Image.fromarray(self.cv.cvtColor(mat,self.cv.COLOR_BGRA2RGB))

def describe():
 from collections import Counter
 return {w:dict(Counter(schedule(f,w/W)[0]for f in range(2700)))for w in (768,1280,1920)}
if __name__=='__main__':
 for w,k in describe().items():
  print(w,k,sum(q*n for q,n in k.items()))
