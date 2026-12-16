from open_air import *
from finder import *
import takes
from quicklook import preview,QLX,QLY,carrier
REVEAL=299
BROWSE=[356,383,411]
def gallery_view(f):
 if f<332:
  q=out(f,298.,337.,3.23)
  return View(488.+247.*q,221.+257.*q,771.+599.*q)
 if f<345:return View(735.,478.,1370.-12*out(f,332.,347.,1.4))
 if f<359:
  q=out(f,344.,358.,2.71)
  return View(669.+6.*q,751.-5.*q,529.-26.*q)
 if f<375:
  q=ramp(f,359.,375.)
  return View(CENTRE,459.,715.-13.*q)
 if f<393:
  q=out(f,374.,392.,2.32)
  return View(670.+12.*q,744.-4.*q,514.-14.*q)
 if f<406:
  q=ramp(f,393.,406.)
  return View(CENTRE+13.*q,459.,682.-77.*q)
 if f<414:
  q=ramp(f,406.,414.)
  return View(790.5+2.*q,758.,243.-4.*q)
 q=out(f,412.,441.,1.74)
 return View(735.,478.,1391.-53.*q)
def gallery_motion(f):
 t1=flow(f,313.,356.,1.66)
 t2=flow(f,364.,383.,1.97)
 t3=flow(f,389.,411.,1.63)
 x=THUMBS[1][0]+8.; y=THUMBS[1][1]+3.
 xx=x-99.*(1-t1)+116*t2+116*t3
 yy=y-499*(1.-t1)+11.*sin(t2*pi)-19.*sin(t3*pi)
 click=sum(pulse(f,j+1,2.1) for j in BROWSE)
 return xx,yy,click
@lru_cache(4)
def tiled_desktop(paper,idx=3,trim=False,detail=2):
 s,c=View(735.,478.,1470.).start(1470*detail,956*detail)
 paper.backdrop(c)
 finder(c,takes.stills(),idx,paper.fog,0.,trim)
 return bgraimage(np.asarray(s.makeImageSnapshot()),True)
@lru_cache(2)
def glass_desktop(paper,detail=2):
 s,c=View(735.,478.,1470.).start(1470*detail,956*detail)
 overlay(c,tiled_desktop(paper,3,False,detail),0.,0.,1470.,956.)
 carrier(c,paper.fog)
 return bgraimage(np.asarray(s.makeImageSnapshot()),True)
def folder_screen(paper,f,view,width,height,ret=False):
 s,c=view.start(width,height)
 idx=sum(float(f)>=t for t in BROWSE)
 x,y,click=gallery_motion(f)
 if ret or (view.w>1080 and click<.003):
  overlay(c,tiled_desktop(paper,idx,False,2 if width>1200 else 1),0.,0.,1470.,956.)
 else:
  paper.backdrop(c)
  finder(c,takes.stills(),idx,paper.fog,click)
 if f>=303:pointer(c,x,y,23.2,click)
 if ret:return s,c
 return pixels(s)
def space(f):
 p=out(f,435.,446.,2.81)
 hit=flow(f,442.,451.,1.87)
 x,z=deck.layout['space']
 return Pose(lid=101.2,az=27.8-6.12*p,el=12.4+3.83*p,width=173.-16.2*p,target=(x+5.9-4.1*p,-.03,z+2.42-2.5*p),
             roll=5.1-1.6*p,focal=2.24,aperture=37.,focus=.46+1.2*p,light=-.34+.42*p,key='space',press=.91*hit)
def movie_view(f):
 k=out(f,453.,509.,2.74)
 return View(734.+6.*k,478.+.4*k,1358.-53.*k)
def quick_motion(c,paper,still,f,progress=0,mode=0):
 t=flow(f,450.,470.,2.44)
 dx=QLX+456.;dy=QLY+41.+506.25*.5
 ox=CENTRE;oy=GY+GH*.5
 c.save()
 c.translate((ox-dx)*(1.-t),(oy-dy)*(1.-t))
 c.translate(dx,dy);z=.742+.258*t;c.scale(z,z);c.translate(-dx,-dy)
 preview(c,still,paper=paper.fog,progress=progress,play=mode==0 and f>=470.,prepared=f>=470.)
 c.restore()
class First:
 def __init__(self,width=1920,quality=2,context=None):
  self.w=width;self.h=round(width*9/16);self.q=quality
  self.open=Open(width,quality,context)
  self.ctx=self.open.ctx;self.spacebg=None
  self.wings=None
 def play(self,index,t,alone=False):
  if not self.wings:
   w=1920 if self.w>1280 else 1152
   self.wings=Wings(w,round(w*9/16),ctx=self.ctx,samples=1)
  frame=takes.image(self.wings,index,t,alone=alone)
  return skimage(frame)
 def sample(self,f):
  if f<299.:return self.open.vfx(f)
  paper=self.open.loadpaper()
  if f<436.:
   return folder_screen(paper,f,gallery_view(f),self.w,self.h)
  if f<454.:
   if self.spacebg is None:
    self.spacebg=folder_screen(paper,433,View(),1500,975)
    return self.open.rt.draw(space(f),self.spacebg)
   return self.open.rt.draw(space(f))
  view=movie_view(f)
  if f>=470.:
   s,c=view.start(self.w,self.h)
   overlay(c,glass_desktop(paper,2 if self.w>1200 else 1),0.,0.,1470.,956.)
  else:s,c=folder_screen(paper,433.,view,self.w,self.h,ret=True)
  tp=max(0.,(f-459.)/60)
  # Cue the opening frame during the player reveal. Finder's poster frame
  # comes later in the source clip and would jump as playback starts.
  movie=self.play(3,tp)
  quick_motion(c,paper,movie,f,tp/7.)
  return pixels(s)
def test():
 guard.budget(proj)
 rt=First(960,2)
 times=[299,306,325,342,345,355,356,374,375,384,392,393,405,406,410,411,432,436,451,454,463,481,496,516]
 imgs=[]
 for j,f in enumerate(times):
  im=rt.sample(f)
  imgs.append(im)
  if f in [299,345,356,383,411,451,516]:save(im,proof/f'key{f}.png')
  if len(imgs)==8 or j==len(times)-1:
   assemble(imgs,f'gallery{j//8}',536);imgs=[]
 print('Pass',guard.report(proj))
if __name__=='__main__':test()
