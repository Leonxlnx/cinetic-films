"""Small art boards. This script makes selected stills, never video or a frame series."""
from paper import *
import time,importlib,argparse
def board(source,frames,cols=3,width=496,saveto=None,variant=0,full=False,seed=0):
 assert len(frames)<25 and len(frames)>0
 assert width%16==0
 h=width*9//16
 rows=(len(frames)+cols-1)//cols
 thumb=np.zeros(((h+14)*rows,cols*width,3),np.uint8)
 thumb[:]=(0x33,0x31,0x2d)
 s,c,im=canvas(width,h)
 if source=='origin':
  import origin as model
  def render(c,f):model.original(c,f,width,full)
 else:
  model=importlib.import_module(source)
  def render(c,f):model.paint(c,f,width,variant=variant,full=full,seed=seed)
 for i,f in enumerate(frames):
  t=time.monotonic()
  if not i%3:guard.budget(R,10)
  c.save()
  paper(c)
  render(c,f)
  c.restore()
  x=(i%cols)*width;y=(i//cols)*(h+14)
  thumb[y:y+h,x:x+width,:]=im[:,:,:3]
  cv.putText(thumb,str(f),(x+4,y+h+11),cv.FONT_HERSHEY_DUPLEX,.39,(251,245,242),1,cv.LINE_AA)
  print(f,'%.3fs'%(time.monotonic()-t),flush=True)
 if 'vent' in sys.modules:sys.modules['vent'].camera4.reset()
 file=store(saveto or 'board-'+source+'.jpg',thumb,96)
 return file
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('source')
 p.add_argument('frames',nargs='+',type=int)
 p.add_argument('-c','--cols',type=int,default=3)
 p.add_argument('-w','--width',type=int,default=496)
 p.add_argument('-v','--variant',type=int,default=0)
 p.add_argument('--seed',type=int,default=0)
 p.add_argument('--saveto',default=None)
 p.add_argument('--full',action='store_true')
 print(board(**vars(p.parse_args())))


