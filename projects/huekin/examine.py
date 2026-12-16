"""Decoded exposure sheets and three independent checks for Huekin.

The pulse chart looks for single-picture reversals, the reading chart tests
the starts and last full positions declared in edit.json, and the date
tracker compares the actual glyphs through all 535 positions of the linked
hue change. All samples come from the delivered file.
"""
from verify import *
from PIL import ImageDraw, ImageFont
import csv,math
from sensor import cv
CHECKS=ROOT/'checks'
EDIT=ROOT/'edit.json'
WIDTH=416
HEIGHT=234
LABEL=27
def decoded(fmt,width=WIDTH):
 h=width*9//16
 size=width*h*3
 decode=(f'scale=w={width}:h={h}:in_color_matrix=bt709:in_range=tv:out_range=pc:'
  'flags=accurate_rnd+lanczos+full_chroma_int+full_chroma_inp,format=rgb24')
 cmd=strict(fmt.output)+['-an','-sn','-vf',decode,'-map','0:v:0',
  '-pix_fmt','rgb24','-c:v','rawvideo','-threads:v','1','-fps_mode:v','passthrough',
  '-f','rawvideo','pipe:1']
 pipe=subprocess.Popen(cmd,stdout=subprocess.PIPE)
 try:
  for i in range(fmt.count):
   if i%360==0:guard.budget(ROOT,10)
   data=pipe.stdout.read(size)
   assert len(data)==size,('Truncated reduced decode',i,len(data),size)
   yield fmt.first+i,np.frombuffer(data,dtype=np.uint8).reshape(h,width,3)
  tail=pipe.stdout.read()
  assert len(tail)==0 and pipe.wait()==0
 except BaseException:
  pipe.terminate();pipe.wait();raise

