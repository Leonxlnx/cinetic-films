"""The round avatar writes a real glyph. Miso clears the resulting words."""
from character import *
from headline import slogan,cap,phrase_run,aperture
from clockwork import *
from controls import toolkit
from tennis import ball
from brand import LILAC,FLAME
import breakpoints as bp
import invites as art
from puppetry import clamp
from dataclasses import dataclass,replace

OUT=1379
ARCH_START=1271
ARCH_END=1368
@dataclass(frozen=True)
class Jump:
 start:float=96
 land:float=1264
 scale:float=.812
 back:float=279
 floor:float=737
 height:float=249
 start_speed:float=19.3
 land_speed:float=14.9
 take:float=ARCH_START
 touch:float=ARCH_END

RUN=Jump()

def nose_contact(x,y,z,g,e,r):
 return contact_point(x,y,z,g,e,r)

def logo_pose(t):
 # Match the measured badge. The pose has the same pre-roll and
 # overshoots on both sides of the contact frame.
 g,q=art.badge_pose(t)
 impulse=key(t,(1139,0),(1141.2,1),(1144,0))
 q=replace(q,lid=max(q.lid,eye(t,1143)),boop=impulse,
        tongue=q.tongue-.56*on(t,1126,1139,1141,1157),
        pitch=q.pitch+3.1*bell(t,1132,6)-3.4*flick(t,1139.7,3.8),
        alert=q.alert+.24*flick(t,1137,7),ear=q.ear+.37*flick(t,1142,5),
        head_y=q.head_y+4.4*bell(t,1134,6)-4.5*flick(t,1140,3.4),
        gaze=lerp(q.gaze,.88,smooth(t,1120,1139)),gaze_y=lerp(q.gaze_y,-.16,smooth(t,1143,1165)))
 return g,q

def profile_layout(t):
 q=slogan()
 o=q.one(4)
 x,y=bp.SLOTS[bp.AVATAR].cx,bp.SLOTS[bp.AVATAR].cy
 x=key(t,(1124,x),(1136,x+6),(1143,x-5,-3.6),(1163,o.cx-3),(1173,o.cx))
 y=key(t,(1139,y),(1148,y+12,1.72),(1165,o.cy+1),(1173,o.cy))
 radius=key(t,(1131,265),(1138,266.4),(1145,245,-7.3),(1156,90,-18),
               (1164,25,-2.36),(1173,14))
 return x,y,radius

def badge_figure(x,y,r):
 return art.badge_transform(x,y,r)

def avatar_target(t):
 x,y,r=profile_layout(t)
 ax,ay,az=badge_figure(x,y,r)
 g,q=logo_pose(t)
 return nose_contact(ax,ay,az,g,q,47*530/512)

def punctuation(t):
 begin=bp.badge_ball(t)
 r0=begin[2]
 tx,ty,k=avatar_target(clamp(t,1139,1141.7))
 if t<1139:
  x,y,r=begin
  f=smooth(t,1113,1139)
  x=lerp(x,tx,f)
  y=lerp(y,ty,f)
  return x,y,r,0
 if t<=1141.7:return tx,ty,r0,k
 x1,y1,r1=cap()
 d=u(t,1141.7,1194)
 # As the ball becomes punctuation its x travel comes to rest before
 # the descending stroke. This keeps it clear of the terminal n as it
 # drops vertically onto the same ink baseline.
 x=lerp(tx,x1,d+.96*d*(1-d))
 y=lerp(ty,y1,d)-4*d*(1-d)*146
 if t>1194:
  y-=arc(t,1194,1211,32)+arc(t,1211,1222,10)
 r=lerp(r0,r1,smooth(t,1144,1192))
 bounce=.73*bell(t,1194.85,1.2)+.32*bell(t,1211.7,1.25)+.14*bell(t,1222.55,.8)
 return x,y+.138*r*bounce+step_down(t),r,sat(k*(1-smooth(t,1141.7,1145))+bounce)

def step_down(t,delay=0):
 # Let the tiny last bounce deliver the cue. Neither word starts to
 # move on the first two hits. The launch has its own, lower baseline.
 return key(t-delay,(1222,0),(1229,29,7.3),(1242,116,4.36),(1249,130),(1258,128))

def baseline_lag(g,q):
 # A common wave speed per unit of ink, including the word space.
 # Adjacent letters should never jump to another apparent baseline.
 return 7.7*(q.right-g.cx)/q.w

def o_as_picture(c,t):
 if t>1192:return
 x,y,r=profile_layout(t)
 g,e=logo_pose(t)
 o=slogan().one(4)
 # The final ring uses the true HarfBuzz contour. Its hole and the
 # picture both settle on the same ink center.
 if t<1189:
  k=smooth(t,1156,1171)
  if k>0 and t<=1173:
   dot(c,x,y,r+3.6*k,PEN,k,7.3*k)
  roundness=1-smooth(t,1162,1173)
  # Match the 255.98 unit circular mask of the incoming 512 unit profile,
  # including its subpixel edge, before approaching the exact letter.
  with mask(c,aperture(4,x,y,r*(1-.02/256*roundness),roundness)):
   dot(c,x,y,r+3,LILAC)
   actor(c,*badge_figure(x,y,r),g,e,shadow=False)
   if t>=1174:dot(c,x,y,r+3,CREAM,quick(t,1174,1189))

