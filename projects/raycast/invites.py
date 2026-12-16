"""Sunday Fetch art-directed output layouts and reusable components."""
from garden import *
from character import *
from tennis import ball
from typeplay import word,layout,baseline
from brand import Mark
from dataclasses import dataclass,replace

@dataclass(frozen=True)
class Page:
 id:str
 width:int
 height:int
 profile:str
 field:Field
 family:int
 y:float
 z:float
 back:float
 pose:str
 # Locked campaign title and supporting detail as authored.
 title:float
 info:float
 title_size:float
 info_size:float
 motion:float=.0

# Small spellings match the Wefto breakpoint bar.
AVATAR=Page('Profile',240,240,'profile',PLUM,0,.92,1,300,'boop',0,0,0,0)
STORY=Page('Story',540,960,'portrait',RIVER,1,.661,.618,300,'leap',.143,.902,86,32,.317)
SQUARE=Page('Post',960,960,'square',SUNNY,1,.665,.971,406,'trot',.137,.849,86,38,.037)
WIDE=Page('Banner',1584,528,'wide',LAWN,1,.763,.908,369+744/.986,'stand',.180,.901,64,31)
FORMS=(AVATAR,STORY,SQUARE,WIDE)

def description(w):
 # Width ranges for the authored layouts.
 return AVATAR if w<390 else STORY if w<780 else SQUARE if w<1260 else WIDE

def title_points(q,cx=None,y=None,diameter=None,gap=0.0):
 w,h=q.width,q.height
 z=q.title_size
 x=w/2 if cx is None else cx
 y=q.title*h if y is None else y
 p=word('Sunday',z,541,-.046)
 f=word('Fetch',z,541,-.046)
 r=z*.102 if diameter is None else diameter*.5
 distance=z*.286+gap
 use=q.pose=='stand'
 side=(r*2+z*.088)*use
 x1,x2,base=layout(x,y,distance,p,f,side)
 ax,ay,bx,by=x1-p.w/2,base,x2+f.w/2,base
 if q.profile=='portrait':
  ax,ay=x,baseline(y,p)
  bx,by=x,baseline(.772*h,f)
 return p,f,(ax,ay,z),(bx,by,z),(x2+f.w+side-r,base-r*.84,r)
def poster_title(c,q,cx=None,y=None,diameter=None,gap=0.0,spin=0,ball_tint=FLAME,align=True):
 p,f,a,b,(bx,by,r)=title_points(q,cx,y,diameter,gap)
 p.draw(c,*a[:2],.5,PEN)
 f.draw(c,*b[:2],.5,PEN)
 if q.pose=='stand':
  ball(c,bx,by,r,ball_tint,spin=-21+spin,texture=0,light=.11,seam=min(1.,r/14))
 return bx,by,r

def event_info(c,q,x=None,y=None,z=None,glue=1):
 a=q.info_size if z is None else z
 l=word('North Park',a,525,-.025)
 r=word('10 am',a,525,-.025)
 x1,x2,b=layout(q.width*.5 if x is None else x,q.height*q.info if y is None else y,a*glue,l,r)
 l.draw(c,x1,b,1)
 r.draw(c,x2,b,0)
 dot(c,.5*(x1+x2),b-a*.30,a*.067,PEN)
def sky(c,q,t,level=1):
 w,h=q.width,q.height
 base=q.y*h
 field_base(c,w,h,q.field,0,t)
 distance(c,w,h,base,q.field,t,q.family)
 hillside(c,w,h,base,q.field,q.family)
 borders(c,w,h,base,q.field,t,q.family)
def badge_pose(t):
 g=rest(302)
 e=Acting(gaze=.95,gaze_y=-.63,alert=.5+.24*hz(t,.72),
       pitch=-24+2.6*hz(t,.77),tongue=.7+.11*hz(t,1.42),pant=.18*hz(t,2.1),
       ear=.08*hz(t,1.74),lid=eye(t%169,102),head_y=1.5*hz(t,1.03))
 return g,e
