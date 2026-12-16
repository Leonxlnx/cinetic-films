from gallery_motion import *
import cProfile,pstats,io
import psutil
def run():
 p=Paper(np.array(Image.open(assets/'paper.png')))
 t=takes.stills()
 w=960;h=540
 def spot():
  s,c=search_view(193).start(w,h)
  field(193,c,p)
  return pixels(s)
 def gallery():
  return folder_screen(p,331,gallery_view(331),w,h)
 glt=None
 def info():
  proc=psutil.Process()
  print(proc.num_threads(),proc.cpu_times(),flush=True)
 for trial in range(2):
  if trial:glt=Product(960,2);glt.draw(Pose())
  info()
  for task in (spot,gallery):
   pr=cProfile.Profile();pr.enable()
   start=time.monotonic()
   for _ in range(2):a=task()
   print('Trial',trial,task.__name__,(time.monotonic()-start)/2.,flush=True)
   pr.disable();s=io.StringIO();pstats.Stats(pr,stream=s).sort_stats('tottime').print_stats(9)
   print(s.getvalue(),flush=True); info()
if __name__=='__main__':run()
