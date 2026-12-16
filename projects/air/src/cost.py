from gallery_motion import *
import importlib,types
import psutil
def job():
 guard.budget(proj)
 p=Paper(np.array(Image.open(assets/'paper.png')))
 t=takes.stills()
 info=psutil.Process()
 def timed(name,fn,n):
  start=time.perf_counter();cpu=time.process_time()
  for i in range(n):a=fn()
  print(name,'wall ms',round((time.perf_counter()-start)*1000/n,1),'CPU',round((time.process_time()-cpu)*1000/n,1),flush=True)
  return a
 def run(w):
  h=round(w*9/16)
  def spot():
   s,c=search_view(193).start(w,h)
   field(193,c,p)
   return pixels(s)
  def folder():return folder_screen(p,331,gallery_view(331),w,h)
  def movie():
   s,c=folder_screen(p,433.,movie_view(490.),w,h,ret=True)
   quick_motion(c,p,t[3],500.,.18)
   return pixels(s)
  s,c=View().start(w,h)
  l=2
  timed(f'BG {w}',lambda:p.backdrop(c),l)
  timed(f'Export {w}',lambda:pixels(s),l)
  for fn in (spot,folder,movie):timed(fn.__name__+str(w),fn,l)
  return movie
 for width in [960,1920]:
  run(width)
 print('Without shadows')
 for module in ['glass','quicklook','finder']:
  importlib.import_module(module).shadow=lambda *a,**k:None
 fn=run(1920)
 print('Image only')
 for module in ['glass','quicklook','finder']:
  mod=importlib.import_module(module);mod.rounded=lambda *a,**k:None;mod.text=lambda *a,**k:None;mod.icon=lambda *a,**k:None
 timed('imageOnly',fn,2)
if __name__=='__main__':job()
