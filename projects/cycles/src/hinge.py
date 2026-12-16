"""The counters of o, p and e are actual openings for Pilot, Circa and Daymark respectively."""
from product import *
import intercom
import illumination as rig
OPEN=intercom.REOPEN
FIRST=intercom.TRIO_LINE
SLOTS=((826.46,635.4),(974.,635.4),(1115.,604.))
NEST=(45.,45.,30.)
PANEL=1.535
HINGE_Y=573.
SEAM_Y=635.4
COUNTER_STEP=SEAM_Y-SLOTS[2][1]
NIGHT=0xFF0D0E17
CUT=0xFF313876
DARK=0xFF101325
MARKS=(0xFFADB6FF,0xFF97DEC4,0xFFFFBD98)
LOFT=title('So support',151.,X,240.)
VOICE_HEIGHT=149.
ROWS=(408.,557.,706.)
COLUMN=533.
FOLDED=0xFF242858
TOP_JOIN=2087.
BOTTOM_JOIN=2089.

def distance(f):
 u=ease(f,2039.,2075.)
 return mix(1.,PANEL,u),mix(SEAM_Y,HINGE_Y,u)
def prior(d,f):
 p=ease(f,2038.,2079.)
 z,y=distance(f)
 if f==2080. and rig.ACTIVE:rig.surface(d,intercom.face,rig.HINGE,(1.,))
 else:intercom.depth(d,f)
 with d.pose(s=mix(1.,.876,p),pivot=(X,408.),y=-148.*p):
  d.text(FIRST,WHITE)
 with d.pose(X-X*z,y-SEAM_Y*z,z):
  d.text(OPEN,WHITE)
def velvet(d,tint):
 d.field(NIGHT)
 d.field(radial(X,651.,1270.,(0.,color(0xFF242A4F,0xFF181B30,tint)),(.48,DARK),(1.,NIGHT)))
def depth(d,f):
 tint=smooth(f,2100.,2156.)
 if tint<.999:lightplate(d,velvet,(0.,))
 lightplate(d,velvet,(1.,),1. if tint>=.999 else tint)
def ridge(x):
 # Keep the seam on the optical middle of each of the three returning marks.
 return HINGE_Y-COUNTER_STEP*PANEL*smooth(x,X+(1040.-X)*PANEL,X+(1050.-X)*PANEL)
def fold_clip(side):
 l=X+(1040.-X)*PANEL
 r=X+(1050.-X)*PANEL
 a=HINGE_Y;b=HINGE_Y-COUNTER_STEP*PANEL
 y=HINGE_Y+side*1460.
 return poly([(-1810.,a),(l,a),(r,b),(3710.,b),(3710.,y),(-1810.,y)])
def fold_state(f,side):
 start=TOP_JOIN if side<0 else BOTTOM_JOIN
 u=ease(f,start,start+41.)
 return u,HINGE_Y+side*(784.*u),sin(.46*pi*u)
def falloff(d,side):
 # Constant 1-D light along the real material normal.
 d.field(grad((0.,0.),(0.,side*384.),(0.,alpha(CUT,.6)),(.27,alpha(CUT,.22)),(1.,alpha(CUT,0.))))
def plane(d,f,side):
 u,seam,sa=fold_state(f,side)
 if u>.955:return
 ca=cos(.46*pi*u)
 g=sin(pi*u)
 with d.pose(X,seam):
  # Perspective differs above and below the counters. Both leaves contact the same lower-case bowl.
  d.cv.concat(sk.Matrix.MakeAll(1.,0.,0.,0.,ca,0.,0.,side*sa/2330.,1.))
  with d.pose(-X,-HINGE_Y):
   with d.cut(fold_clip(side)):
    prior(d,2080.)
    # Compress light into the lip, then let the outer faces fall away from the aperture.
    if u>.001:
     d.field(FOLDED,.54*sa)
     extent=mix(86.,362.,u)
     h=HINGE_Y+side*extent
     if rig.ACTIVE:
      img=rig.prepare(falloff,(0.,-384. if side<0 else 0.,6.,384.),1.,(side,),TRANSPARENT)
      with d.cut((-1950.,HINGE_Y-63.,3930.,HINGE_Y+63.)):
       if side<0:d.box(-1950.,HINGE_Y,5880.,63.,CUT,a=.6*g)
       else:d.box(-1950.,HINGE_Y-63.,5880.,63.,CUT,a=.6*g)
      d.bitmap(img,-1950.,min(h,HINGE_Y),5880.,extent,g)
     else:d.field(grad((X,HINGE_Y),(X,h),(0.,alpha(CUT,.6)),(.27,alpha(CUT,.22)),(1.,alpha(CUT,0.))),g)
   if g>.004:
    left=X+(1040.-X)*PANEL;right=X+(1050.-X)*PANEL
    bend=HINGE_Y-COUNTER_STEP*PANEL
    edge=linepath((-1990.,HINGE_Y),(left,HINGE_Y),(right,bend),(3640.,bend))
    stage=mix(-860.,2150.,u if side<0 else 1.-u)
    source=grad((stage-824.,0.),(stage+622.,0.),(0.,0xFF5362BF),(.38,0xFFC1C9FF),(.6,0xFFFCFCFF),(.83,IRIS),(1.,0xFF6170D4))
    with d.pose(0.,-1.*side*g):d.path(edge,source,.9*g,w=3.1)
    with d.pose(0.,-4.*side*g):d.path(edge,0xFF272E7A,.93*g,w=2.)
    with d.pose(0.,-6.*side*g):d.path(edge,0xFF141939,.87*g,w=2.8)
