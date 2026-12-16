from leaf import *
import importlib
def board(name,frames,mode,width=412,ncol=4,labels=None,module='leaf'):
 lib=importlib.import_module(module)
 times=[(p,i) for i in mode for p in frames]
 rh=round(width*9/16)
 pitch=19
 pad=7
 nrow=math.ceil(len(times)/ncol)
 w=ncol*(width+pad)+pad;h=nrow*(rh+pitch+pad)+pad
 s=sk.Surface(w,h);c=s.getCanvas();c.clear(0xffdde7ef)
 for j,(f,i) in enumerate(times):
  if j%18==0:guard.budget(HERE,10)
  x=pad+j%ncol*(width+pad);y=pad+j//ncol*(rh+pitch+pad)
  c.save();clip(c,x,y,x+width,y+rh);c.translate(x,y)
  c.scale(width/W,rh/H)
  rect(c,-1,-1,W+1,H+1,WHITE)
  lib.frame(c,f,i)
  c.restore()
  label=(labels[i] if labels else str(i))+'   '+str(f)
  U(label,12,x+1,y+rh+10,500,align=0).draw(c,NAVY)
 save(s,HERE/(name+'.png'))
 print(name,'stills',len(times),flush=True)

if __name__=='__main__':
 for arg in sys.argv[1:]:
  if arg=='initial':
   board('keep',[780,798,806,814,822,829,836,842,847,851,855,862],[1])
   board('opening',[859,865,869,872,874,876,878,880,882,885,889,892],[1])
   board('options',[870,874,878,882,886],[0,1,2,3],362,5)
  elif arg.startswith('board'):
   _,name,lib,mode,cols,w,points=arg.split(':')
   board(name,[float(s) for s in points.split(',')],[int(k) for k in mode.split(',')],int(w),int(cols),module=lib)
  else:raise ValueError(arg)

