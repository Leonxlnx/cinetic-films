"""Inspect both sides of each construction hand-off at an infinitesimal step.

Some real controls deliberately switch states in a single frame. A paper
edge, a word or a photograph should otherwise pass through the same position
when its construction changes. This test makes selected still differences,
not a timeline cache.
"""
import bench as b
from cut import Sensor
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np,sys,os
from collections import defaultdict

BOUNDARIES=(
 (46,104,122,134,168,181,256,266,288,300,372,377,381,382,397.56,398,402,416),
 (419,425,444,448,454,466,469,496,500.5,510,539,555,556,567,576,580,591,628,637,648,681,693,735,737,747),
 (750,820,830,840,845,849,864,870,915,921,930,954,1000,1001,1007,1034,1073,1080,1099),
 (1138,1162,1168,1178,1184,1192,1193,1211,1214,1218,1225,1248,1253,1269),
 (1287,1298,1305,1385,1410,1421,1426,1442,1498,1543,1557,1560,1621,1701,1702,1727),
 (1732,1758,1819,1852,1856,1914,1929,1950,1968,1987,1998,1999,2014,2097,2118,2121),
 (2218,2239,2240,2259,2269,2316,2354,2357,2388,2511,2542,2592))
EXPECTED={
 500.5:'parent thumbnail now contains the image',
 539:'the first water samples resolve',
 567:'a finer lattice takes the word',
 1193:'Tight is selected',
 1621:'selected node goes solid',
 1987:'the shorter question adopts the editorial face'}
def boundary(cam,f):
 frames=[]
 for t in (f-.0002,f+.0002):
  cam.expose(0,t,'A')
  rgb=cam.cv.cvtColor(cam.base,cam.cv.COLOR_BGRA2RGB)
  frames.append(rgb)
 x,y=frames
 diff=cam.cv.absdiff(x,y)
 peak=diff.max(axis=2)
 a,c=np.nonzero(peak>12)
 bbox=None
 if len(a):
  bbox=[int(c.min()),int(a.min()),int(c.max()+1),int(a.max()+1)]
 record=dict(boundary=f,maximum=int(peak.max()),mean=round(float(peak.mean()),6),
             area=int(len(a)),box=bbox,expected=EXPECTED.get(f))
 return record,x,y,diff

def inspect(key='full',width=384):
 width=int(width)
 if key=='full':chosen=sorted(set(t for row in BOUNDARIES for t in row))
 else:chosen=[float(v)for v in key.split(',')]
 cv=b.cv()
 cam=Sensor(width)
 notes=[]
 samples=[]
 for j,f in enumerate(chosen):
  if j%12==0:b.budget()
  record,x,y,diff=boundary(cam,f)
  notes.append(record)
  if record['area']>=19 or record['mean']>.033:
   samples.append((record,x,y,diff))
   print('Check',f,record['area'],record['mean'],record['box'],record['expected']or'',flush=True)
 samples=sorted(samples,key=lambda q:-q[0]['mean'])
 print('Examined',len(chosen),'registrations.',len(samples),'worth seeing.',flush=True)
 b.write('tests/passages-'+('complete'if key=='full'else'local')+'.json',notes)
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
 for start in range(0,len(samples),5):
  selected=samples[start:start+5]
  h,w,_=selected[0][1].shape
  sheet=Image.new('RGB',(3*w+4,(h+23)*len(selected)),(21,24,20))
  pen=ImageDraw.Draw(sheet)
  for n,(r,a,y,d)in enumerate(selected):
   ty=n*(h+23)
   for i,arr in enumerate((a,y,cv.convertScaleAbs(d,alpha=4))):
    sheet.paste(Image.fromarray(arr),((w+2)*i,ty))
   pen.text((6,ty+h+2),f'{r["boundary"]}       {r["area"]} px     {r["expected"]or"inspect"}',font=font,fill='#eeeeee')
  filename='passages'if key=='full'else'passages-local'
  sheet.save(b.path('proof')/(filename+f'-{start//5+1}.jpg'),quality=95,subsampling=0)
 return notes

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 inspect(*sys.argv[1:])
 if len(sys.argv)==1:
  import board
  board.contact('cut','blue-plate',[744,747,754,759,765,770,783,799,819,831,840,845,850,858,873],368,3)