def apartment(f,i):
 z,y=distance(f)
 x0,y0=SLOTS[i]
 x0=X+z*(x0-X)
 y0=y+z*(y0-SEAM_Y)
 t=2051.+8.*i
 appear=out(f,t,t+16.,2.65)
 release=ease(f,2092.,2118.)
 settle=2105.+i*5.2
 p=ease(f,settle,settle+48.)
 bend=sin(pi*p)
 rise=(-63.,5.,69.)[i]
 xx=mix(x0,COLUMN,p)+(8.-12.*i)*bend
 yy=mix(mix(y0,HINGE_Y,release),ROWS[i],p)+rise*bend
 size=mix(NEST[i]*z,104.,release)
 size=mix(size,80.,p)
 return xx,yy,size*appear,appear,p
def identities(d,f):
 for i in range(3):
  x,y,h,a,p=apartment(f,i)
  if a<.002:continue
  color0=color((0xFFC6CBFF,B,C)[i],MARKS[i],smooth(f,2094.,2113.))
  turn=sin(pi*p)*(-8.+7.*i)
  avatar(d,i,x,y,h,c=color0,a=a,turn=turn)
def unlock(d,f):
 if f<2087.4:prior(d,f)
 else:
  depth(d,f)
  plane(d,f,-1)
  plane(d,f,1)
 if f<2169.:identities(d,f)

# The voices and the exact customer words first seen at 00:01. Each blank stays on its original report.
@memo(3)
def voice(i):
 p=title(REPORTS[i],89.,X,ROWS[i],track=-.012)
 return (p,p.select('blank.'))
def voice_anchor(i):
 p,b=voice(i)
 # Align the left edges of the sentences after the three marks.
 return COLUMN+93.-p.ink[0]
def text_line(d,i,f,amount=1.):
 p,b=voice(i)
 t=2135.+6.2*i
 u=out(f,t,t+25.,2.55)
 a=u*amount
 if a<.002:return
 dx=voice_anchor(i)
 x0=p.ink[0]+dx
 x1=p.ink[2]+dx
 y=ROWS[i]
 travel=68.*(1.-u)
 # The leading edge is slightly tilted, aligned with the actual aperture.
 end=mix(x0-120.,x1+240.,u)
 field=grad((end-176.,y+81.),(end+12.,y-46.),(0.,WHITE),(.37,WHITE),(1.,alpha(WHITE,0.)))
 with d.pose(dx+travel,0.):
  if u<.999:
   with d.cut(poly([(p.ink[0]-16.,y-73.),(end-dx+58.,y-73.),(end-dx-85.,y+73.),(p.ink[0]-16.,y+73.)])):
    d.text(p,WHITE,a)
    d.text(b,MARKS[i],a)
  else:
   d.text(p,WHITE,amount)
   d.text(b,MARKS[i],amount)
def return_view(d,f):
 if f<2131.:unlock(d,f)
 else:
  depth(d,f)
  for i in range(3):text_line(d,i,f)
  identities(d,f)
def scene(d,f):
 if f<2038.:intercom.scene(d,f);return
 return_view(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 for i in range(3):
  p,b=voice(i);print(i,p.ink,b.ink,voice_anchor(i))
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 2098.)
 d.save('hinge.png')
