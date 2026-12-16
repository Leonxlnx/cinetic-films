"""Small decoded review sheets and one full-size master poster.

During the strict decode the contact sheets consume only a handful of samples.
The image and chroma planes are averaged to each review size before converting
back from limited Rec.709. The poster uses FFmpeg's full chroma interpolation
at native dimensions and an independently checked exact sample index.
"""
import bench as b
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from dataclasses import dataclass
from collections import defaultdict
import os,json,sys,math,hashlib,time
import numpy as np
import follow

PULL=(1497,1524,1546,1563,1591,1638,1659,1667,1674,1684,1696,1705,
      1716,1731,1757,1772,1788,1809,1827,1856,1891,1921,1941,1967)
SENTENCE=(1795,1803,1812,1819,1823,1825,1826,1828,1830,1833,1838,1844,1849,1854,1859)
PINPOINT=(1812,1819,1824,1826,1829,1833,1838,1843,1849,1855)
POSTERS=(63,353,360,516,708,812,1125,1146,1263,1474,1599,1893,1972,2195,2452,2612)

@dataclass(frozen=True)
class Plan:
 name:str
 frames:tuple
 width:int=320
 columns:int=4
 @property
 def height(self):return self.width*9//16
 @property
 def rows(self):return math.ceil(len(self.frames)/self.columns)

def swatch(planes,size,cv):
 w,h=size
 Y,Cb,Cr=[cv.resize(q,size,interpolation=cv.INTER_AREA)for q in planes]
 Y=(Y.astype(np.float32)-16)*(255./219.)
 cb=(Cb.astype(np.float32)-128)*(255./224.)
 cr=(Cr.astype(np.float32)-128)*(255./224.)
 rgb=np.stack([Y+1.5748*cr,Y-.187324*cb-.468124*cr,Y+1.8556*cb],axis=-1)
 return Image.fromarray(np.clip(rgb+.5,0,255).astype(np.uint8))

