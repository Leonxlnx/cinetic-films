"""Inspect the two apertures and the slim final page at true trim size."""
import bench as b
from cut import Sensor
from PIL import Image,ImageDraw,ImageFont
import joins,os,numpy as np

def inspect():
 assert os.getenv('CINETIC_JOB_CAPPED')
 frames=(2384,2385,2386,2387,2388,2506,2507,2508,2509,2511,2533,2534,2535,
         2536,2537,2538,2539,2540,2541,2542,2543,2544,2545)
 cols=3
 width,height=390,132
 style=ImageFont.truetype(str(b.path('assets/inter.ttf')),14)
 img=Image.new('RGB',(cols*(width+2),((len(frames)+cols-1)//cols)*(height+22)),(30,34,32))
 g=ImageDraw.Draw(img)
 for i,f in enumerate(frames):
  if i%5==0:b.budget()
  x,y=(666,328)if f<2512 else(765,474)
  # Paper’s first printed rule, or the centerline where the tint closes.
  cam=Sensor(1920,(x,y,width,height))
  z=cam.rgb(f)
  assert cam.base[...,3].min()==255
  left,top=(i%cols)*(width+2),(i//cols)*(height+22)
  img.paste(z,(left,top))
  g.text((left+5,top+height+1),f'{f}',fill='white',font=style)
 img.save(b.path('proof/trim.png'))
 samples=joins.inspect('2384,2385,2388,2390,2505,2506,2507,2509,2511,2533,2537,2539,2540,2541,2542,2592',480)
 return max(v['mean']for v in samples)
if __name__=='__main__':print('Largest mean change',inspect())
