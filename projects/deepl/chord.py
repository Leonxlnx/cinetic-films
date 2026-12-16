"""The right-hand word changes which form the left-hand verb must take.

Direct the two halves on separate phases. The pronoun releases first.
The stem always has room. Every letter is addressed in upright screen units.
"""
from permutation import *

def placed(m,b,angle=0,sx=1.,sy=1.):
 x,y,w,h=b
 a=angle*pi/180
 s=sin(a);co=cos(a)
 u=sx*w/m.w;v=sy*h/m.h
 M=(u*co,-v*s,x-u*co*m.x+v*s*m.y,
    u*s,v*co,y-u*s*m.x-v*co*m.y,0.,0.,1.)
 return warp(m.path,M)

def shape(a,b,q,coords,angle=0,spin=False):
 if q<=.001:return placed(a,coords,angle)
 if q>=.999:return placed(b,coords,angle+(180 if spin else 0))
 x,y=corresponding(a,b,spin)
 pts=x+(y-x)*q
 px,py,w,h=coords
 dx=pts[:,0]*w;dy=pts[:,1]*h
 s=sin(angle*pi/180);co=cos(angle*pi/180)
 points=np.column_stack([px+dx*co-dy*s,py+dx*s+dy*co])
 p=sk.Path();p.addPoly([tuple(v) for v in points.tolist()],True)
 return p

def crossbar(a,b,q,lift):
 dash,body=bits(a)
 stem,tip=bits(b)
 x,y,w,h0=match_frames(body,stem,q,lift)
 w=lerp(body.w,stem.w,e(q,.02,.56))
 face=shape(body,stem,e(q,.06,.65),(x,y,w,h0),-4*sin(q*pi))
 x,y,w,h0=match_frames(dash,tip,q,lift)
 k=e(q,.16,.65)
 h0=lerp(dash.h,tip.h,k);w=lerp(dash.w,tip.w,k)
 edge=sk.Path()
 edge.addRoundRect(sk.Rect.MakeXYWH(x-w/2,y-h0/2,w,h0),k*tip.w/2,k*tip.w/2)
 # Counters have independent winding in these characters. Explicit union
 # keeps the t intact until the crossbar has left its stem.
 return sk.Op(face,edge,sk.PathOp.kUnion_PathOp)

def relief(c,shape_,plane,light,lift,style=1,opacity=1):
 if opacity<.003:return
 if style==0 or lift<.005:
  draw(c,shape_,alpha(plane,opacity));return
 base=mix(plane,DEEP,.124*lift)
 silver=mix(plane,WHITE,.89*lift)
 far=mix(plane,SKY,.51*lift)
 if style==3:
  far=mix(plane,SKY,.77*lift)
  base=mix(plane,BLUE,.31*lift)
 w=(164 if style==3 else 122)
 x,y=light
 gloss=grad((x-w,y-.29*w),(x+w,y+.29*w),[far,base,silver,base,plane],[0,.36,.51,.73,1])
 deep=lift*(5.2 if style==3 else 3.2)
 if deep>.25 and hasattr(c,'drawImage'):
  # Narrow cut edge, with the raking source on its top left.
  side=mix(plane,0xff16629a,.83*lift)
  draw(c,shape_,alpha(0xff00162a,.44*opacity*lift),deep*.84,deep*1.52)
  draw(c,shape_,alpha(side,.86*opacity*lift),deep*.35,deep)
  if deep>1.3:draw(c,shape_,alpha(mix(side,plane,.27),.72*lift*opacity),deep*.26,.48*deep)
 draw(c,shape_,ink(gloss,opacity))

def phases(t,forward,style):
 start,end=(1270,1311) if forward else (1371,1412)
 if style<2:
  q=e(t,start,end)
  return (q,q) if forward else (1-q,1-q)
 lag=3.85 if style==2 else 6.75
 if forward:
  top=e(t,start+lag*.5,end+lag*.5)
  bottom=e(t,start-lag*.5,end-lag*.5)
 else:
  top=1-e(t,start+2-lag*.62,end-5-lag*.62)
  bottom=1-e(t,start+2+lag*.38,end-5+lag*.38)
 return top,bottom
