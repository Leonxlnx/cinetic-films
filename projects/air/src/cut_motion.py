from trim import Trim,TAKE,trim_cursor,follow,framing,tiled_desktop
from gallery_motion import *
import cut_tracks as line
import film,workspace as app,wheels
from workspace import State
# The project and its four source clips have one shared time base.
START=908
START_CMD=930
TAB=948
EDITOR=968
DROP=1034
FIRST_SCREEN=1053
END_SCREEN=1126
Q_IN=1178
CONNECT=1200
SECOND=1387
CHORD=1498
WHEELS=1529
PRESENT=1800
BOUNDARIES=[START,START_CMD,TAB,EDITOR,1013,DROP,FIRST_SCREEN,END_SCREEN,1137,Q_IN,CONNECT,1230,1262,1294,1321,1355,SECOND,1410,1467,CHORD,WHEELS,1558,1598,1672,1716,1730,1777,1796,PRESENT]
EVENTS=[
 (908,'Pick up the trimmed Azure movie'),(939,'Hold Command'),(961,'Press Tab to switch to Final Cut Pro while dragging'),
 (968,'Continue the drag over the open Take Flight project'),(1034,'Drop Azure after Detail in the Magnetic Timeline'),
 (1110,'Place the playhead at 2 seconds and 5 frames'),(1137,'Mark the range of Amber'),
 (1199,'Press Q'),(1200,'Connect the Amber range to the primary storyline'),(1256,'Skim to the second color'),
 (1321,'Pick up the prepared Pearl range in the browser'),(1387,'Connect Pearl at 3 seconds'),
 (1442,'Skim the three layers together'),(1485,'Select Amber for grading'),(1510,'Hold Command'),(1527,'Press 6'),
 (1529,'Open the Color inspector with Color Wheels 1 selected'),(1575,'Pick up the global saturation slider for Amber'),
 (1650,'Release at 1.85 times saturation'),(1730,'Set the playhead to the first frame'),(1796,'Choose Play Full Screen')]
def transfer(f):
 hit=flow(f,908.,914.,1.4)
 q=flow(f,911.,975.,1.69)
 xx=THUMBS[3][0]+2.-141.*q;yy=THUMBS[3][1]-3.-84.*q
 return xx,yy,hit
def transfer_view(f):
 u=out(f,908.,931.,1.84)
 return View(899.-1.6*u,697.+8.*u,686.-7.*u)
def file_view(paper,f,view,width,height):
 s,c=view.start(width,height)
 if view.w>1000:overlay(c,tiled_desktop(paper,3,True,2),0.,0.,1470.,956.)
 else:
  paper.backdrop(c)
  finder(c,takes.stills(),3,paper.fog,pulse(f,910.,2.15),True)
 x,y,t=transfer(f)
 if f>=912:app.drag_image(c,x,y,3,.8,False,.66+.34*out(f,912.,922.,1.88))
 pointer(c,x,y,23.2,t)
 return pixels(s)
def switch_pose(f):
 ctrl=smooth(f,932.5,939.)
 if f<TAB:
  x,z=deck.layout['command-L']
  k=.83*out(f,929.,936.,2.4)+.17*flow(f,940.,950.,1.4)
  return Pose(lid=101.2,az=-32.7+3.46*k,el=39.8+1.6*k,width=119.-23.*k,
      target=(x-5.7+11.*k,0.,z-5.4-3.*k),roll=-11.2+4.4*k,focal=2.31,
      aperture=47.,focus=.46,light=-.36+.32*k,key='command-L',press=.86*ctrl)
 x,z=deck.layout['tab']
 k=.89*out(f,947.,957.,2.17)+.11*flow(f,960.,970.,1.48)
 tab=smooth(f,955.,961.)*(1.-smooth(f,963.,968.))
 return Pose(lid=101.2,az=8.13+4.*k,el=45.4-2.46*k,width=104.-11.*k,
    target=(x+14.-5.15*k,0.,z+2.-2.4*k),roll=11.2-3.1*k,focal=2.15,
    aperture=41.,focus=1.53,light=-.1+.36*k,key='command-L',press=.86*ctrl,other='tab',depth=.887*tab)
