"""Stationary geometry study for the common garden."""
from ribbon_run import *

def packed(h,g,top=None):
 b=(h-g*.5)*6/5
 p=(b-g)/2
 w=h*9/16
 x=(W-b-w-g)/2
 y=(H-h)*.5 if top is None else top
 return {STORY:Rect(x,y,w,h),WIDE:Rect(x+w+g,y,b,b/3),
         SQUARE:Rect(x+w+g,y+b/3+g,p,p),AVATAR:Rect(x+w+2*g+p,y+b/3+g,p,p,p*.5)}

def echo(c,n,t):
 if n==0:
  slots=packed(880,42)
  mat=CREAM
  ax,ay=1165,215
  dy=65
 elif n==1:
  slots=packed(977,26)
  mat=linked.bp.BACKGROUND
  ax,ay=1025,178
  dy=103
 elif n==2:
  slots={STORY:rectangle(STORY,62,343),SQUARE:rectangle(SQUARE,450,579),AVATAR:centered(323,323,1234,551,161.5),
         WIDE:rectangle(WIDE,1438,419)}
  mat=linked.bp.BACKGROUND
  ax,ay=960,169
  dy=0
 else:
  slots={STORY:rectangle(STORY,62,358),SQUARE:rectangle(SQUARE,459,595),AVATAR:centered(293,293,1453,309,146.5),
         WIDE:rectangle(WIDE,1093,765)}
  mat=0xdeddf6
  ax,ay=960,169
  dy=0
 rr(c,0,0,W,H,0,mat)
 p=P()
 for q,a in slots.items():
  if q!=AVATAR:p.addRect(R(a.x,a.y,a.w,a.h))
  else:p.addCircle(a.cx,a.cy,a.w/2)
 y=PARK_Y+dy
 k=hero.HERO.field
 with mask(c,p):
  garden.field_base(c,W,H,k,0,t)
  garden.distance(c,W,H,y,k,t,1,cloud_offset=-194,aperture=(0,0,1,1)[n])
  garden.hillside(c,W,H,y,k,1)
  garden.borders(c,W,H,y,k,t,1)
  garden.foreground(c,W,H,y,k,t,1)
  if n==3:garden.birds(c,1458,299,1.3,t,k)
 if n<2:
  art.poster_title(c,hero.HERO,ax,ay)
  art.event_info(c,hero.HERO,ax,ay+96)
 else:hero.launch_type(c,t)
 x,y0,z,g,e=player(t)
 dx=154 if n<2 else 0
 actor(c,x+dx,y0+dy,z,g,e,kind(t),shadow_color=k.trunk)
 bx,by,r,u=follow(t)
 ball(c,bx+dx*.84,by+dy,r,FLAME,-34,.33)
 return slots
if __name__=='__main__':
 t=float(sys.argv[1])if len(sys.argv)>1 else 2130
 s,c=dest(1539,869,PEN)
 for i in range(4):
  with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):echo(c,i,t)
 write_snapshot(s,D/f'proof/windows-{round(t)}.png')