def end_pair(c,A,B,formal,t,forward,style):
 target=B if formal else A
 # A measured pickup. Brightness travels through the actual word.
 p,q=target.words
 if style<=1:
  p.draw(c,HA);q.draw(c,WHITE);return
 coil=0.
 if formal:coil=bump(t,1314,1318,1327)
 elif not forward:coil=bump(t,1410,1414,1420)
 if coil>0:
  p.draw(c,HA,sy=1-.017*coil,anchor=(p.x,p.box[3]))
  q.draw(c,WHITE,sy=1-.021*coil,anchor=(q.x,q.box[3]))
 else:p.draw(c,HA);q.draw(c,WHITE)
def choreograph(c,A,B,t,forward=True,style=2):
 if style==0:
  move(c,A,B,t,forward,4)
  return
 qt,qd=phases(t,forward,style)
 if qt==qd and qt in (0.,1.):
  end_pair(c,A,B,qt>0,t,forward,style);return
 sw=sin(pi*qt);dw=sin(pi*qd)
 top=120;bot=156
 along=qt-.032*sw
 p=qd+.021*dw
 old_s,old_t,old_d,old_u=[A.part(i) for i in [2,3,5,6]]
 new_b,new_e,new_n,new_S,new_i,new_end=[B.part(i) for i in [2,3,4,6,7,8]]
 common=A.part('Ha');c1=B.part('Ha')
 v=h(max(qt,qd))
 walk=(qt+qd)*.5
 when=walk if forward else 1-walk
 shine=lerp(1517,356,when)
 flash=rake(shine,660,154,HA,HA,mix(HA,WHITE,.76*sin(pi*walk)),.4)
 bridge(c,common,c1,v,flash)
 tall=match_frames(old_s,new_S,along,-top)
 down=match_frames(old_d,new_b,p,bot)
 tail=match_frames(old_u,new_n,p,bot)
 up=shape(old_s,new_S,along,tall,-5*sw)
 cursor=crossbar(old_t,new_i,along,-top)
 turn=e(p,.13,.61);cs=cos(pi*turn)
 lower=placed(old_d if cs>0 else new_b,down,6*dw,sx=abs(cs)**.65)
 k=e(qd,.13,.78)
 under=shape(old_u,new_n,k,tail,-180*k,True)
 col0=mix(HA,WHITE,h(qt));col1=mix(WHITE,HA,h(qd))
 light0=(lerp(605,1374,qt),560)
 light1=(lerp(1395,666,qd),770)
 relief(c,up,col0,light0,sw,style)
 relief(c,cursor,col0,light0,sw,style)
 relief(c,lower,col1,light1,dw,style)
 relief(c,under,col1,light1,dw,style)
 # A physical width for the new e is available between b and n.
 open_e=press(qd,.578,.912)
 if open_e>0:
  pos=(new_e.x-new_b.x)/(new_n.x-new_b.x)
  x=lerp(down[0],tail[0],pos)
  y=new_e.y+bot*sin(pi*p)+16*(1-open_e)
  room=tail[0]-down[0]-tail[2]*.5-down[2]*.5
  scale=min(open_e,(room-32.*(1-e(qd,.53,.85))-19)/new_e.w)
  if scale>0:
   height=scale if style==1 else sin(pi*scale/2)**.64
   path0=placed(new_e,(x,y,new_e.w,new_e.h),-6*sin(pi*scale),sx=scale,sy=height)
   relief(c,path0,col1,light1,dw,style,e(scale,0,.18))
 open_e=press(qt,.556,.922)
 if open_e>0:
  it=match_frames(old_t,new_i,along,-top)
  gap=new_end.box[0]-new_i.box[2]
  x=it[0]+it[2]/2+gap+new_end.w*.5*open_e
  y=new_end.y-top*sin(pi*along)+16*(1-open_e)
  height=open_e if style==1 else sin(pi*open_e/2)**.64
  path1=placed(new_end,(x,y,new_end.w,new_end.h),5*sin(pi*open_e),sx=open_e,sy=height)
  relief(c,path1,col0,light0,sw,style,e(open_e,0,.18))

def trial(c,pose):
 import agreement as g
 f,style=pose
 c.drawPaint(paint(NAVY))
 g.header(c,f)
 choreograph(c,g.gentle_pair(),g.gentle_pair(True),f,f<1354,style)
if __name__=='__main__':
 from studies import board
 from layout_checks import window
 board('articulation',[(f,k) for k in (0,2,3) for f in (1280,1287,1294,1305)],trial,4,405)
 board('reverse',[(f,k) for k in (0,2,3) for f in (1376,1384,1390,1397)],trial,4,405)
 window('reverse-face',[(f,k) for k in (0,2,3) for f in (1384,1390,1396)],trial,(594,399,1410,960),3,.62)

