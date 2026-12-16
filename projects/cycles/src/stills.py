"""Small, nonconsecutive design boards for the workprint. No video or frame sequences."""
from ink import *
from PIL import ImageDraw,ImageFont
import importlib

def sheet(scene,frames,name='study',width=480,cols=3,ss=1.2):
 assert 1<len(frames)<=24
 h=round(width*9/16)
 gutter=5;label=22
 cells=Image.new('RGB',(cols*width+(cols+1)*gutter,((len(frames)+cols-1)//cols)*(h+label+gutter)+gutter),(40,42,50))
 draw=ImageDraw.Draw(cells)
 font=ImageFont.truetype(str(FONT),13)
 begin=time.perf_counter()
 costs=[]
 for n,f in enumerate(frames):
  if n%8==0:guard.budget(proj,10)
  start=time.perf_counter()
  d=Desk(round(width*ss));scene(d,f)
  raw=d.pil()
  costs.append(round(1000*(time.perf_counter()-start),1))
  ix=gutter+(n%cols)*(width+gutter)
  iy=gutter+(n//cols)*(h+gutter+label)
  tile=raw.resize((width,h),Image.Resampling.LANCZOS)
  cells.paste(tile,(ix,iy))
  draw.text((ix+5,iy+h+2),f'{f:04d}     {f/60.:.2f}s',font=font,fill='#D8DDFF')
 cells.save(proof/(name+'.jpg'),quality=94,subsampling=0)
 print(name,f'{time.perf_counter()-begin:.2f} s',costs,flush=True)
def route(spec):
 module,_,func=spec.partition('.')
 return getattr(importlib.import_module(module),func or 'scene')
if __name__=='__main__':
 guard.budget(proj,10)
 if len(sys.argv)<5:raise ValueError('stills.py opening sheet 480 3 0,7,23')
 _,spec,name,width,cols,frames,*params=sys.argv
 sheet(route(spec),[int(k) for k in frames.split(',')],name,int(width),int(cols),float(params[0]) if params else 1.24)
