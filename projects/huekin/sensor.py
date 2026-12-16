"""A small virtual shutter for the faster changes of the mark.

The hero words, exact swatch values and edit boundaries stay registered to
their integer frame. Fast shoulders get more time samples than small type.
This is temporal sampling of the actual animated outlines on the output
canvas, with no interpolation between finished frames.
"""
from picture import *
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
HARD=frozenset((0,111,161,193,210,220,259,300,354,466,609,682,734,867,988,1095,
  1100,1114,1141,1185,1280,1336,1355,1464,1551,1650,1677,1724,1856,1883,1946,
  1966,2037,2049,2067,2113,2132,2241,2271,2294,2320,2369,2409,2418,2427,2433,
  2440,2442,2548,2574,2603))

# Begin and end, number of samples, half angle expressed as frame duration.
# Bursts are short to retain the pinpoint timing of type. In the exposed
# dialogue, silence and reading beats, the outline is the exact center pose.
PASSES=[
(1,14,3,.105),(14,43,5,.134),(43,64,3,.084),
(92,111,3,.139),(112,145,3,.107),(145,161,3,.131),
(162,190,5,.153),(204,212,3,.127),(212,238,5,.135),(238,255,5,.155),(255,283,3,.089),
(308,316,3,.105),(316,340,7,.161),(340,346,5,.159),(360,388,3,.085),
(388,450,5,.158),(450,461,3,.147),
(470,486,3,.094),(486,507,5,.128),(507,519,3,.09),
(547,575,3,.118),(575,595,5,.116),(595,603,3,.09),
(683,692,3,.105),(692,699,3,.082),(699,715,5,.055),(715,727,3,.081),
(779,817,3,.073),
(868,876,3,.129),(876,892,5,.143),(892,898,3,.095),
(952,971,3,.124),(971,985,5,.131),(985,988,3,.09),
(989,1008,3,.104),(1021,1079,3,.108),
(1101,1114,5,.121),(1115,1140,5,.136),(1141,1163,3,.094),
(1186,1208,5,.119),(1208,1225,3,.123),
(1295,1306,3,.127),(1306,1320,5,.138),(1320,1349,3,.095),
(1374,1397,3,.119),(1397,1428,5,.129),(1465,1483,3,.115),
(1485,1520,3,.089),(1542,1575,3,.103),(1575,1599,5,.133),
(1669,1685,3,.093),(1685,1716,5,.118),
(1725,1742,3,.113),(1742,1765,5,.123),(1765,1775,3,.116),
(1857,1883,5,.128),(1884,1899,3,.095),
(1947,1957,7,.21),(1957,1966,5,.149),(1967,1983,3,.091),
(2038,2049,5,.109),(2050,2067,5,.103),(2068,2078,3,.109),
(2114,2127,3,.135),(2127,2148,5,.121),
(2171,2225,3,.113),(2242,2267,5,.127),(2272,2291,3,.085),
(2410,2423,5,.109),(2423,2436,3,.089),(2436,2468,3,.081),
(2469,2507,3,.157),(2508,2542,3,.114),(2543,2548,3,.119),
(2549,2572,7,.124),(2572,2583,3,.091),(2583,2593,3,.085)]
ALWAYS=frozenset((73,161,224,234,281,307,354,466,609,644,655,682,704,734,817,867,941,
 987,988,1018,1032,1094,1095,1113,1114,1177,1179,1218,1280,1324,1355,1463,1464,
 1488,1516,1650,1723,1724,1764,1795,1816,1838,1882,1883,1965,1966,2048,2049,
 2076,2113,2151,2165,2232,2270,2271,2319,2320,2368,2369,2409,2417,2418,2436,
 2547,2548,2603))
def settings(frame,quality=2):
 if quality==0 or frame in HARD or frame in ALWAYS:return 1,0.
 for a,b,n,half in PASSES:
  if a<=frame<b:
   if quality==1:return (3,half*.74) if n>=5 else (1,0.)
   if quality==3:return min(9,n+2),half*1.52
   return n,half
 return 1,0.
def taps(n,half):
 if n==1:return [(0.,1.)]
 weights={3:[.21],5:[.203,.107],7:[.182,.126,.068],9:[.152,.125,.088,.041]}[n]
 out=[]
 for k,w in enumerate(weights[::-1]):
  point=half*(len(weights)-k)/len(weights)
  out.extend([(-point,w),(point,w)])
 out.append((0.,1-2*sum(weights)))
 return out
def profile():
 from collections import Counter
 summary={}
 for quality in (0,1,2,3):
  arms=Counter(settings(i,quality)[0] for i in range(2700))
  summary[str(quality)]=[sum(k*a for k,a in arms.items()),dict(sorted(arms.items()))]
 return summary

class Sensor:
 def __init__(self,width=1920,quality=2):
  assert width%32==0
  self.width=width
  self.height=width*9//16
  self.quality=quality
  self.work=Plate(width)
  self.integration=np.empty_like(self.work.a)
  self.last=None
  self.evaluations=0
 def expose(self,f):
  c=self.work.c
  c.clear(sk.ColorTRANSPARENT)
  frame(c,f)
  assert c.getSaveCount()==1
  self.evaluations+=1
  return self.work.a
 def read(self,f,force=None,opaque=False):
  assert isinstance(f,int) and 0<=f<2700
  if self.last is not None and f>=2603 and force is None:return self.last
  n,h=force if force is not None else settings(f,self.quality)
  if n==1:
   out=self.expose(f)
  else:
   out=self.integration
   total=0.
   for offset,w in taps(n,h):
    sample=self.expose(f+offset)
    if total<=0:np.copyto(out,sample)
    else:cv.addWeighted(out,total/(total+w),sample,w/(total+w),0,dst=out)
    total+=w
   assert abs(total-1)<1.e-6
  if opaque:
   assert out[:,:,3].min()==255,(f,'alpha',out[:,:,3].min())
  if f>=2603 and force is None:self.last=out.copy()
  return out
def still(out):
 from PIL import Image
 return Image.fromarray(cv.cvtColor(out,cv.COLOR_BGRA2RGB))
def proof(f,window=None):
 c=Sensor(1920)
 p=still(c.read(f,opaque=True))
 if window:p=p.crop(window)
 p.save(ROOT/'boards'/f'proof-{f}.jpg',quality=97,subsampling=0)
 print(f,'shutter',settings(f),p.size)
if __name__=='__main__':
 print(profile())
 if len(sys.argv)>1:proof(int(sys.argv[1]),tuple(map(int,sys.argv[2:])))
