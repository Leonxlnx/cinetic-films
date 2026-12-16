"""The merge. Three customer marks, their lines of type and the matching diagonal contact planes."""
from ink import *

ROOT2=sqrt(2.)
BORDER=2400.
def loc(u,v,x=X,y=Y):
 """An orthonormal paper space. u is across the joint, v runs along the cut from NW to SE."""
 return (x+(u+v)/ROOT2,y+(v-u)/ROOT2)
def along(x,y,cx=X,cy=Y):return ((x-cx)-(y-cy))/ROOT2
def section(a,b,x=X,y=Y,top=-BORDER,bottom=BORDER):
 return poly([loc(a,top,x,y),loc(b,top,x,y),loc(b,bottom,x,y),loc(a,bottom,x,y)])
def acetate(d,u,power=1.,width=42.,reach=360.,hot=0.,light=PERI,side=1.,metal=BLACK,x=X,y=Y):
 """Internal reflection, edge and occlusion inside a single standing seam."""
 if power<.008 or width<.25:return
 s=side
 reach=max(30.,reach)
 # Compressed highlights stay at the cut. The broader sides barely lift the field.
 with d.pose(x,y,angle=-45.):
  with d.pose(u,hot,s):
   # Slot on the backing face and one short, bright fillet.
   box=d.box
   box(-width*.94,-BORDER,width*.94,BORDER*2,grad((-width*.94,0),(0,0),
       (0.,alpha(BLACK,0.)),(.66,alpha(BLACK,.20)),(1.,alpha(BLACK,.72))),a=power)
   box(0,-BORDER,width,BORDER*2,grad((0,0),(width,0),
       (0.,alpha(light,.48)),(.022,alpha(light,.24)),(.09,alpha(light,.13)),
       (.3,alpha(light,.054)),(1.,alpha(light,0.))),a=power)
   box(.0,-BORDER,.95,BORDER*2,color(light,WHITE,.14),a=power*.45)
   # A moving reflection follows the projected position of our strip light.
   spec=grad((0,-reach),(0,reach),(0.,alpha(light,0.)),(.25,alpha(light,.36)),
        (.5,alpha(WHITE,.96)),(.66,alpha(light,.43)),(1.,alpha(light,0.)))
   box(-.12,-reach,1.9,reach*2,spec,a=power)
   box(1.82,-reach,1.1,reach*2,spec,a=power*.33)
   if width>34.:
    # Tiny shoulder on polished sections, viewed just off-axis.
    k=min(3.,width/20.)
    box(2.94,-reach,k,reach*2,spec,a=power*.15)
    box(3.+k,-reach,k*.5,reach*2,metal,a=power*.23)
def plate(d,a,b,face,power=1.,x=X,y=Y,lift=0.,hot=0.,cool=PERI):
 if b-a<.08 or power<.005:return
 with d.cut(section(a,b,x,y)):
  d.field(face,power)
  if lift>.002:
   d.field(grad(loc(a,0,x,y),loc(b,0,x,y),
     (0.,alpha(cool,.22)),(.06,alpha(cool,.07)),(.56,alpha(WHITE,.015)),
     (.88,alpha(BLACK,.02)),(1.,alpha(BLACK,.18))),lift*power)
   # broad strip-light falloff, one reflection per face
   d.field(grad(loc(0,hot-720.,x,y),loc(0,hot+720.,x,y),
      (0.,alpha(cool,0.)),(.38,alpha(cool,.08)),(.55,alpha(cool,.19)),
      (.68,alpha(cool,.05)),(1.,alpha(cool,0.))),lift*power)
def faceted(d,ink,cuts,colors,offsets=None,x=X,y=Y,a=1.,over=.54):
 """Three contiguous parts of the *same* HarfBuzz path. No unshaped text fragments."""
 rows=(-BORDER,*cuts,BORDER)
 if offsets is None:offsets=[(0.,0.)]*len(colors)
 for i,(l,r) in enumerate(zip(rows[:-1],rows[1:])):
  if l>=r-.05:continue
  dx,dy=offsets[i]
  with d.cut(section(l-over,r+over,x,y)):
   with d.pose(dx,dy):d.text(ink,colors[i],a)
def hardlight(d,u,r,p,hot=0.,x=X,y=Y,col=PERI):
 """Light only the translating bevel, leave the settled face flat."""
 if p<.001:return
 with d.cut(section(u-r,u+r,x,y)):
  d.field(grad(loc(u-r,0,x,y),loc(u+r,0,x,y),(0.,alpha(col,0.)),(.25,alpha(col,.16)),
      (.471,alpha(col,.64)),(.498,alpha(WHITE,.93)),(.53,alpha(col,.82)),(.8,alpha(col,.07)),
      (1.,alpha(col,0.))),p)
 acetate(d,u,p,3.8,218.,hot,col,x=x,y=y)

def lamp(d):
 d.field(radial(X,1180.,1120.,(0.,alpha(0xFF282D57,.60)),(.44,alpha(0xFF191D36,.33)),(1.,alpha(COAL,0.))))