class Sheet:
 def __init__(self,dir,label,indices,cols=3,ref=0,mode='frame'):
  self.filename=dir/f'{label}.jpg'
  self.slots={n:k for k,n in enumerate(indices)}
  self.grid=Image.new('RGB',(WIDTH*cols,(HEIGHT+LABEL)*math.ceil(len(indices)/cols)),0x271326)
  self.cols=cols;self.draw=ImageDraw.Draw(self.grid)
  self.completed=set()
  self.body=ImageFont.truetype(str(ROOT/'source'/'instrumentsans.ttf'),17)
  self.bold=ImageFont.truetype(str(ROOT/'source'/'instrumentsans.ttf'),17)
  self.bold.set_variation_by_name('SemiBold')
  self.ref=ref;self.mode=mode
  self.saved=False
 def add(self,n,picture):
  if n not in self.slots:return
  k=self.slots[n]
  x=WIDTH*(k%self.cols)
  y=(HEIGHT+LABEL)*(k//self.cols)
  self.grid.paste(Image.fromarray(picture),(x,y))
  self.draw.text((x+10,y+HEIGHT+2),f'{n:04d}',fill=(255,167,199),font=self.bold)
  self.draw.text((x+76,y+HEIGHT+2),f'{n/60:.2f} s',fill=(253,248,241),font=self.body)
  if self.ref:
   self.draw.text((x+211,y+HEIGHT+2),f'+ {(n-self.ref)/60:.2f} s',fill=(187,243,216),font=self.body)
  if self.mode=='read':
   self.draw.text((x+211,y+HEIGHT+2),'Enter' if k%2==0 else 'Last full frame',
    fill=(204,191,251),font=self.body)
  self.completed.add(n)
  if self.completed==self.slots.keys():
   self.grid.save(self.filename,quality=95,subsampling=0)
   self.saved=True
   del self.grid,self.draw

def proof_sheets(path):
 return [
 Sheet(path,'01-pin',[896,916,929,941,950,960,971,980,986,987,988,996],3,896),
 Sheet(path,'02-ink',[1000,1009,1018,1028,1032,1038,1051,1062,1076,1091,1095,1101],3,896),
 Sheet(path,'03-impression',[1106,1112,1113,1114,1119,1128,1136,1144,1152,1162,1179,1187],3,896),
 Sheet(path,'04-relief',[1196,1202,1211,1219,1225,1232,1249,1275,1286,1299,1307,1315],3,896),
 Sheet(path,'05-lettercuts',[1323,1329,1335,1340,1345,1351,1355,1369,1381,1398,1417,1439],3,896)]
def short_sheets(path):
 return [
 Sheet(path,'01-print',[1856,1865,1878,1883,1896,1911,1935,1953,1965,1966,1975,1995],3,1856),
 Sheet(path,'02-arrow',[2006,2037,2043,2049,2053,2059,2065,2068,2075,2099,2113,2124],3,1856),
 Sheet(path,'03-ramp',[2132,2141,2151,2160,2179,2198,2204,2211,2223,2232,2247,2271],3,1856)]
def page_sets(path,name,items,n=15,cols=3,mode='frame'):
 return [Sheet(path,f'{name}-{q//n+1:02d}',items[q:q+n],cols,mode=mode)
  for q in range(0,len(items),n)]
def all_sheets(path):
 edit=pick(EDIT)
 plan=[r['sample'] for r in edit]
 exact=[k for r in edit if 'line' in r for k in (r['readable'],r['read_until']-1)]
 steps=[
  (0,15,29,44,66,79,98,110,111,126,150,161),
  (174,189,207,218,227,233,238,251,260,271,283,300),
  (309,315,321,329,339,353,354,375,396,427,447,465),
  (466,492,512,528,542,565,579,590,603,625,647,666),
  (681,690,696,702,704,707,711,714,723,733,751,773),
  (795,817,861,868,876,884,899,921,941,962,980,987),
  (988,997,1010,1032,1047,1067,1084,1095,1100,1106,1113,1114),
  (1126,1142,1159,1179,1194,1214,1235,1277,1294,1305,1321,1336),
  (1341,1354,1369,1381,1396,1414,1431,1458,1464,1478,1498,1515),
  (1527,1549,1551,1562,1575,1598,1614,1635,1649,1650,1678,1695),
  (1717,1724,1736,1748,1764,1779,1795,1816,1838,1855,1868,1883),
  (1896,1924,1946,1955,1965,1966,1977,1998,2037,2049,2054,2062),
  (2076,2101,2113,2125,2132,2148,2164,2198,2232,2242,2265,2271),
  (2288,2305,2319,2320,2352,2368,2369,2393,2408,2417,2427,2436),
  (2449,2466,2492,2518,2541,2547,2548,2563,2579,2590,2603,2699)]
 pages=[Sheet(path,f'turn-{i+1:02d}',s) for i,s in enumerate(steps)]
 return pages+page_sets(path,'edit',plan,12)+page_sets(path,'read',exact,8,2,'read')
def white_date(img):
 # Absolute subtitle area excluding both the flanking navigation and any
 # small lowercase. A pixel with high simultaneous R, G and B is type.
 z=WIDTH/1920
 x1,x2,y1,y2=[round(n*z) for n in (463,1457,592,758)]
 tile=img[y1:y2,x1:x2]
 return np.clip((np.min(tile,axis=2).astype('float32')-119.)/130.,0.,1.)
def register(image,base):
 # Motion is measured in the white edges. Phase correlation operates on a
 # reduced image and reports estimated displacements in native coordinates.
 (dx,dy),strength=cv.phaseCorrelate(base,image)
 score=np.corrcoef(image.ravel(),base.ravel())[0,1]
 return dict(dx=round(dx*1920/WIDTH,4),dy=round(dy*1920/WIDTH,4),
  confidence=round(float(strength),5),correlation=round(float(score),6))
def format_table(path,values):
 with open(path,'w',encoding='utf8',newline='') as fp:
  w=csv.DictWriter(fp,fieldnames=values[0].keys());w.writeheader()
  w.writerows(values)
def scan(fmt):
 assert in_gate()
 guard.budget(ROOT,10)
 dir=CHECKS/fmt.name
 dir.mkdir(exist_ok=True,parents=True)
 print('Scanning the decoded file from end to end.',now(),flush=True)
 pages=all_sheets(dir) if fmt.full else proof_sheets(dir) if fmt.name=='proof' else short_sheets(dir)
 gate={}
 for s in pages:
  for n in s.slots:gate.setdefault(n,[]).append(s)
 reg=[];scores=[];a=b=base=None
 for n,img in decoded(fmt):
  for s in gate.get(n,[]):s.add(n,img)
  if 1883<=n<=2417:
   fg=white_date(img)
   if base is None:base=fg.copy()
   reg.append(dict(frame=n,**register(fg,base)))
  small=cv.resize(img,(176,99),interpolation=cv.INTER_AREA).astype('int16')
  if b is not None:
   jump=float(np.mean(np.abs(small-b)))
   if a is not None:
    back=(scores[-1]['delta']+jump-float(np.abs(small-a).mean()))*.5
    scores[-1]['reversal']=round(max(back,0.),5)
   scores.append(dict(frame=n,delta=round(jump,5),reversal=0.))
  a,b=b,small
 assert len(scores)==fmt.count-1
 assert all(s.saved for s in pages),[(s.filename,set(s.slots)-s.completed) for s in pages if not s.saved]
 format_table(dir/'movement.csv',scores)
 info=dict(movie=fmt.name,hash=identify(fmt.output),samples=fmt.count,
  sampled_positions=len(gate),sheets=len(pages),
  strongest_transitions=sorted(scores,key=lambda r:-r['delta'])[:18],
  strongest_returns=sorted(scores,key=lambda r:-r['reversal'])[:16])
 if reg:
  if fmt.full:assert len(reg)==535
  format_table(dir/'registration.csv',reg)
  info['registration']=dict(positions=len(reg),from_frame=reg[0]['frame'],through=reg[-1]['frame'],
      basis='Estimated offsets of the white type from a 416 by 234 scaled decode in native pixels. The visual check of the actual bearings takes precedence.',
      worst=min(reg,key=lambda r:r['correlation']),
      most_movement=max(reg,key=lambda r:abs(r['dx'])+abs(r['dy'])))
 put(dir/'look.json',info)
 print('Movement checks',json.dumps(info,indent=1),flush=True)
 return info

def critical_review(fmt):
 assert in_gate() and fmt.name=='final'
 path=ROOT.parents[1]/'cinetic-studio'/'scripts'/'review.py'
 args=[sys.executable,'-B',str(path),str(fmt.output),'--out',str(ROOT/'review'),
  '--web','--fps','60','--seconds','45','--size','1920x1080','--max-peak','-1.2',
  '--launch','--edit',str(EDIT),'--cues',str(ROOT/'matches.json'),'--html',
  '--width','352','--radius','5']
 for t in pick(ROOT/'details.json'):
  args+=['--detail',*map(str,t)]
 print('Running the shared review on the master.',now(),flush=True)
 subprocess.run(args,check=True)
if __name__=='__main__':
 fmt=FORMATS[sys.argv[1]]
 if '--review-only' not in sys.argv:scan(fmt)
 if '--review' in sys.argv or '--review-only' in sys.argv:critical_review(fmt)
