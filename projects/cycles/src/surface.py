"""Analytic projection of material lighting.

The camera's optical axis is perpendicular to the page. A turning face has only one vanishing
direction, so a highlight's stops can be projected exactly before drawing a single 2D color ramp.
The letter paths keep the full camera matrix. Ink and its moving specular line share one aperture.
"""
from ink import *

ACTIVE=False
ROOT2=sqrt(2.)
FULL=0xFFFFFFFF

def midpoint(a,b,t):return a+(b-a)*t
def position(pivot,co,slope,u):
 v=u-pivot
 return pivot+co*v/(1.+slope*v)
def ramp_stops(pivot,co,slope,start,length,colors):
 if isinstance(colors[0],int):colors=tuple((j/(len(colors)-1),c) for j,c in enumerate(colors))
 x0=position(pivot,co,slope,start)
 x1=position(pivot,co,slope,start+length)
 if abs(x1-x0)<.015:return x0,x1,()
 stops=[(0.,colors[0][1])]
 for (u,c),(v,e) in zip(colors,colors[1:]):
  # Divide only broad portions of the ramp. Fine metal shoulders remain exactly one stop.
  span=abs((v-u)*length*slope)
  parts=max(1,int(math.ceil(span*48.)))
  for i in range(1,parts+1):
   t=i/parts
   q=mix(u,v,t)
   x=position(pivot,co,slope,start+length*q)
   stops.append(((x-x0)/(x1-x0),color(c,e,t)))
 stops[-1]=(1.,colors[-1][1])
 return x0,x1,stops
def wash(d,pivot,co,slope,l,w,colors,a):
 if a<.002:return
 x0,x1,stops=ramp_stops(pivot,co,slope,l,w,colors)
 if not stops or x1<-1110. or x0>1110.:return
 shader=grad((x0,0.),(x1,0.),*stops)
 d.box(x0,-1440.,x1-x0,2880.,shader,a=a)

@memo(130)
def grid(l,t,r,b,point0,point1,stops,diagonal):
 # The low-frequency substrate has three color stops. Evaluate values uniformly in the plane.
 # No photography or letter data is stored in this grid.
 ax,ay=point0;dx=point1[0]-ax;dy=point1[1]-ay;dd=dx*dx+dy*dy
 width=ceil((r-l)/180.)
 height=ceil((b-t)/228.)
 points=[];colors=[];indices=[]
 def tone(s):
  if s<=0.:return stops[0][1]
  if s>=1.:return stops[-1][1]
  for (u,c),(v,e) in zip(stops,stops[1:]):
   if s<=v:return color(c,e,(s-u)/(v-u))
  return stops[-1][1]
 for y in range(height+1):
  v=mix(t,b,y/height)
  for x in range(width+1):
   u=mix(l,r,x/width)
   xx,yy=(X+(u+v)/ROOT2,Y+(v-u)/ROOT2) if diagonal else (u,v)
   s=((xx-ax)*dx+(yy-ay)*dy)/dd
   points.append(sk.Point(u,v));colors.append(tone(s))
   if y and x:
    n=y*(width+1)+x
    tl=n-width-2
    indices.extend((tl,tl+1,n-1,n-1,tl+1,n))
 return sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode,points,None,colors,indices)
def ground(d,bounds,p0,p1,colors,diagonal=False):
 mesh=grid(*bounds,p0,p1,colors,diagonal)
 painter=paint(FULL)
 painter.setDither(True)
 d.cv.drawVertices(mesh,painter)
def plate(d,f,departure,lo,hi):
 import merge as m
 bounds=(lo-4.,-1960.,hi+4.,1960.)
 if departure:
  source=((0.,color(m.BLUE_BED,BLACK,.16)),(.5,m.BLUE_BED),(1.,color(m.BLUE_BED,IRIS,.25)))
  ground(d,bounds,(430.,1420.),(1620.,-430.),source,True)
 else:
  p=between(f,683.,712.,753.,807.)
  tint=color(m.BASE_BLUE,m.BLUE_BED,(1.-p)*.11)
  source=((0.,color(tint,BLACK,.18)),(.63,tint),(1.,color(tint,WHITE,.14)))
  ground(d,bounds,(88.,1220.),(1650.,-10.),source,True)