def badge_transform(x,y,r):
 zoom=r/256
 z=1.69
 x0=-78-z*(46+302);y0=105+z*286
 return x+x0*zoom,y+y0*zoom,z*zoom
def portrait(c,x,y,side,t=0,k=FLAME,clip_round=True,bg=LILAC,q0=None):
 s=side/512
 with move(c,x,y,s):
  circle_path=P().addCircle(0,0,255.98)
  box=P().addRect(R(-256,-256,512,512))
  with mask(c,circle_path if clip_round else box):
   rr(c,-257,-257,514,514,0,bg)
   g,q=badge_pose(t)
   actor(c,*badge_transform(0,0,256),g,q0 or q,shadow=False)
   ball(c,125,-128+10*hz(t,.76,.1),47,k,spin=-21+t*.52,tumble=.02*t)
def outfit(q,t=0,phase=None):
 # A running animation, an authored jump pose and a long portrait all share
 # exactly the same head, stripe interval, rig and named palette.
 if phase is None:phase=q.motion
 z=q.z
 if q.pose=='stand':
  g=rest(q.back,breath=.56*hz(t,1.08),lean=1.5*hz(t,.76),lift=6*(1+hz(t,.66)))
  e=Acting(pitch=-6+2.4*hz(t,.46),gaze_y=-.35,alert=.41)
 elif q.pose=='trot':
  g=race(q.back,phase,False)
  e=Acting(pitch=-10,gaze_y=-.53,alert=.55)
 else:
  h=q.height*.08/q.z
  g=flight(q.back,phase,h)
  e=Acting(pitch=-5.4,gaze_y=-.47,alert=.62)
 return g,replace(e,lid=eye(t%173,99),tongue=.68+.13*hz(t,1.83),tail=.22+.48*hz(t,2.56),curl=.48*hz(t,2.56,-.1),
                pant=.21*hz(t,2.2),ear=.13*hz(t,1.33),bell=.14*hz(t,1.51))
def position(q,g):
 return q.width*.498-(.5*q.back+16)*q.z,q.height*q.y,q.z
def picture(c,q,t=0,cloth=Knit(gap=48),toy=FLAME,phase=None,letters=True,canine=True,orb=True):
 if q.id=='Profile':
  portrait(c,q.width*.5,q.width*.5,q.width,t,toy)
  return
 w,h=q.width,q.height;p=q.field
 with cropped(c,0,0,w,h):
  sky(c,q,t)
  if letters:
   poster_title(c,q,spin=t*1.6,ball_tint=toy)
   event_info(c,q)
  if canine:
   g,e=outfit(q,t,phase)
   x,y,z=position(q,g)
   actor(c,x,y,z,g,e,cloth,shadow_color=p.trunk)
   if orb and q.pose!='stand':
    xx,yy=nose(g,e)
    d=q.z
    bx=x+(xx+7)*z;by=y+(yy-98)*z-d*8*hz(t,.94)
    ball(c,bx,by,38*z,toy,spin=t*1.43,tumble=.02*t)
  foreground(c,w,h,h*q.y,p,t,q.family)
def set_image(c,q,x,y,w,t=0,rounding=0,**kw):
 s=w/q.width
 with move(c,x,y,s):
  with cropped(c,0,0,q.width,q.height,rounding/s):
   picture(c,q,t,**kw)
def study():
 s,c=dest(1640,1255,0xf6f6f7)
 set_image(c,SQUARE,20,20,468)
 set_image(c,STORY,510,20,264)
 set_image(c,replace(STORY,field=PLUM),795,20,264)
 set_image(c,replace(SQUARE,field=LAWN),1080,20,468)
 set_image(c,WIDE,18,534,1074)
 set_image(c,replace(WIDE,field=RIVER,family=1),18,905,1014)
 portrait(c,1348,777,388)
 set_image(c,replace(WIDE,field=FROST,family=1),1060,1013,553)
 write_snapshot(s,D/'proof/campaign.png')
if __name__=='__main__':study()
