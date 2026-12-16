"""Windward | loop, pin, image and launch-map preflight. This check creates only contact sheets."""
from flight import *
from current import linepoint,line_strength
import design,inspect_master,export
import audit_rig
import json
from down import feather_paint
sys.path.insert(0,str(export.D.parents[1]/'cinetic-studio/scripts'))
import review
def landmarks():
 coords=[]
 u=move(146,137,156,1.41)
 coords.append((146,*RIG(mix(-137,3,u),mix(-615,-21,u))))
 coords.append((361,*SAIL[0].point(361,RIG)[:2]))
 coords.append((650,*TERN[1].point(650,CLOTH)[:2]))
 coords.append((786,351,335))
 coords.append((943,972,562))
 coords.append((1126,1287.58,539.52))
 coords.append((1286,*charge(1286)[:2]))
 coords.append((1315,*charge(1315)[:2]))
 coords.append((1424,960,linepoint(960,1424)-46))
 f=1675;w=line_strength(f)
 lock=move(f,1641,1693,1.61)
 st=Pose(1020,686-62*ease(f,1554,1614)*(1-lock),.96,-5)
 p=Pose.interpolate(st,ship(f,w),lock)
 x,_=p(3,-22)
 coords.append((1675,x,solve('shoal',x,f,w)))
 zoom=Pose.pinned(*contact(1774),target=(842,885),s=2.52,rot=-5.4)
 x,y=zoom(*contact(1800))
 coords.append((1800,x,y-212))
 coords.append((1886,1223,1014))
 coords.append((2174,*DETAIL(*gauze_anchor(2174))))
 import tips
 coords.append((2413,*tips.quills(2413)[0,0]))
 w,ball,bx,by,bw,x=pureword()
 home=logo_pose(2571)(1,-4);dest=(x+bx,540+by)
 pos=curve(home,(mix(home[0],dest[0],.46),438),dest,phase(2588,2571,LOCK))
 coords.append((2588,*pos))
 return [[int(f),round(float(x)),round(float(y))] for f,x,y in coords]
def check_curve():
 # Measure the signed orientation of triangles with ink, spotting folded sheets.
 # Sign is expected to change in the slim spinning ribbons, which are ruled in reverse.
 from collections import defaultdict
 report=defaultdict(list)
 mat={k:(lambda f,name=k:water_mesh(name,f)) for k in ('left','right','front','shoal')}
 mat.update(main=lambda f:sail_mesh('main',f),jib=lambda f:sail_mesh('jib',f),
            stem=lambda f:jet_mesh(f),stern=lambda f:jet_mesh(f,False))
 for f in [725,745,766,787,811,857,943]+list(range(START,START+240,5)):
  for k,fn in mat.items():
   q=fn(f)
   # Cross product of each projected cell over its rest area.
   def area(ix):
    a=q[:-1,1:,ix:ix+2]-q[:-1,:-1,ix:ix+2]
    b=q[1:,:-1,ix:ix+2]-q[:-1,:-1,ix:ix+2]
    return a[...,0]*b[...,1]-b[...,0]*a[...,1]
   stretch=area(0)/area(2)
   u=q[:-1,:-1,2];v=q[:-1,:-1,3]
   src=source(k)
   i=np.clip(np.int32((u-src.x)*src.den),0,src.w-1)
   j=np.clip(np.int32((v-src.y)*src.den),0,src.h-1)
   live=stretch[src.data[j,i,3]>72]
   report[k].append((float(live.min()),float(live.max()),f,float(np.mean(live<0))))
 for k,rows in report.items():
  a=min(rows)
  print(k,'min %.3f, max %.3f, most compressed frame %d, inversion %.2f%%'%(a[0],max(r[1] for r in rows),a[2],100*a[3]))
def plan():
 rows=landmarks()
 print('Reviewed native contact points',rows)
 for f,x,y in rows:assert 0<=f<2700 and 0<=x<1920 and 0<=y<1080
 code=review.edit_plan(D/'edit.json',2700,60,launch=True)
 print('Map result',list(code)[:8] if type(code)==dict else len(code),flush=True)
def check():
 assert_budget()
 if '--bake' in sys.argv or not location('wind_sky').exists():bake('wind_sky')
 plan();check_curve()
 audit_rig.stillmark()
 # The water and sun effects have a shared phase at the first and closing points of the cycle.
 for f in [START-1,START]:
  images=[]
  for g in [f,f+240]:
   im=Frame(672);broad(im,g)
   images.append(im.pix)
  delta=cv.absdiff(*images)
  print('Loop period at',f,'mean and 99th',float(np.mean(delta)),float(np.quantile(delta,.99)),flush=True)
 design.sheet('runwater',[1744,1776,1811,1827,1886,1912,1931,1957,1978,1995,2008,2020,2036,2056,2067,2084,2091,2104,2185,2440],448,4,[1776,1978,2008,2036,2056,2104])
if __name__=='__main__':check()