def choices(d):
 if d.first>0:
  yield Plan('pull',PULL,320,4)
  yield Plan('point',(1654,1663,1664,1665,1670,1676,1677,1678,
                      1679,1682,1687,1688,1689,1692,1698,1704),384,4)
  yield Plan('sentence',SENTENCE,424,3)
  yield Plan('gesture',PINPOINT,432,2)
  return
 beats=b.read('edit.json')
 lines=[v for v in beats if v.get('line')]
 # Check both declared reading edges and both sides of each claim.
 for i in range(0,len(lines),5):
  edges=[]
  for r in lines[i:i+5]:
   a,z=r['readable'],r.get('read_until',2700)
   edges.extend([max(0,a-4),a,z-1,min(2699,z+3)])
  yield Plan(f'read-{i//5+1}',tuple(edges),304,4)
 featured=tuple(v['sample']for v in beats)
 for i in range(0,len(featured),20):
  yield Plan(f'map-{i//20+1}',featured[i:i+20],304,4)
 yield Plan('poster',POSTERS,352,4)
 # Each group of three is a complete line in its clearest active setting,
 # followed by two more complete lines. One phone-width line per impression.
 phone=(72,233,356,518,684,861,1041,1125,1356,1474,1622,1776,1865,2068,
        2174,2342,2451,2654)
 assert len(lines)==len(phone) and all(v['readable']<=f<v['read_until'] for v,f in zip(lines,phone))
 yield Plan('phone',phone,320,3)
 # The four columns share a page position. They let us compare approach,
 # landing, release and the next destination at different points in the edit.
 # Earlier wrap, new wrap, proof, editable file. Preserve left/right relation.
 yield Plan('geography',(1238,1254,1269,1277,1950,1968,1980,1988,
                         2251,2265,2288,2303,2483,2509,2515,2525),320,4)
 yield Plan('seams',tuple(z for x in d.cuts[1:-1] for z in (x-1,x)),288,4)
 yield Plan('changes',SENTENCE,416,3)
 yield Plan('point',(1663,1664,1665,1677,1678,1679,1687,1688,1689),448,3)
 # The proof and director's cut need more detailed attention than the final
 # frame index. These sheets also make any revised timing easy to compare.
 for v in [
 ('open',0,8,13,16,19,24,33,38,47,63,94,110,115,119,123,128,134,141,148,160),
 ('pen',211,238,247,252,257,260,264,271,282,308,339,347,370,381,389,391,394,397,403,415),
 ('lift',420,429,436,445,460,470,481,486,491,498,509,532,541,545,549,552,555,558,565,574),
 ('blue',579,583,587,591,596,604,617,639,653,674,688,700,721,733,745,749,756,766,777,790),
 ('nest',805,819,831,841,850,858,867,881,903,914,918,923,931,940,947,957,966,974,985,999),
 ('curl',1001,1020,1048,1069,1077,1083,1087,1092,1096,1101,1111,1127,1149,1159,1164,1169,1171,1175,1179,1184),
 ('note',1191,1194,1198,1205,1214,1226,1239,1254,1269,1272,1275,1277,1280,1283,1289,1299,1306,1314,1321,1389),
 ('request',1393,1398,1402,1406,1411,1416,1421,1429,1444,1458,1470,1494,1511,1534,1539,1547,1555,1562,1570,1583),
 ('pull',1602,1649,1660,1666,1671,1676,1685,1693,1704,1714,1721,1736,1752,1765,1778,1791,1809,1857,1889,1916),
 ('restore',1921,1927,1934,1941,1948,1956,1964,1977,1983,1989,1995,2001,2009,2028,2045,2073,2092,2102,2109,2114),
 ('print',2119,2126,2134,2144,2155,2170,2186,2208,2220,2228,2234,2242,2248,2254,2261,2284,2307,2313,2346,2358),
 ('close',2362,2366,2371,2375,2379,2383,2390,2401,2418,2433,2474,2491,2507,2517,2531,2543,2559,2575,2592,2699)]:
  yield Plan(v[0],tuple(v[1:]),304,4)

