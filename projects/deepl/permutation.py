"""A change of address. Eight pieces of ink move to six, or back again.

Hold Ha, let s rise to S, turn d into b and u into n. The t supplies a
narrow vertical stroke to i. Two identical e's roll back onto the paper.
"""
from paper import *

HA=0xff87d3ff

def contourpoints(m,n=172,spin=False):
 z=sk.PathMeasure(sk.Simplify(m.path),True,8.)
 L=z.getLength()
 a=[]
 for i in range(n):
  x=z.getPosTan(L*i/n)[0]
  a.append(((x.x()-m.x)/m.w,(x.y()-m.y)/m.h))
 return np.array(a,dtype='f')*(-1 if spin else 1)

_pairs={}
def corresponding(a,b,spin=False):
 k=a.path.getGenerationID(),b.path.getGenerationID(),spin
 if k in _pairs:return _pairs[k]
 x=contourpoints(a)
 y=contourpoints(b,spin=spin)
 # Find the winding and phase with the lowest positional and tangent error.
 dx=np.roll(x,-2,axis=0)-np.roll(x,2,axis=0)
 def energy(z):
  dz=np.roll(z,-2,axis=0)-np.roll(z,2,axis=0)
  return float(((x-z)**2).mean()+.9*((dx-dz)**2).mean())
 best=min((np.roll(p,i,axis=0) for i in range(len(x)) for p in (y,y[::-1])),key=energy)
 _pairs[k]=x,best
 return x,best

def local(c,coords,theta):
 x,y,w,h=coords
 c.translate(x,y)
 if theta:c.rotate(theta)
 c.scale(w,h)
def anyface(c,m,col,coords,theta=0,sx=1,sy=1,opacity=1):
 if abs(sx*sy)<.00001 or opacity<=.00001:return
 x,y,w,h=coords
 c.save()
 c.translate(x,y)
 if theta:c.rotate(theta)
 c.scale(w/m.w*sx,h/m.h*sy);c.translate(-m.x,-m.y)
 m.draw(c,col,opacity=opacity)
 c.restore()

def morph(c,a,b,q,coords,col,theta=0,spin=False):
 if q<=.001:
  anyface(c,a,col,coords,theta);return
 if q>=.999:
  anyface(c,b,col,coords,theta+(180 if spin else 0));return
 x,y=corresponding(a,b,spin)
 pts=x+(y-x)*q
 p=sk.Path();p.addPoly([tuple(v) for v in pts.tolist()],True)
 c.save()
 local(c,coords,theta)
 c.drawPath(p,use(col))
 c.restore()

def exchanged(c,a,b,q,light=0,style=0):
 if q<=0:
  a.words[0].draw(c,HA);a.words[1].draw(c,WHITE);return
 if q>=1:
  b.words[0].draw(c,HA);b.words[1].draw(c,WHITE);return
 h0=a.part('Ha');h1=b.part('Ha')
 arc=sin(pi*q)
 hfx=color=mix(HA,WHITE,light*arc*.21)
 coord=lambda m:(m.x,m.y,m.w,m.h)
 # A single unwavering baseline stays attached to the unaltered two letters.
 shift=h(q)
 bridge(c,h0,h1,shift,color)
 g=A=sin(q*pi)
 old_s=a.part(2);old_t=a.part(3);old_d=a.part(5);old_u=a.part(6)
 new_b=b.part(2);new_e=b.part(3);new_n=b.part(4);new_S=b.part(6);new_i=b.part(7);new_end=b.part(8)
 def loc(m,n,p,lift,near=0,kick=0):
  x,y,w,ht=tween(coord(m),coord(n),h(p))
  wave=sin(p*pi)
  return (x+kick*wave,y+wave*lift,w*(1+wave*near),ht*(1+wave*near))
 # Identical e prints enter as the two stems are taking their new places.
 e0=press(q,.46,.88)
 if e0>0:
  line=new_e
  factor=sin(e0*pi/2)
  anyface(c,line,HA,(line.x,line.y+(1-e0)*32,line.w,line.h),0,sx=factor,sy=factor,opacity=min(1,e0*2.7))
  line=new_end
  x,y,w,ht=coord(line)
  anyface(c,line,WHITE,(x,y+(1-e0)*32,w,ht),0,sx=factor,sy=factor,opacity=min(1,e0*2.7))
 # The two complementary orbits never cross the reading line of the headline.
 t=p=limit(q-.026*arc)
 top=loc(old_s,new_S,p,-120,-.048)
 tall=loc(old_t,new_i,p,-122,-.048)
 type1=mix(HA,WHITE,h(q))
 morph(c,old_s,new_S,p,top,type1,theta=-8*g)
 cs=cos(pi*q)
 if style in (1,3):
  anyface(c,old_t if cs>0 else new_i,type1,tall,theta=-7*arc,sx=.88+.12*abs(cs),sy=abs(cs)**.78)
 else:
  anyface(c,old_t if cs>0 else new_i,type1,tall,theta=-7*arc,sx=abs(cs)**.85)
 p=limit(q+.021*arc)
 down=loc(old_d,new_b,p,151,.025)
 tail=loc(old_u,new_n,p,148,.025)
 type2=mix(WHITE,HA,h(q))
 x,y,w,ht=down
 if style in (1,3):
  # Interlock the mirrored stroke with the turning shoulder of the u.
  anyface(c,old_d if cs>0 else new_b,type2,down,theta=12*g,sx=.19+.81*abs(cs))
 else:
  anyface(c,old_d if cs>0 else new_b,type2,down,theta=8*g,sx=abs(cs))
 if style==2:
  anyface(c,old_u if cs>0 else new_n,type2,tail,theta=6*g,sy=abs(cs))
 else:
  morph(c,old_u,new_n,q,tail,type2,theta=-180*h(q),spin=True)
