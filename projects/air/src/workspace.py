from cut_tools import *
import cut_tracks as line
import wheels,film
import wave
SCREEN=1470.
SIDE=182.;BROWSER=568.
BROWSER_X=SIDE+17.
WIDTHS=[335.,279.,218.,335.]
BROWSER_Y=[143.,233.,323.,413.]
ORDER=[0,3,2,1]
ORDER0=[0,2,1]
CLIP_H=46.82
def row(i,azure=True):
 return BROWSER_Y[(ORDER if azure else ORDER0).index(i)]
def source_xy(index,where):
 return BROWSER_X+WIDTHS[index]*where/film.LENGTH[index],row(index)
def screen_box(inspector):
 edge=SCREEN-(SCREEN-wheels.IX)*inspector
 h=min(413.41,(edge-BROWSER-23.)*9./16.)
 w=16*h/9.
 return (BROWSER+edge-w)*.5,297.-h*.5+14.,w,h
def controls(inspector):
 edge=SCREEN-(SCREEN-wheels.IX)*inspector
 return edge-22.9,534.72
@dataclass
class State:
 azure:bool=True
 src:int=-1
 source_frame:float=0.
 range_start:int=-1
 range_end:int=-1
 focus:str='timeline'
 stack:int=0
 gain:float=1.
 a:float=0.
 b:float=0.
 play:float=74.
 skim:float=-1.
 hover:int=-1
 selected:int=-1
 drag:tuple|None=None
 pointer:tuple=(735.,480.,0.)
 strike:float=0.
 inspector:float=0.
 push:float=0.
 hot:bool=False
 drag_badge:int=-1
 browser_head:float=-1.
 shutter:float=0.
 show_clip:int=-1
 playback:bool=False
 @property
 def frame(self):
  return self.skim if self.skim>=0. else self.play
def macos(c):
 rounded(c,0.,0.,SCREEN,34.,0.,'111113')
 colortint(c,apple(),17.8,7.37,12.81,15.78,'F5F5F5',.98)
 xx=46.71
 for j,label in enumerate(['Final Cut Pro','File','Edit','Trim','Mark','Clip','Modify','View','Window','Help']):
  ww=text(c,label,xx,21.,13.14,'F2F2F3',1 if j==0 else 0)
  xx+=ww+23.41
 xx=1197.
 rounded(c,xx,11.,21.,10.,2.55,'D3D3D4',1.,.98)
 rounded(c,xx+22.,14.,1.16,4.,1.,'D3D3D4')
 rounded(c,xx+1.5,12.5,16.,7.,1.26,'E8E8E8')
 xx+=48.
 for r in [4.1,7.54,10.9]:
  c.drawArc(rect(xx-r,21.-r,r*2,r*2),219.,102.,False,paint('EDEDED',.93,2.24))
 tool(c,'search',xx+30.,16.,15.)
 for j in [0,1]:
  yy=10.72+6.47*j
  rounded(c,xx+53.3,yy,13.,4.46,2.23,'FFFFFF',1.,.85)
  c.drawCircle(xx+56.31+7.13*j,yy+2.17,1.55,paint('FFFFFF'))
 text(c,'9:41 AM',SCREEN-19.,21.17,13.07,'F9F9F9',0,1.)
def toolbar(c,s):
 fill(c,0.,34.,SCREEN,41.,0.,['3C3C3C','393939'])
 rule(c,0.,74.8,SCREEN,74.8,.85,'101010')
 for j,col in enumerate(['E35E52','DDB34C','55AC53']):
  c.drawCircle(20.8+j*21.37,54.76,6.39,paint(col))
 for j,key in enumerate(['new','import','lock','status']):
  tx=80.+j*46.66
  bevel(c,tx,42.57,39.1,23.53,3.6)
  tool(c,key,tx+19.57,54.33,15.74,'E0E0E0',1.,1.74)
 for j,key in enumerate(['browser','timeline','inspector','exchange']):
  tx=1275.+j*43.45+(9.5 if j==3 else 0.)
  on=j<2 or j==2 and s.inspector>.3
  bevel(c,tx,42.57,39.42,23.53,3.56,on)
  tool(c,key,tx+19.72,54.46,15.28,ACCENT if on else 'E4E4E4',1.,1.56)
