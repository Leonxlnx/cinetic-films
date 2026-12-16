"""Material tests on selected shots, with comparisons made before encoding."""
import bench as b
from cut import Sensor
from readiness import paper
import inkshade,water,board,os,sys,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont

def take(s,f):
 tic=time.perf_counter()
 cpu=time.process_time()
 image=s.still(f,style='sharp')
 seconds=time.perf_counter()-tic
 process=time.process_time()-cpu
 return image.copy(),dict(elapsed=round(seconds,4),cpu=round(process,4))

def lights():
 s=Sensor(1920)
 cv=b.cv()
 rows=[]
 for f in (650,711,1167,1179,1194,2244,2325):
  b.budget()
  out={}
  for mode in ('ink','direct','full','ink'):
   inkshade.TREATMENT=mode
   sample,cost=take(s,f)
   if mode=='ink' and 'ink'in out:mode='cropped'
   out[mode]=(sample,cost)
  delta=cv.absdiff(out['direct'][0],out['ink'][0])
  nonlinear=cv.absdiff(out['cropped'][0],out['full'][0])
  metrics={m:v[1]for m,v in out.items()}
  signals=delta[...,:3].max(axis=2)
  record=dict(frame=f,render=metrics,peak=int(signals.max()),above5=int((signals>5).sum()),
              mean=round(float(signals.mean()),6),coverage_loss=int(nonlinear.max()))
  rows.append(record)
  print(f,'cpu',[m['cpu']for m in metrics.values()],'peak',record['peak'],'mae',record['mean'],'mask',record['coverage_loss'],flush=True)
  del out
 b.write('tests/local-shadows.json',rows)
 inkshade.TREATMENT='ink'

def print_ink():
 s=Sensor(1920)
 cv=b.cv()
 positions=[(814,317,90),(1473,630,391),(1473,962,406),(2451,1051,472),(2451,1371,653)]
 modes=('direct','premul')
 w,h=483,242
 sheet,paste=paper(w,h,2,len(positions))
 records=[]
 for i,(frame,x,y) in enumerate(positions):
  readings={}
  b.budget()
  for j,mode in enumerate(modes):
   water.FILM=mode
   pixels,cost=take(s,frame)
   snap=cv.cvtColor(pixels[y:y+h,x:x+w],cv.COLOR_BGRA2RGB)
   readings[mode]=(snap,cost)
   paste(Image.fromarray(snap),i,j,frame,mode)
  diff=cv.absdiff(readings['direct'][0],readings['premul'][0])
  record=dict(frame=frame,location=[x,y],mean=round(float(diff.mean()),4),peak=int(diff.max()),
              costs={k:v[1]for k,v in readings.items()})
  print('Dye',frame,x,y,record['mean'],record['peak'],flush=True)
  records.append(record)
 b.write('tests/ink-sampling.json',records)
 sheet.save(b.path('proof/pigment.png'))
 water.FILM='premul'

def locked():
 import plate
 cv=b.cv()
 data=[]
 for width in (960,1920):
  camera=Sensor(width)
  for f in (489,507,1193,1589,1678,2325):
   b.budget()
   plate.REGISTER=True
   warm,cold=take(camera,f)
   light,registered=take(camera,f)
   assert np.array_equal(warm,light)
   plate.REGISTER=False
   standard,direct=take(camera,f)
   delta=cv.absdiff(standard,light)
   p=delta.max(axis=2)
   report=dict(frame=f,width=width,warm=registered,cold=cold,direct=direct,
               maximum=int(delta.max()),mean=round(float(delta.mean()),6),
               above3=int((p>3).sum()))
   data.append(report)
   print(width,f,report['maximum'],report['above3'],report['mean'],registered['cpu'],direct['cpu'],flush=True)
   del standard,light,warm,delta
 plate.REGISTER=True
 b.write('tests/fixed-photo.json',data)

def printed_word():
 # Crops at the original design size for the change of family and scale.
 specs=[(1975,42,318),(1979,44,318),(1981,90,305),(1983,129,296),
        (1985,173,274),(1986,197,271),(1987,237,261),(1989,321,256),
        (1992,460,251),(1998,651,256),(2006,971,334),(2013,1077,413)]
 width,height=549,220
 s,paste=paper(width,height,2,len(specs)//2,left=0)
 pen=ImageDraw.Draw(s)
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
 for j,(f,x,y)in enumerate(specs):
  b.budget()
  cam=Sensor(1920,(x,y,width,height))
  q=cam.rgb(f)
  col,row=j%2,j//2
  paste(q,row,col,f,'Ink landing')
  dx=(width+2)*col
  dy=(height+2)*row+25
  pen.rectangle((dx,dy,dx+43,dy+20),fill=(28,30,27))
  pen.text((dx+4,dy+2),str(f),fill='#f6f7ed',font=font)
 s.save(b.path('proof/ink-landing.jpg'),quality=96,subsampling=0)
 board.contact('cut','recover',[1972,1979,1982,1986,1990,1995,2003,2009,2015],400,3)

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 for item in sys.argv[1:]:
  if item=='word':printed_word()
  elif item=='shadows':lights()
  elif item=='ink':print_ink()
  elif item=='lock':locked()
  else:raise ValueError(item)