def chord_pose(f):
 if f<Q_IN+29:
  x,z=deck.layout['Q']
  k=out(f,Q_IN-1,1200.,2.24)
  hit=smooth(f,1191.,1198.87)
  return Pose(lid=101.2,az=23.34-6.12*k,el=26.42+3.12*k,width=92.-14.*k,target=(x+8.81*(1.-k),0.,z-1.6),
     roll=2.9+1.66*k,focal=2.6,aperture=53.,focus=.0,light=.26-.38*k,key='Q',press=.846*hit)
 x1,z1=deck.layout['command-L'];x2,z2=deck.layout['^6']
 a=smooth(f,1503.,1510.)
 b=smooth(f,1521.,1527.)
 k=.16*out(f,1497.,1504.,2.31)+.84*flow(f,1510.,1522.,1.78)
 az=20.4-3.52*k;el=33.2+1.31*k
 target=(mix(x1,x2,.42+.14*k),0.,mix(z1,z2,.425+.17*k))
 focus=flow(f,1510.,1521.,1.78)
 dx=target[0]-mix(x1,x2,focus);dz=target[2]-mix(z1,z2,focus)
 depth=cos(radians(el))*(dx*sin(radians(az))+dz*cos(radians(az)))+.5
 return Pose(lid=101.2,az=az,el=el,width=155.-11.*k,
   target=target,roll=-3.6+2.2*k,focal=2.76,
   focus=depth,aperture=118.,light=-.06-.22*k,key='command-L',press=.876*a,other='^6',depth=.887*b)
def front_stage(f):
 k=out(f,FIRST_SCREEN-1.,END_SCREEN+4.,1.83)
 spot=flow(f,1076.,1137.,1.74)
 p=lcd(101.2,.51+.045*spot,.507+.016*spot)
 frame=flow(f,1050.,1117.,1.53)
 return Pose(lid=101.2,az=-20.7+10.75*k,el=12.1-.55*k,width=596.-154.*frame-24.*spot,
  target=curve((6.,87.,-33.),p,frame),roll=-1.87+2.27*k,focal=2.47-.3*frame,
  light=.453+.79*k,power=1.,focus=-5.,aperture=9.-5.*k)
def arrival(f):
 a=flow(f,968.,1030.,1.68)
 x,y,_=transfer(968.)
 x=mix(x,line.where(75.)+2.,a)
 y=mix(y,line.primary()+24.,out(a,.0,.893,1.67))
 return x,y,1.-smooth(f,DROP,DROP+4.)
def amber_pick(f):
 x0,y0=app.source_xy(0,50)
 t=flow(f,1138.,1175.,1.52)
 xx=x0+app.WIDTHS[0]*t*250/300
 yy=y0+22.+2.5*sin(t*pi)
 return xx,yy,smooth(f,1137.,1140.)*(1.-smooth(f,1175.,1178.)),round(50.+250.*t)
def pearl_pick(f):
 x,y=app.source_xy(1,111.)
 y+=17.7
 q=flow(f,1324.,1384.,1.76)
 return mix(x,line.where(180)+1.,q),mix(y,line.primary(1.,1.)-2*line.YSPAN+17.,q)-31.*sin(q*pi),smooth(f,1320.,1324.)*(1.-smooth(f,1387.,1392.))
