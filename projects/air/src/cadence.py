"""Two scored edits for the coda and close inspection of the raking highlights."""
from release import *
import render as movie
TURN=2368
CUT_EDGE=2418
OPEN_TITLE=2496
HOLD=2545
def edge_detail(f,direction=0):
 t=smooth(f,2353.,2438.)
 q=ramp(f,2368.,2418.)
 az=139.+28.*t
 el=23.-8.*t
 x=117.+22.*q
 y=.028-.048*t
 if direction==1:az=111.+15.*t;el=13.+21.*t
 if direction==2:az=172.+19.*t;el=68.-9.*t
 return Pose(lid=101.2,az=az,el=el,width=93.+12.*t,
      target=lcd(101.2,x/290.08+.5,y),focal=2.49-.22*t,roll=-27.+18.*q,
      light=-.45+.66*q,rim=.415+1.32*q,focus=-3.,aperture=36.+18.*t)
def ends(stage,f,mode=1):
 if f<TURN:return stage.open.rt.draw(signature(f))
 if mode==2 and f<CUT_EDGE:return stage.open.rt.draw(edge_detail(f))
 if mode==1 and f<2514:
  tex=stage.open.wi.draw(tuple(beat(f)),time=.9,base='E4EDF6',gpu=True)
  tex.build_mipmaps()
  # photo() uses this same texture, so an earlier still is no longer current.
  stage.saved=None
 else:tex=stage.photo(0)
 im=stage.open.rt.draw(poised(f,mode),tex)
 return title(im,f)
class Sample(Release):
 def sample(self,f):return ends(self,f,self.mode)
def test():
 guard.budget(proj)
 rt=Sample(960,2)
 times=[2359,2368,2379,2392,2400,2418,2430,2455,2473,2496,2507,2525,2545,2570,2699]
 for mode in [1,2]:
  rt.mode=mode
  outname=f'cadence-{mode}'
  dest=proof/(outname+'.mp4')
  path=output/(outname+'-video.mp4')
  tt=[(f,Image.fromarray(rt.sample(f)).convert("RGB")) for f in times]
  movie.assemble(tt,proof/(outname+'.jpg'),439,3)
  movie.encode(path,960,1,2325,2700,rt)
  movie.mux(path,dest,2325,2700)
  print(movie.stats(dest))
 tt=[(f,Image.fromarray(rt.open.rt.draw(edge_detail(f,j))).convert('RGB')) for j in [0,1,2] for f in [2368,2380,2393,2402,2417]]
 movie.assemble(tt,proof/'edge-study.jpg',392,5)
if __name__=='__main__':test()