def claim(c,t,last_counter=False):
 # Four rigid, correctly kerned fragments. Their relative gaps visit
 # the actual imaged counter before the whole line becomes a hurdle.
 if t<1143:return
 q=slogan()
 if 1222<=t<1270:
  for g in q.glyphs:
   with move(c,0,step_down(t,baseline_lag(g,q))),cropped(c,0,q.y-.5,W,q.h+2):
    shape(c,g.path,PEN)
  return
 o=q.one(4)
 x,y,r=profile_layout(t)
 groups=((0,4,1145,1169,-1),(5,10,1148,1172,1),
         (11,16,1154,1179,1),(16,None,1159,1183,1))
 parts=(0.,.28,.6,1.)
 for i,(a,b,ts,te,side)in enumerate(groups):
  if t<=ts:continue
  p=quick(t,ts,te)
  shift=(abs(x-o.cx)+max(0,r-14))
  if side<0:dx=min(0,x-o.cx-max(0,r-14)-8*(1-p))
  else:dx=shift+11*i*(1-p)
  dy=(1-p)*(75+10*i)
  if t>=1330:
   dt=parts[i]*13
   dy+=leave(t,1330+dt,1349+dt)*93
   dx-=28*leave(t,1330+dt,1349+dt)
  if t>1375:continue
  down=step_down(t,(10,7,3,1)[i])
  with move(c,0,down),cropped(c,0,q.y-.5,W,q.h+2):
   if last_counter and a==16 and t>=1330:
    q.show(c,a,21,dx,dy)
    q.show(c,22,b,dx,dy)
    # The second o holds in place. Its counter will expand over the
    # neighboring letters as they pass below the line.
    shape(c,q.one(21).path,PEN,1-quick(t,1346,1351))
   else:q.show(c,a,b,dx,dy)
 if t>=1166:
  with move(c,0,step_down(t,8.5)),cropped(c,0,q.y-.5,W,q.h+2):
   d=leave(t,1332.5,1351.5)
   with move(c,x-o.cx-28*d,y-o.cy+93*d):
    shape(c,o.path,PEN,quick(t,1166,1175))

def rep(t):
 return smooth(t,1103,1124)
def header_pose(c,t):
 q=quick(t,1116,1144)
 if q>=1:return
 with move(c,0,-162*q):
  toolkit(c,68,preview=rep(t),solid=0)
 with move(c,0,211*quick(t,1112,1138)):bp.speedbar(c,t)
def run_x(t,a=RUN):
 if t<a.take:return a.start+(t-a.take)*a.start_speed
 if t>a.touch:
  return key(t,(a.touch,a.land,a.land_speed),(a.touch+17,a.land+124,1.4),(a.touch+29,a.land+136))
 return key(t,(a.take,a.start,a.start_speed),(a.take+24,a.start+366,11.1),
            ((a.take+a.touch)*.5,(a.start+a.land)*.5,8.5),
            (a.touch-21,a.land-285,11.88),(a.touch,a.land,a.land_speed))
def vault(t,a=RUN):
 x=run_x(t,a)
 y=a.floor
 z=a.scale
 dist=(x-a.start)/z
 g=hurdle(a.back,dist,a.height,(a.land-a.start)/z)
 f=u(t,a.take,a.touch)
 e=Acting(
   pitch=key(t,(1231,-3),(1254,-6),(1267,-2.5),(1281,-8.4),(1315,-5.3),(1346,1),
           (1366,-4.5),(1377,-24),(1381,-20)),
   gaze=.84+.15*hz(t,.67),gaze_y=key(t,(1242,.08),(1259,-.17),(1312,-.08),(1350,-.52),(1378,-.52)),
   alert=.54+.28*bell(t,1258,4)+.26*bell(t,1370,4),lid=eye(t,1264),
   tongue=.65+.13*hz(t,1.8)-.56*quick(t,1353,1373),
   tail=.34*hz(t,2.2)+.2*sin(2*tau*f),curl=.50*hz(t,2.2,.36),
   ear=.2+.1*hz(t,1.2)+.36*bell(t,1371,4),bell=.16*hz(t,1.35),
   pant=.28*hz(t,2.03),breeze=.54,smile=.46)
 return x,y,z,g,e
def leap(c,t,draw_ball=True,a=RUN):
 rr(c,0,0,W,H,0,tint(bp.BACKGROUND,CREAM,smooth(t,1111,1162)))
 if t<1189:o_as_picture(c,t)
 claim(c,t)
 if t>1225:
  x,y,z,g,q=vault(t,a)
  actor(c,x,y,z,g,q,Knit(gap=48,seed=t*.083))
 if draw_ball:
  x,y,r,k=punctuation(t)
  v=1-quick(t,1151,1195)
  ball(c,x,y,r,spin=-21+t*.52+5.7*max(0,t-1142),tumble=.02*t,bounce=k,
          seam=v,texture=v,light=.72*v)
 if t<1147:header_pose(c,t)

if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'board'
 if arg=='board':
  s,c=dest(1539,869,PEN)
  for i,t in enumerate((1140,1164,1195,1320)):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):leap(c,t)
 else:
  s,c=dest(W,H,CREAM)
  leap(c,float(arg))
 write_snapshot(s,D/f'proof/leap-{arg}.png')
