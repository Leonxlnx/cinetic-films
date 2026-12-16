"""Pencil entry, pressure releases and full-resolution material study."""
import bench as b
from cut import Sensor
from readiness import paper
import board,inlet,cut,os,sys,time,cProfile,pstats,io
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw

def variations():
 times=(181,191,202,214,238,251,257,262)
 options=('steady','bridge','tide')
 width=400;height=width*9//16
 target,paste=paper(width,height,len(options),len(times))
 original=inlet.CURRENT
 try:
  for i,name in enumerate(options):
   inlet.CURRENT=name
   for j,f in enumerate(times):
    q=board.scene('cut',f,width)
    paste(q,j,i,f,name)
   b.budget()
 finally:inlet.CURRENT=original
 target.save(b.path('proof/pencil.jpg'),quality=96,subsampling=0)
 board.contact('cut','meet',[117,120,122,124,125,127,129,132,1473,1517,1533,1541],424,3)
 board.contact('cut','pressure',[490,498,501,504,506,508,510,513,518],368,3)

def timings():
 # Distinct medium and close illustrations. Not an image sequence or frame cache.
 times=(181,389,501,689,817,872,1125,1173,1473,1828,1969,2196,2371,2451,2592)
 camera=Sensor(1920)
 p=cProfile.Profile()
 records=[]
 width=350;height=width*9//16
 target=Image.new('RGB',(3*(width+2),5*(height+25)),(23,26,24))
 pen=ImageDraw.Draw(target)
 font=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
 for i,f in enumerate(times):
  b.budget()
  n=camera.num
  start=time.perf_counter()
  core=time.process_time()
  p.enable()
  shot=camera.rgb(f)
  p.disable()
  t=time.perf_counter()-start
  cpu=time.process_time()-core
  count=camera.num-n
  record=dict(frame=f,exposures=count,scene=cut.SHEET[cut.bisect_right(cut.STARTS,f)-1][3],
              seconds=round(t,4),cpu=round(cpu,4),each=round(cpu/count,5))
  records.append(record)
  x=(i%3)*(width+2)
  y=(i//3)*(height+25)
  target.paste(shot.resize((width,height),Image.Resampling.LANCZOS),(x,y))
  pen.text((x+4,y+height+3),f'{f:04d}      {record["scene"]}',font=font,fill=(229,231,222))
  print(f,count,round(t,3),round(cpu,4),flush=True)
 target.save(b.path('proof/materials.jpg'),quality=96,subsampling=0)
 b.write('tests/materials.json',records)
 out=io.StringIO()
 stats=pstats.Stats(p,stream=out)
 stats.strip_dirs().sort_stats('tottime').print_stats(30)
 stats.strip_dirs().sort_stats('cumtime').print_stats(42)
 b.path('tests/materials.log').write_text(out.getvalue(),encoding='utf8')

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 for task in sys.argv[1:]:
  if task=='variation':variations()
  elif task=='timing':timings()
  elif task=='optics':
   import optics
   optics.each()
  else:raise ValueError(task)
