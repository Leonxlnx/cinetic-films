"""Produce a director's board or a single still, never a frame dump."""
import sys
import bench
from stock import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
from importlib import import_module
import time,os
def scene(source,t,width=640):
 mod,_,option=source.partition('.')
 if mod not in ('inlet','system_frame','selective','binding','wind','request','edits','last','coda','cut','tests_still','unfold','retouch'):
  raise ValueError(mod)
 renderer=import_module(mod)
 s,c=canvas(width,width*9//16,BLACK)
 if option:renderer.show(c,float(t),option)
 else:renderer.show(c,float(t))
 return Image.fromarray(srgb(s))
def contact(source,head,frames,width=512,cols=3):
 single=len(frames)==1
 if not single and not os.getenv('CINETIC_JOB_CAPPED'):raise RuntimeError('Submit a contact sheet through queue_run.py')
 thumb=ImageFont.truetype(str(bench.P/'assets'/'inter.ttf'),14)
 thumb.set_variation_by_name("Medium")
 height=width*9//16
 target=Image.new("RGB",(cols*width,ceil(len(frames)/cols)*(height+22)),(24,26,26))
 pen=ImageDraw.Draw(target)
 tic=time.perf_counter()
 for i,frame in enumerate(frames):
  if i%6==0:bench.budget()
  if isinstance(frame,str)and ':'in frame:
   driver,arg=frame.split(':')
  else:driver,arg=source,frame
  picture=scene(driver,arg,width)
  if single:target=picture;break
  a=(i%cols)*width;b=(i//cols)*(height+22)
  target.paste(picture,(a,b))
  pen.text((a+8,b+height+2),f'{arg}     {driver}',fill=(210,212,210),font=thumb)
 p=bench.P/'proof'/(head+'.jpg')
 target.save(p,quality=95,subsampling=0)
 print(p.name,target.size,round(time.perf_counter()-tic,3),flush=True)
if __name__=="__main__":
 _,source,label,width,cols,*args=sys.argv
 contact(source,label,args,int(width),int(cols))