class Book:
 def __init__(self,d):
  self.delivery=d
  self.where=b.path('proof')/d.name
  self.where.mkdir(exist_ok=True)
  self.font=ImageFont.truetype(str(b.path('assets/inter.ttf')),13)
  self.expect=defaultdict(list)
  self.pages={}
  self.index={}
  self.carry={}
  self.cv=b.cv()
  self.base=(23,26,24)
  self.contact=None
  if d.count==2700:
   from presscheck import Contact
   self.contact=Contact(d,self.where)
  for spec in choices(d):
   name=spec.name
   if name in self.pages:raise ValueError(name)
   im=Image.new('RGB',(spec.columns*(spec.width+2),spec.rows*(spec.height+23)),self.base)
   self.pages[name]=im
   self.index[name]=[]
   for i,f in enumerate(spec.frames):
    if not d.first<=f<d.last:raise ValueError(('Outside cut',name,f))
    self.expect[f].append((i,spec))

 def accept(self,f,image):
  if self.contact is not None:self.contact.accept(f,image)
  if follow.A<=f<follow.Z:
   self.carry[f]=follow.monitor(self.delivery,f,image)
  if f not in self.expect:return
  d=self.delivery
  h,w=d.height,d.width
  Y=image[:h]
  tail=image[h:].reshape(2,h//2,w//2)
  seen={}
  for i,spec in self.expect.pop(f):
   if spec.width not in seen:
    seen[spec.width]=swatch([Y,tail[0],tail[1]],(spec.width,spec.height),self.cv)
   im=seen[spec.width]
   sheet=self.pages[spec.name]
   x=(i%spec.columns)*(spec.width+2)
   y=(i//spec.columns)*(spec.height+23)
   sheet.paste(im,(x,y))
   label=f'{f:04d}      {f//60:02d}:{f%60:02d}     {d.name.replace("test-","").upper()}'
   ImageDraw.Draw(sheet).text((x+7,y+spec.height+2),label,(220,225,222),font=self.font)
   self.index[spec.name].append(f)
 def save(self):
  if self.expect:raise RuntimeError(('Missed',list(self.expect.keys())))
  follow.save(self.delivery,self.carry)
  for name,im in self.pages.items():
   if name=='gesture':im.save(self.where/(name+'.png'),compress_level=2)
   else:im.save(self.where/(name+'.jpg'),quality=95,subsampling=0)
  b.write(self.delivery.prefix+'-sheets.json',self.index)
  self.pages.clear()
  result=dict(sheets=len(self.index),pictures=sum(len(v)for v in self.index.values()))
  if self.contact is not None:result['inspection']=self.contact.save()
  return result

def pair():
 from film import DELIVERIES as deliveries
 # Interleave the same absolute pose in A and B. Use full-precision sheets
 # for judgement, then step the version-specific cuts in their own clocks.
 spec=next(q for q in choices(deliveries['test-a'])if q.name=='gesture')
 wh=(spec.width+2,spec.height+23)
 x,y=wh
 a=Image.open(b.path('proof/test-a/gesture.png'))
 c=Image.open(b.path('proof/test-b/gesture.png'))
 for j in (0,1):
  spread=Image.new('RGB',(x*2,y*5),(23,26,24))
  for i in range(5):
   col,row=(i+j*5)%2,(i+j*5)//2
   p=(x*col,y*row,x*(col+1),y*(row+1))
   for n,im in enumerate((a,c)):
    spread.paste(im.crop(p),(x*n,i*y))
  spread.save(b.path('proof')/f'paired-{j+1}.jpg',quality=97,subsampling=0)
 a.close();c.close()
 follow.compare()

def exact(d,f,width=None):
 import assurance as q
 if not d.first<=f<d.last:raise ValueError(f)
 w=width or d.width
 h=w*9//16
 filt=f'scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int:in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24'
 # Decode the short GOP from its preceding random-access point.
 at=f'{(f-d.first)/b.FPS:.6f}'
 args=[*q.byteargs(d),'-ss',at,'-i',d.output,'-frames:v','1','-map','0:v:0','-an','-sn',
       '-vf',filt,'-pix_fmt','rgb24','-fps_mode:v','passthrough','-f','rawvideo','-']
 raw=q.run(args)
 assert len(raw)==w*h*3
 return Image.frombytes('RGB',(w,h),raw)

def poster(frame):
 import assurance as q
 from film import DELIVERIES
 d=DELIVERIES['native']
 m=b.read(d.prefix+'-verified.json')
 assert m['sha256']==b.sha(d.output) and m['decoded']['frames']==2700
 assert not frame<0 and frame<2700
 path=b.path('poster.jpg')
 im=exact(d,frame)
 im.save(path,quality=97,optimize=True,subsampling=0)
 hdr=q.seek(d,frame)
 seen=b.read(d.prefix+'-seek.json')
 if str(frame)in seen:assert seen[str(frame)]==hdr
 with Image.open(path)as back:
  back.load()
  assert back.mode=='RGB' and back.size==(1920,1080)
  diff=b.cv().absdiff(np.asarray(back),np.asarray(im))
 stats=dict(frame=frame,source=m['sha256'],yuv420p=hdr,width=1920,height=1080,
            mae=round(float(diff.mean()),4),bytes=path.stat().st_size,sha256=b.sha(path))
 print('Poster',stats,flush=True)
 b.write('tests/poster.json',stats)
 return stats

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 if sys.argv[1]=='pair':pair()
 elif sys.argv[1]=='poster':poster(int(sys.argv[2]))
 elif sys.argv[1]=='still':
  from film import DELIVERIES
  d=DELIVERIES[sys.argv[2]]
  for n in sys.argv[3:]:
   b.budget()
   f=int(n)
   exact(d,f).save(b.path('proof')/d.name/f'f{f}.png')
 else:raise ValueError(sys.argv[1])