def library(c,s):
 rounded(c,0.,75.,BROWSER,477.,0.,'202020')
 rule(c,0.,106.76,BROWSER,106.76,1.04,'171719')
 rule(c,SIDE,107.,SIDE,552.,1.46,'0B0B0C')
 for j,key in enumerate(['library','photos','titles']):tool(c,key,27.+j*44.,90.61,18.3,ACCENT if not j else 'C0C0C2',1.,1.61)
 for i,(name,kind,indent) in enumerate([('Motion','events',0),('Smart Collections','folder',1),('Morpho','event',1),('Color','event',1),('Motion tests','event',1),('Studio','event',1)]):
  cy=120.12+i*24.3
  selected=i==2
  if selected:rounded(c,0.,cy-11.72,SIDE-.58,23.44,0.,'3A4683')
  ink='F7F9FF' if selected else 'C3C3C3'
  base=14.+indent*8.15
  tool(c,'down' if i==0 else 'triangle',base,cy,14.,ink,.92 if selected else .67)
  tool(c,kind,base+17.48,cy,15.2,ink,.81)
  text(c,name,base+31.8,cy+4.49,12.78,ink)
 text(c,'All Clips',SIDE+23.48,95.3,12.26,'D0D0D2')
 tool(c,'below',SIDE+77.65,90.23,11.63,'AEAEAF',1.,2.47)
 for j,key in enumerate(['list','film','search']):tool(c,key,BROWSER-89.3+j*32.94,90.53,15.5,LIGHT)
 tool(c,'down',BROWSER_X-4.,122.4,13.35,'A3A3A6')
 text(c,'Clips ('+str(4 if s.azure else 3)+')',BROWSER_X+7.,126.64,12.49,'D1D1D2',1)
 for i in ORDER if s.azure else ORDER0:
  xx=BROWSER_X;yy=row(i,s.azure);w=WIDTHS[i]
  selected=s.src==i
  rounded(c,xx,yy+1.12,w,CLIP_H,2.74,'101010')
  line.filmstrip(c,i,xx,yy,w,CLIP_H,0.,film.LENGTH[i],rad=2.81,phase=.199 if i<=1 else .466)
  if i==2 or i==3 or s.stack & (1<<i):
   u0=film.MARK_IN[i]/film.LENGTH[i]
   u1=film.MARK_OUT[i]/film.LENGTH[i]
   rounded(c,xx+w*u0,yy+CLIP_H-2.67,w*(u1-u0),2.42,.8,'DF7516',.941)
  if selected:
   start=s.range_start if s.range_start>=0 else film.MARK_IN[i]
   end=s.range_end if s.range_end>=0 else film.MARK_OUT[i]
   a=xx+w*start/film.LENGTH[i];b=xx+w*end/film.LENGTH[i]
   col=YELLOW if s.focus=='browser' else 'ABAAAA'
   if a>xx:rounded(c,xx,yy,a-xx,CLIP_H,1.1,'000000',.23)
   rounded(c,a-.42,yy-.68,b-a+.84,CLIP_H+1.36,2.31,col,1.,1.89)
   for j,v in enumerate([a-.98,b-5.31]):
    rounded(c,v,yy-.81,6.26,CLIP_H+1.62,1.92,col)
    rule(c,v+3.16,yy+17.,v+3.16,yy+29.89,.91,'635317')
   if s.browser_head>=0:
    x1=xx+min(1.,s.browser_head/film.LENGTH[i])*w
    rule(c,x1+.44,yy-2.11,x1+.44,yy+CLIP_H+1.61,2.56,'000000',.36)
    rule(c,x1,yy-2.08,x1,yy+CLIP_H+1.66,1.19,'F3F4F6')
  text(c,film.NAMES[i],xx+4.,yy+CLIP_H+18.74,12.58,'D8D8D8' if selected else 'A6A6A6')
 rule(c,SIDE,521.,BROWSER,521.,.85,'343434')
 qty='4 clips' if s.azure else '3 clips'
 if s.src>=0:qty='1 of '+qty+' selected'
 text(c,qty,(SIDE+BROWSER)*.5,541.3,11.81,'888889',0,.5)
 if s.focus=='browser':rule(c,0.,107.,BROWSER,107.,.8,'5A58EE',.72)