def drive(f):
 # Each cursor takes the previous shot's physical position, even across a cut.
 s=State()
 if f<DROP:
  x,y,t=arrival(f)
  s.azure=False
  s.play=74.
  s.pointer=x,y,t
  if y>=line.primary()+1.3:
   a=out(f,993.,1031.,1.98)
   fr=max(75.,(x-line.LEFT)/line.ZOOM)
   fr=mix(fr,75.,smooth(f,1010.,1025.))
   s.drag=(3,fr,line.primary(),a)
  else:s.drag_badge=3
 elif f<1137:
  s.selected=3
  s.play=75.
  s.strike=pulse(f,1035.,2.24)
  if f<1057:s.pointer=arrival(f)
  elif f<1111:
   u=flow(f,1057.,1110.,1.66)
   pt=75.+50.*u
   s.pointer=(line.where(pt),line.primary()+24.-71.*sin(u*pi)-14.*u,pulse(f,1110.,2.45))
   s.skim=pt
  else:
   s.play=125.
   x0,y0=app.source_xy(0,50)
   x,y=follow(f,1111.,1137.,(line.where(125),line.primary()+10.),(x0,y0+22.),-83.,1.56)
   s.pointer=x,y,pulse(f,1110.,2.45)
 elif f<CONNECT:
  x,y,h,e=amber_pick(f)
  s.play=125.;s.focus='browser';s.src=0;s.browser_head=e;s.source_frame=e
  s.show_clip=0;s.range_start=50;s.range_end=max(55,e)
  s.pointer=x,y,h
 elif f<1321:
  s.a=out(f,1199.,1214.,2.63)
  s.selected=0;s.stack=1;s.play=125.
  s.strike=pulse(f,1202.,3.2)
  u=flow(f,1211.,1256.,1.67)
  px,py,_,_=amber_pick(1177.)
  end=line.where(180.),line.primary(1.)-line.YSPAN+22.
  x,y=follow(f,1211.,1256.,(px,py),end,-45.,1.67)
  if f>=1243:s.skim=125.+55.*out(f,1243.,1256.,1.84)
  if f>=1256:
   s.play=180.;s.skim=-1.
   x,y=follow(f,1268.,1321.,end,pearl_pick(1321)[:2],17.,1.74)
  s.pointer=x,y,pulse(f,1256.,2.57)
 elif f<SECOND:
  s.a=1.;s.b=smooth(f,1361.,1379.)
  s.src=1;s.stack=1;s.focus='browser';s.play=180.
  x,y,t=pearl_pick(f)
  s.pointer=x,y,t
  if y<line.RULER+4.:
   s.show_clip=1;s.source_frame=111.;s.browser_head=111.
   if f>1325:s.drag_badge=1
  else:
   s.focus='timeline'
   stage=out(f,1364.,1384.,1.54)
   fr=mix((x-line.LEFT)/line.ZOOM,180.,stage)
   clipy=mix(line.RULER+15.,line.primary(1.,1.)-2*line.YSPAN,s.b)
   s.drag=(1,fr,clipy,stage)
 else:
  s.a=s.b=1.;s.play=180.;s.stack=3;s.selected=1
  s.strike=pulse(f,1388.,2.57)
  t=flow(f,1391.,1442.,1.706)
  c=180.+68.*t
  x0,y0,_=pearl_pick(1387.)
  x=mix(x0,line.where(248.),t);y=y0-17.9*sin(pi*t)
  if f<1442:
   s.skim=c
   s.pointer=x,y,1.-smooth(f,1387.,1391.)+pulse(f,1442.,2.37)
  elif f<1485:
   s.play=248.
   x,y=follow(f,1460.,1485.,(x,y0),(line.where(248.),line.primary(1.,1.)-line.YSPAN+21.),3.42,1.81)
   s.pointer=x,y,pulse(f,1442.,2.37)
  elif f<WHEELS:
   s.play=248.;s.selected=0;s.strike=pulse(f,1486.,2.23)
   s.pointer=line.where(248.),line.primary(1.,1.)-line.YSPAN+21.,s.strike
  else:
   s.play=248.;s.selected=0;s.inspector=out(f,WHEELS-1.,1543.,2.67)
   u=.115*flow(f,1579.,1600.,1.71)+.885*flow(f,1600.,1649.,1.62)
   s.gain=mix(1.,film.GAIN,u)
   s.hot=1563.<=f<1666.
   p=wheels.saturation_point(s.gain)
   target=(p[0]-2.,p[1]-2.9)
   x,y=follow(f,1530.,1574.,(line.where(248.),line.primary(1.,1.)-line.YSPAN+21.),target,-43.,1.61)
   hold=smooth(f,1574.,1578.)*(1.-smooth(f,1650.,1654.))
   s.strike=hold
   home=(line.LEFT+1.,line.RULER+13.5)
   if f>=1656:
    x,y=follow(f,1656.,1730.,target,home,73.,1.64)
   if f>=1730:
    s.play=0.;s.selected=-1
    x,y=follow(f,1734.,1796.,home,app.controls(1.),-23.,1.47)
   s.push=pulse(f,1796.,2.52)
   s.pointer=x,y,hold+pulse(f,1730.,2.55)+s.push
 return s
def bounded(x,y,w):
 w=min(w,1470.)
 return View(max(w*.5,min(1470.-w*.5,x)),max(w*9/32,min(955.-w*9/32,y)),w)
def shot(f,s):
 if f<FIRST_SCREEN:
  # Carry the drag through the whole junction. The 75-frame Detail and 300-frame Azure are both legible.
  drift=flow(f,968.,1014.,1.68)
  fit=flow(f,991.,1037.,1.81)
  wait=out(f,1036.,1055.,1.52)
  return bounded(712.-245.*drift-212.*fit+5.*wait,697.-11.*drift+9.*fit,824.+87.*drift-386.*fit+14.*wait)
 if f<1137:
  t=out(f,1125.,1137.,1.65)
  return bounded(407.-33.*t,285.-76.*t,598.-216.*t)
 if f<Q_IN:
  t=out(f,1136.,1178.,1.9)
  return bounded(374.+3.*t,209.+2.*t,382.-8.*t)
 if f<1230:
  q=out(f,1199.,1237.,1.72)
  return bounded(572.+26.*q,709.-26.*q,565.+184.*q)
 if f<1262:
  q=out(f,1229.,1261.,1.94)
  return bounded(735.,502.-43.*q,1470.-22.*q)
 if f<1294:
  t=ramp(f,1262.,1293.)
  return bounded(1019.,309.+3.*t,910.-12.*t)
 if f<1410:
  q=flow(f,1319.,1371.,1.61)
  u=out(f,1354.,1415.,1.93)
  return bounded(363.+269.*q+81.*u,420.+277.*q-5.*u,552.+163.*q+138.*u)
 if f<1467:
  # Include both skimmer and viewer when the third color arrives.
  q=flow(f,1409.,1457.,1.81)
  return bounded(871.+59.*q,424.-31.*q,1197.-96.*q)
 if f<CHORD:
  u=out(f,1466.,1506.,2.06)
  return bounded(716.+7.*u,706.+18.*u,616.-34.*u)
 if f<1558:
  q=out(f,1528.,1560.,2.26)
  return bounded(978.+36.*q,330.-14.*q,985.-62.*q)
 if f<1598:
  t=out(f,1557.,1582.,2.26)
  return bounded(1209.+80.*t,247.-42.*t,486.-124.*t)
 if f<1672:
  u=.105*flow(f,1598.,1640.,1.58)+.895*flow(f,1631.,1674.,1.64)
  return bounded(1153.-250.*u,280.+100.*u,634.+471.*u)
 if f<1716:
  t=flow(f,1671.,1711.,1.92)
  return bounded(903.-169.*t,380.+61.*t,1105.+363.*t)
 if f<1777:
  q=flow(f,1731.,1776.,1.72)
  return bounded(305.+397.*q,696.-206.*q,655.+530.*q)
 q=out(f,1776.,1798.,2.14)
 return bounded(975.+82.*q,480.+18.*q,510.-224.*q)