def turn(d,f,idx,bounds,pivot,light):
 import merge as m
 onset=675.+idx*5.8
 u=ease(f,onset,onset+34.)
 departure=u<.5
 a=pi*(u if departure else u-1.)
 ca=cos(a);sa=sin(a)
 if ca<.006:return
 lo,hi=bounds
 k=sa/4050.
 with d.pose(X,Y,angle=-45.):
  camera=d.cv.getTotalMatrix()
  with d.pose(pivot,0.):
   d.cv.concat(sk.Matrix.MakeAll(ca,0,0,0,1,0,k,0,1))
   with d.pose(-pivot,0.):
    with d.cut((lo-.47,-1950.,hi+.47,1950.)):
     plate(d,f,departure,lo,hi)
     with d.pose(angle=45.):
      with d.pose(-X,-Y):
       if departure:m.canonical(d,marks=1.-smooth(u,.072,.46))
       else:m.face(d,light,foil=.88)
     speed=abs(sa)
     if speed<.001:return
     # The material clip is already in screen coordinates. Rotate the light only.
     with d.pose():
      d.cv.setMatrix(camera)
      left=position(pivot,ca,k,lo)
      right=position(pivot,ca,k,hi)
      facing=color(0xFF0D143E,TRIO[idx],.09+.34*max(0.,-sa))
      d.box(left,-1450.,right-left,2900.,facing,a=.62*speed)
      crest_x=pivot+sa*185.
      shine=((0.,alpha(WHITE,0.)),(.37,alpha(TRIO[idx],.09)),(.48,alpha(WHITE,.34)),
        (.64,alpha(TRIO[idx],.18)),(1.,alpha(TRIO[idx],0.)))
      rim=((0.,WHITE),(.16,TRIO[idx]),(.24,alpha(PALE,.43)),(1.,alpha(PALE,0.)))
      under=(alpha(BLACK,0.),alpha(BLACK,.61))
      width=2.+speed*22.
      wash(d,pivot,ca,k,crest_x-350.,700.,shine,speed)
      wash(d,pivot,ca,k,lo,width,rim,speed*.9)
      wash(d,pivot,ca,k,hi-width,width,under,speed*.85)

def bed(d):
 import intercom as i
 stops=((0.,color(i.NIGHT,i.BED,.18)),(.49,color(i.BED,0xFF4F5FCC,.85)),(1.,color(i.BRIGHT,0xFF8592E7,.22)))
 ground(d,(-149.,-70.,W+149.,H+70.),(188.,1190.),(1620.,-70.),stops)
def hinge_content(d):
 import hinge as h
 bed(d)
 with d.pose(s=.876,pivot=(X,408.),y=-148.):d.text(h.FIRST,WHITE)
 with d.pose(X-X*h.PANEL,h.HINGE_Y-h.SEAM_Y*h.PANEL,h.PANEL):
  d.text(h.OPEN,WHITE)
def plane(d,f,side):
 import hinge as h
 u,seam,sa=h.fold_state(f,side)
 if u>.955:return
 ca=cos(.46*pi*u);k=side*sa/2330.
 g=sin(pi*u)
 camera=d.cv.getTotalMatrix()
 with d.pose(X,seam):
  d.cv.concat(sk.Matrix.MakeAll(1.,0.,0.,0.,ca,0.,0.,k,1.))
  with d.pose(-X,-h.HINGE_Y):
   with d.cut(h.fold_clip(side)):
    hinge_content(d)
    if u>.001:
     with d.pose():
      d.cv.setMatrix(camera)
      d.field(h.FOLDED,.54*sa)
      extent=mix(86.,362.,u)
      stops=((0.,alpha(h.CUT,.6)),(.27,alpha(h.CUT,.22)),(1.,alpha(h.CUT,0.)))
      y1,y2,colors=ramp_stops(seam,ca,k,seam,side*extent,stops)
      if colors:
       shader=grad((X,y1),(X,y2),*colors)
       start=min(y1,y2)-80.
       d.box(-20.,start,W+40.,abs(y2-y1)+160.,shader,a=g)
   if g>.004:
    left=X+(1040.-X)*h.PANEL;right=X+(1050.-X)*h.PANEL
    bend=h.HINGE_Y-h.COUNTER_STEP*h.PANEL
    edge=linepath((-1990.,h.HINGE_Y),(left,h.HINGE_Y),(right,bend),(3640.,bend))
    stage=mix(-860.,2150.,u if side<0 else 1.-u)
    source=grad((stage-824.,0.),(stage+622.,0.),(0.,0xFF5362BF),(.38,0xFFC1C9FF),(.6,0xFFFCFCFF),(.83,IRIS),(1.,0xFF6170D4))
    with d.pose(0.,-1.*side*g):d.path(edge,source,.9*g,w=3.1)
    with d.pose(0.,-4.*side*g):d.path(edge,0xFF272E7A,.93*g,w=2.)
    with d.pose(0.,-6.*side*g):d.path(edge,0xFF141939,.87*g,w=2.8)

def numerical():
 # Compare normalized world position against linear interpolation between projected highlights.
 worst=0.;peak=None
 for fr in range(-173,174):
  s=sin(fr*pi/346.);co=cos(fr*pi/346.)
  if co<.01:continue
  start=185.*s-350.;k=s/4050.
  x0,x1,stops=ramp_stops(0.,co,k,start,700.,((0.,0xff000000),(1.,0xffffffff)))
  fields=[(t,c&255) for t,c in stops]
  for frac in [i/100. for i in range(101)]:
   x=position(0.,co,k,start+700.*frac)
   u=clamp((x-x0)/(x1-x0))
   z=tween(u,*[q for z in fields for q in z],e=norm)
   error=abs(255.*frac-z)
   if error>worst:worst=error;peak=(s,frac)
 print('worst sub-stop rounding error',round(worst,3),'at',peak)
for_relation='Native foreground paths under perspective, independent projection of the light'
if __name__=='__main__':numerical()