_parts={}
def bits(m,simplify=False):
 k=m.path.getGenerationID(),simplify
 if k in _parts:return _parts[k]
 edges=[];z=sk.PathMeasure(sk.Simplify(m.path) if simplify else m.path,True,8)
 while True:
  d=sk.Path()
  if z.getSegment(0,z.getLength(),d,True):
   d.close();edges.append(mark(d))
  if not z.nextContour():break
 _parts[k]=edges
 return edges
def match_frames(m,n,p,lift,k=0):
 a=(m.x,m.y,m.w,m.h);b=(n.x,n.y,n.w,n.h)
 x,y,w,h0=tween(a,b,h(p))
 v=sin(p*pi)
 return x,y+lift*v,w*(1+k*v),h0*(1+k*v)
def t_to_i(c,t,i,q,lift,col):
 dash,body=bits(t)
 stem,tip=bits(i)
 # Match the serifless stems. The old cross-stroke becomes the complete dot.
 coords=match_frames(body,stem,q,lift)
 x,y,w,h0=coords
 w=lerp(body.w,stem.w,e(q,.02,.56))
 morph(c,body,stem,e(q,.06,.65),(x,y,w,h0),col,theta=-4*sin(q*pi))
 coords=match_frames(dash,tip,q,lift)
 x,y,w,h0=coords
 k=e(q,.16,.65)
 h0=lerp(dash.h,tip.h,k);w=lerp(dash.w,tip.w,k)
 box(c,x,y,w,h0,col,k*tip.w/2)
def whole_shape(c,A,B,q,coords,col,theta=0):
 src=bits(A,True);tgt=bits(B,True)
 path=sk.Path()
 x,y,w,h0=coords
 c.save();c.translate(x,y);c.rotate(theta);c.scale(w,h0)
 for a,b in zip(src,tgt):
  p0,p1=corresponding(a,b)
  # The two original paths can start at different points.
  # The subpath points are local to each contour.
  x0=p0[:,0]*a.w+(a.x-A.x);y0=p0[:,1]*a.h+(a.y-A.y)
  x1=p1[:,0]*b.w+(b.x-B.x);y1=p1[:,1]*b.h+(b.y-B.y)
  points=np.column_stack(((1-q)*x0/A.w+q*x1/B.w,(1-q)*y0/A.h+q*y1/B.h))
  path.addPoly([tuple(v) for v in points.tolist()],True)
 path.setFillType(sk.PathFillType.kEvenOdd)
 draw(c,path,col);c.restore()

def duet(c,a,b,q,version=0):
 if q<=0:
  a.words[0].draw(c,HA);a.words[1].draw(c,WHITE);return
 if q>=1:
  b.words[0].draw(c,HA);b.words[1].draw(c,WHITE);return
 old_s,old_t,old_d,old_u=[a.part(i) for i in [2,3,5,6]]
 new_b,new_e,new_n,new_S,new_i,new_end=[b.part(i) for i in [2,3,4,6,7,8]]
 bridge(c,a.part('Ha'),b.part('Ha'),h(q),HA)
 top=120;bot=156
 wave=sin(pi*q)
 along=q-.032*wave
 p=q+.021*wave
 tall=match_frames(old_s,new_S,along,-top)
 down=match_frames(old_d,new_b,p,bot)
 tail=match_frames(old_u,new_n,p,bot)
 col0=mix(HA,WHITE,h(q));col1=mix(WHITE,HA,h(q))
 morph(c,old_s,new_S,along,tall,col0,theta=-5*wave)
 t_to_i(c,old_t,new_i,along,-top,col0)
 if version in (0,2):
  whole_shape(c,old_d,new_b,e(p,.17,.73),down,col1,6*wave)
 else:
  turn=e(p,.13,.61);cs=cos(pi*turn)
  anyface(c,old_d if cs>0 else new_b,col1,down,theta=6*wave,sx=abs(cs)**.65)
 if version==2:
  turn=e(q,.25,.71)
  anyface(c,old_u if turn<.5 else new_n,col1,tail,theta=6*wave,sx=1-.18*wave,sy=max(.001,abs(cos(turn*pi))))
 else:
  k=e(q,.13,.78)
  morph(c,old_u,new_n,k,tail,col1,-180*k,True)
 # Each e finds room in the trailing pair. The two arrivals never mask the
 # movement of the existing strokes.
 open_e=press(q,.578,.912)
 if open_e>0:
  pos=(new_e.x-new_b.x)/(new_n.x-new_b.x)
  x=lerp(down[0],tail[0],pos)
  y=new_e.y+bot*sin(pi*p)+16*(1-open_e)
  room=tail[0]-down[0]-tail[2]*.5-down[2]*.5
  scale=min(open_e,(room-32.*(1-e(q,.53,.85))-19)/new_e.w)
  if scale>0:new_e.draw(c,col1,x-new_e.x,y-new_e.y,sx=scale)
 open_e=press(q,.556,.922)
 if open_e>0:
  it=match_frames(old_t,new_i,along,-top)
  gap=new_end.box[0]-new_i.box[2]
  x=it[0]+it[2]/2+gap+new_end.w*.5*open_e
  y=new_end.y-top*sin(pi*along)+16*(1-open_e)
  new_end.draw(c,col0,x-new_end.x,y-new_end.y,sx=open_e)

def move(c,a,b,t,formal,variant):
 hit=1286 if formal else 1387
 p=e(t,hit-16,hit+25)
 if variant>=3:
  duet(c,a,b,p if formal else 1-p,variant-3)
  return
 if formal:exchanged(c,a,b,p,style=variant)
 else:exchanged(c,a,b,1-p,style=variant)