class Cut(Trim):
 def __init__(self,width=1920,quality=2,context=None):
  super().__init__(width,quality,context)
  self.last_movie=None;self.laptop=None;self.section=None
 def preview(self,state):
  fr=state.frame if state.show_clip<0 else state.source_frame
  key=state.show_clip,int(fr),state.stack,round(state.gain,5)
  if self.last_movie and self.last_movie[0]==key:return self.last_movie[1]
  if not self.wings:
   w=1920 if self.w>1280 else 1152
   self.wings=Wings(w,round(w*9/16),ctx=self.ctx,samples=1)
  if state.show_clip>=0:im=film.output_clip(self.wings,state.show_clip,fr)
  else:im=film.output_frame(self.wings,fr,state.stack,state.gain)
  img=skimage(im);self.last_movie=key,img
  return img
 def desk(self,f,screen=False):
  s=drive(f)
  if not screen:return app.frame(s,shot(f,s),self.w,self.h,self.preview(s))
  width=2000 if self.w>1280 else 1320
  return app.frame(s,View(735.,478.,1470.),width,round(width*.65),self.preview(s))
 def product(self,f):
  p=switch_pose(f) if f<EDITOR else chord_pose(f)
  k=0 if f<EDITOR else 1 if f<Q_IN+30 else 2
  if k!=self.section:
   if k==0:
    self.laptop=file_view(self.open.loadpaper(),START_CMD-1.,View(735.,478.,1470.),1320,858)
   else:self.laptop=self.desk(Q_IN-1. if k==1 else CHORD-1.,True)
   self.section=k
   return self.open.rt.draw(p,self.laptop)
  return self.open.rt.draw(p)
 def sample(self,f):
  if f<START:return super().sample(f)
  if f<START_CMD:
   return file_view(self.open.loadpaper(),f,transfer_view(f),self.w,self.h)
  if f<EDITOR or Q_IN<=f<CONNECT or CHORD<=f<WHEELS:return self.product(f)
  if FIRST_SCREEN<=f<END_SCREEN:return self.open.rt.draw(front_stage(f),self.desk(f,True))
  return self.desk(f)
def proof_sources(chunk=0):
 guard.budget(proj)
 rt=Cut(960,2)
 banks=[
  [908,924,933,939,948,962,968,986,1006,1012,1013,1034,1052,1053,1077,1114,1126,1137,1159,1177,1178,1199,1200,1218],
  [1230,1254,1255,1277,1294,1318,1326,1340,1354,1355,1375,1387,1409,1410,1431,1455,1467,1486,1498,1513,1527,1529,1537,1557],
  [1558,1575,1591,1613,1614,1622,1638,1650,1665,1672,1691,1715,1716,1730,1759,1767,1768,1781,1796,1799]]
 for slot,times in enumerate(banks):
  if chunk and chunk!=slot+1:continue
  imgs=[]
  for j,f in enumerate(times):
   tm=time.perf_counter()
   im=rt.sample(f)
   imgs.append(im)
   print(f,round(time.perf_counter()-tm,3),guard.report(proj) if not j%12 else '',flush=True)
   if f in [987,1045,1114,1159,1199,1218,1277,1375,1455,1527,1614,1650,1796]:save(im,proof/f'editor-{f}.png')
   if len(imgs)==8 or j==len(times)-1:
    assemble(imgs,f'act{slot+1}-{j//8}',536);imgs=[]
if __name__=='__main__':proof_sources(int(sys.argv[1]) if len(sys.argv)>1 else 0)