def viewer(c,state,film_image):
 edge=SCREEN-(SCREEN-wheels.IX)*state.inspector
 rounded(c,BROWSER,75.,edge-BROWSER,477.,0.,'151515')
 rule(c,BROWSER,75.,BROWSER,552.,1.43,'0C0C0C')
 rounded(c,BROWSER,75.,edge-BROWSER,31.76,0.,'222222')
 rounded(c,BROWSER,518.67,edge-BROWSER,33.33,0.,'222222')
 x,y,w,h=screen_box(state.inspector)
 if film_image is not None:overlay(c,film_image,x,y,w,h)
 center=(edge+BROWSER)*.5
 title=film.NAMES[state.show_clip] if state.show_clip>=0 else 'Take Flight'
 text(c,'1080p HD 60p',BROWSER+14.76,95.43,11.45,'A0A0A3')
 text(c,title,center,95.51,12.57,'C2C2C3',1,.5)
 tool(c,'below',center+.5*measure(title,12.57,1)+12.,91.,11.1,'B8B8B9',1.,2.4)
 text(c,str(round(100*w/1920))+'%',edge-100.,95.6,12.2,'BCBCBD',0,.5)
 tool(c,'below',edge-77.,91.,11.2,'BCBCBD',1.,2.6)
 text(c,'View',edge-43.44,95.67,12.2,'BCBCBD',0,.5)
 tool(c,'below',edge-16.,91.,11.2,'BCBCBD',1.,2.6)
 for j,key in enumerate(['view','magic','timing']):
  uu=BROWSER+18.83+j*47.7
  tool(c,key,uu,534.72,16.57,'A6A6A9',1.,1.44)
  tool(c,'below',uu+16.23,534.72,10.53,'B0B0B1',1.,2.47)
 playframe=state.source_frame if state.show_clip>=0 else state.frame
 time_label(c,playframe,center,540.92,16.76,'B2B2B4')
 if state.playback:icon(c,'pause',center-70.,534.72,6.31,'DDDDDF')
 else:icon(c,'play',center-70.,534.72,6.38,'DDDDDF')
 for j in range(2):
  rounded(c,center+64.+j*4.1,525.92,2.65,18.,.38,'363638')
  if state.playback:rounded(c,center+64.+j*4.1,535.86+j*1.65,2.65,7.67-j*1.65,.38,'54B655')
 cx,cy=controls(state.inspector)
 if state.push:rounded(c,cx-13.,cy-11.,26.,22.,3.72,'FFFFFF',.141*state.push)
 tool(c,'fullscreen',cx,cy,16.27,'DBDBDC',1.,1.61)
 if state.inspector:
  c.save();c.translate((SCREEN-wheels.IX)*(1.-state.inspector),0.)
  wheels.paint_wheels(c,state.gain,state.strike,state.hot)
  c.restore()
def plus(c,x,y):
 shadow(c,x-8.,y-8.,16.,16.,8.,1.23,1.98,.25,'10131C')
 c.drawCircle(x,y,8.05,paint('42B948'));c.drawCircle(x,y,7.72,paint('FFFFFF',.86,.97))
 rule(c,x,y-3.98,x,y+3.98,1.37,'FFFFFF')
 rule(c,x-3.98,y,x+3.98,y,1.37,'FFFFFF')
def drag_image(c,x,y,index=3,opacity=.708,badge=True,arc=1.):
 im=film.stills()[index]
 x+=22.;y+=17.
 c.save();c.translate(x,y);c.scale(arc,arc);c.translate(-x,-y)
 sw=63.4;sh=sw*9./16.
 shadow(c,x,y,sw,sh,4.7,2.37,4.2,.27)
 c.save();c.clipRRect(rr(x,y,sw,sh,3.13),doAntiAlias=True)
 overlay(c,im,x,y,sw,sh,opacity);c.restore()
 rounded(c,x+.59,y+.59,sw-1.18,sh-1.18,3.,'FFFFFF',opacity,.98)
 c.restore()
 if badge:plus(c,x-5.1,y+1.95)
def draw(c,state,image,mouse=True):
 macos(c)
 toolbar(c,state)
 library(c,state)
 viewer(c,state,image)
 line.timeline(c,state)
 if mouse:
  x,y,t=state.pointer
  if state.drag_badge>=0:drag_image(c,x,y,state.drag_badge,.87,True)
  pointer(c,x,y,23.2,t)
def frame(state,view=None,width=1280,height=720,image=None):
 if view is None:view=View(735.,470.,1470.)
 s,c=view.start(width,height,'202020')
 if image is None:image=film.stills()[3]
 draw(c,state,image)
 return pixels(s)
def test():
 guard.budget(proj)
 state=State(src=1,selected=0,a=1.,b=1.,stack=3,play=241.,pointer=(808.,792.,0.))
 save(frame(state),proof/'cut-full.png')
 st=replace(state,inspector=1.,gain=1.77,hot=True,pointer=(*wheels.saturation_point(1.77),1.))
 save(frame(st),proof/'cut-panel.png')
 save(frame(state,View(601.,752.,680.)),proof/'cut-timeline.png')
 save(frame(state,View(329.,294.,648.)),proof/'cut-clips.png')
if __name__=='__main__':test()