def dark(d,p=1.,shift=0.,boost=1.):
 if d.scale>=.355 and p==1. and boost==1. and abs(shift)<=157.:
  image=native_plate(lamp,(),W+320,H,BLACK,160.)
  d.bitmap(image,shift-160.,0.,W+320,H)
  return
 d.field(BLACK,p)
 d.field(radial(X+shift,1180.,1120.,(0.,alpha(0xFF282D57,.60)),(.44,alpha(0xFF191D36,.33)),(1.,alpha(COAL,0.))),p*boost)

def cream(d):d.field(grad((0,0),(360,1100),0xFFF9FAFD,0xFFEAECF7))
def stock(d,p=1.):
 lightplate(d,cream,(),p)
def orientation(d,t,open_amount=1.):
 """A long, opposite pair of cuts in the corners. Only used when type is joining."""
 for i,sgn in enumerate([-1.,1.]):
  j=i*1.6
  u=sgn*(942.-open_amount*(300.+72.*sin(t+j)))
  col=color(0xFF151C38,BLUE,.4+.4*sin(t*1.4+j))
  a,b=(-BORDER,u) if sgn<0 else (u,BORDER)
  plate(d,a,b,col,open_amount*.72,lift=.8,hot=-280.*sgn)
  acetate(d,u,open_amount*.76,48+38*open_amount,540.,470*sin(t+j),PERI,-sgn)

@memo(3)
def brand_shape(i):
 """Fictive customers have their own simple silhouettes. Coordinates in a 100 em square."""
 p=sk.Path()
 if i==0:
  # Three offset pages sharing a chamfer. One contiguous mass when seen from afar.
  for j in range(3):
   a=-43.+j*29.;b=a+22.
   hi=-14.-j*14.;lo=42.-j*3.
   p.addPath(poly([(a,hi+9),(b,hi-1),(b,lo-7),(a,lo+2)]))
 elif i==1:
  # A through-slot in two offset, open brackets.
  p.moveTo(-43,6);p.lineTo(-43,-14);p.cubicTo(-43,-32,-32,-43,-14,-43);p.lineTo(43,-43)
  p.lineTo(43,-21);p.lineTo(-10,-21);p.cubicTo(-18,-21,-21,-18,-21,-10)
  p.lineTo(-21,6);p.close()
  q=sk.Path();p.transform(sk.Matrix.RotateDeg(180.),q);p.addPath(q)
  p.addPath(pathrect(-12,-12,24,24,6.))
 else:
  # Six broad lobes with a diamond counter.
  for j in range(6):
   q=pathrect(-11,-45,22,44,10.99);r=sk.Path();q.transform(sk.Matrix.RotateDeg(j*60.),r)
   p.addPath(r)
  p=sk.Simplify(p)
  p=sk.Op(p,polygon_diamond(11.),sk.PathOp.kDifference_PathOp)
 return p
def polygon_diamond(r):
 return poly([(0.,r),(r,0.),(0.,-r),(-r,0.)])
def avatar(d,i,x,y,h,c=None,a=1.,turn=0.,tile=False):
 if a<.002 or h<.4:return
 c=TRIO[i] if c is None else c
 with d.pose(x,y,h/100.,angle=turn):
  if tile:d.box(-50,-50,100,100,c,20.,a)
  with d.pose(s=.77 if tile else 1.):
   d.path(brand_shape(i),color(c,BLACK,.78) if tile else c,a)
def liftword(d,ink,x,y,scale=1.,c=WHITE,a=1.,u=.5,v=.5,blur=0.):
 if a<.003 or scale<.002:return
 ox,oy=ink.anchor(u,v)
 with d.pose(x-scale*ox,y-scale*oy,scale):d.text(ink,c,a,blur=blur)
def liftbase(d,ink,x,y,scale=1.,c=WHITE,a=1.,u=.5,blur=0.):
 if a<.003 or scale<.002:return
 ox,_=ink.anchor(u,.5)
 with d.pose(x-scale*ox,y-scale*ink.baseline,scale):d.text(ink,c,a,blur=blur)
def wipeletters(d,ink,t,start,span,duration,c,direction=1.,dx=0.,dy=0.,amplitude=1.,a=1.):
 """Each cluster has a tiny closed gate. The unlocked type shares its final baseline."""
 if t<start or t>=start+span+duration and a<.003:return
 if t>=start+span+duration:
  with d.pose(dx,dy):d.text(ink,c,a)
  return
 l,top,r,b=ink.ink
 width=max(1.,r-l)
 for j,cluster in enumerate(ink.clusters):
  x=cluster.anchor()[0]
  phase=(x-l)/width
  if direction<0.:phase=1.-phase
  u=out(t,start+span*phase,start+span*phase+duration,3.4)
  if u<.01:continue
  delta=(1.-u)*(b-top)*amplitude
  with d.cut((l-6+dx,top+dy-2,r+8+dx,b+dy+1)):
   with d.pose(dx,dy+delta):d.text(cluster,c,a,blur=(1.-u)*1.25)
def audit():
 d=Desk(960);dark(d)
 ink=title('Three',294.)
 faceted(d,ink,[-72.,63.],TRIO,[(-14,-14),(0,0),(22,22)])
 for u in (-72.,63.):acetate(d,u,1.,80.,600.,0.)
 for i in range(3):avatar(d,i,X+(i-1)*180.,849.,85.)
 d.save('plates-first.png')
if __name__=='__main__':audit()
