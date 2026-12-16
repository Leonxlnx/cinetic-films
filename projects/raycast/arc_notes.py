"""Numeric no-render checks for the native jump and the live baseline."""
from jump import *
from puppetry import EDGE_POINTS
def report(a=RUN):
 q=slogan()
 for t in (1134,1138,1139,1140,1141,1143,1145,1150):
  x,y,r=profile_layout(t)
  g,e=logo_pose(t)
  dn=nose_contact(*badge_figure(x,y,r),g,e,47*530/512)
  bx,by,br,_=punctuation(t)
  print(f'boop {t}   profile {x:.1f} {y:.1f} {r:.1f}   target {dn[0]:.1f} {dn[1]:.1f}   ball {bx:.1f} {by:.1f} {br:.1f}   gap {dn[1]-by:.2f}')
 print('width',q.x,q.right,'ink',q.y,q.y+q.h)
 one=60
 min_y=999
 low_at=None
 first_hit,last_hit=None,None
 leg_positions={}
 previous=None
 slip=0
 worst=None
 min_gap=float('inf')
 for n in range(1230*4,1383*4):
  t=n/4
  x,y,z,g,e=vault(t,a)
  pos={}
  for fore,near,root,foot in g.legs():
   j=joint(root,foot,fore,near)
   foot_x=x+z*foot.x
   if foot.y>-.0002:
    if (fore,near)in leg_positions:
     amount=abs(foot_x-leg_positions[fore,near])
     if amount>slip:
      slip=amount
      worst=(t,fore,near)
    pos[fore,near]=foot_x
   # Compare every point of the planted shape to each moving glyph box.
   if foot_x<q.x-45 or foot_x>q.right+45 or foot.y< -210:continue
   for px,py in EDGE_POINTS:
    dx,dy=rot((px,py),radians(foot.roll))
    u=x+z*(j.ankle[0]+dx)
    v=y+z*(j.ankle[1]+dy)-step_down(t)
    for k in q.glyphs:
     if abs(k.cx-u)>k.w/2+28:continue
     dt=0 if k.index<4 else 2.5 if k.index==4 else .28*13 if k.index<11 else .6*13 if k.index<16 else 13
     m=leave(t,1330+dt,1349+dt)
     if k.y+m*93>q.y+q.h+2:continue
     hh=max(0,abs(k.cx-28*m-u)-k.w/2)
     vv=max(0,k.y+93*m-v,v-min(q.y+q.h+2,k.bottom+93*m))
     if hypot(hh,vv)<min_gap:
      min_gap=hypot(hh,vv)
      low_at=(round(t,1),fore,near,k.index,k.ch,round(u,2),round(v,2))
  leg_positions=pos
  if t in (1240,1260,1271,1300,1320,1340,1350,1360,1368,1371,1374,1377,1378,1379,1380):
   nx,ny,boop=nose_contact(x,y,z,g,e,32)
   print(f'{round(t)} root {x:.1f} target {nx:.1f} {ny:.1f} phase {g.air:.2f} paws '+str([(int(x+z*h.x),int(y+z*h.y))for _,_,r,h in g.legs()]))
 print('stance displacement',slip,worst,'smallest letter/foot margin',min_gap,low_at)
if __name__=='__main__':report()
