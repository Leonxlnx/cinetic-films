"""Windward | a turning flight feather, caught in the eddy above the bill.

The vane is split into barbs tied to one curved shaft, whose length is fixed
in three dimensions. Each end twists at its own rate as the air picks it up.
"""
from press import *
from bisect import bisect_right
from nibsail import CARBON,SALT
from skipper import BILL_OUTLINE
BREEZE=0x218b95
SURF=0x42c1b6
TWIST=0x12677a
PEARL=0xf6e9bf
LEAD=0xff773f
def spline(f,keys):
 i=max(0,min(len(keys)-2,bisect_right([x[0] for x in keys],f)-1))
 a,x,dx=keys[i]
 b,y,dy=keys[i+1]
 t=phase(f,a,b)
 return mix(x,y,smooth(t))+t*(1-t)*(b-a)*mix(dx,-dy,t)
def fall(f,perch=True):
 # Drag slows the fiber near the still patch over the rail, where one upward gust catches it.
 x=spline(f,[(1071,2055,-16.2),(1097,1744,-10.7),(1123,1518,-5.7),(1142,1443,-1.47),
             (1152,1441,-1.63),(1166,1353,-10.8),(1185,1100,-14.5),(1208,831,-10.3)])
 y=spline(f,[(1071,196,-4.4),(1089,174,3.8),(1118,348,6.6),(1136,410,-.38),(1149,342,-10.4),
             (1164,222,-5.4),(1179,168,-5.2),(1191,62,-14.8),(1208,-181,-15.3)])
 # rotation in the image, lift out of its plane, torsion around the shaft
 turn=spline(f,[(1071,12,-.79),(1093,-19,-1.7),(1112,-34,.44),(1131,-8,2.1),(1152,37,1.48),
                (1168,13,-3.18),(1182,-12,.74),(1208,59,3.05)])
 deep=14.5*sin((f-1106)*.071)+7*sin((f-1130)*.113)
 roll=spline(f,[(1071,18,3.3),(1097,123,3.1),(1118,193,2.6),(1136,214,.9),(1153,279,7.8),
                (1169,375,3.22),(1187,404,1.17),(1207,471,5.23)])
 if perch:
  x=spline(f,[(1071,2055,-16.2),(1097,1685,-14.5),(1114,1439,-11.2),
              (1127,1332,-2.46),(1141,1297,-2.04),(1156,1371,1.1),(1167,1334,-8.7),
              (1185,1100,-14.5),(1208,831,-10.3)])
  y=spline(f,[(1071,186,-3.4),(1089,192,3.8),(1118,432,9.76),(1129,544,.17),
              (1140,506,-3.11),(1156,287,-11.13),(1179,168,-5.2),(1191,62,-14.8),(1208,-181,-15.3)])
  turn=spline(f,[(1071,12,-.79),(1093,-19,-1.7),(1108,-25,1.46),(1127,14,.18),(1140,16,.21),
                 (1154,39,1.08),(1168,13,-3.18),(1182,-12,.74),(1208,59,3.05)])
  roll=spline(f,[(1071,18,3.3),(1097,123,3.1),(1118,191,2.45),(1129,201,.24),
                 (1140,206,1.04),(1157,300,8.52),(1169,375,3.22),(1187,404,1.17),(1207,471,5.23)])
 scale=.88+.16*ease(f,1138,1188)
 return Pose(x,y,scale,turn),math.radians(deep),math.radians(roll)
def seat(p,bill,f,points,diagnostic=None):
 # Solve the vertical support using the same two quadratic segments that draw the bill.
 # Each barb can become the contact as the head lifts. The feather keeps its projected size.
 t=ease(f,1116,1127)*ease(f,1155,1140)
 if t<.0001:return p
 pos=bill(74.2,-67.3)
 x=mix(p.x,pos[0],t)
 u=np.linspace(0,1,101)
 bx=np.r_[25+34*u+3*u*u,62+30*u-8*u*u]
 by=np.r_[-72-30*u+28*u*u,-74+12*u+10*u*u]
 X,Y=bill(bx,by)
 plate=Pose(x,0,p.s,p.rot)
 px,py=plate(points[:,0],points[:,1])
 good=(px>X.min())&(px<X.max())
 if not np.any(good):return p
 gaps=np.interp(px[good],X,Y)-py[good]
 height=np.min(gaps)
 touchdown=height+.62
 y=mix(min(p.y,touchdown),touchdown,t)
 if f>1140:y-=19.7*rising_edge(f,1140,1155)
 if diagnostic is not None:
  touch=np.argmin(gaps)
  diagnostic.update(frame=f,gap=float(height-y),point=(float(px[good][touch]),float(py[good][touch]+y)))
 return Pose(x,y,p.s,p.rot)
def rising_edge(f,a,b):
 return sin(pi*phase(f,a,b))**1.67
def feather_paint(c,f,bill=None):
 if not 1071<f<1207:return
 p,d,r=fall(f,bill is not None)
 t=np.linspace(0,1,55,dtype='f')
 # Uniform material spacing from rounded apex to the small naked quill on the right.
 arc=.655*np.sin(t*pi-.91)-.23+.082*sin(f*.128)
 dr=12.8*np.sin(1.34*t*pi)*sin(.09*(f-1092))
 depth=d+np.deg2rad(dr)
 twist=r+(.41-.99*t)*(.75+.33*cos(f*.111))
 x=np.cumsum(np.cos(arc)*np.cos(depth))*2.43
 y=np.cumsum(np.sin(arc)*np.cos(depth))*2.43
 z=np.cumsum(np.sin(depth))*2.43
 x-=x[26];y-=y[26];z-=z[26]
 radius=15.81*np.maximum(0,np.sin(np.clip(t/.84,0,1)*pi))**.81
 rn=np.cos(twist)
 rz=np.sin(twist)
 ex=-np.sin(arc)*rn-np.cos(arc)*np.sin(depth)*rz
 ey=np.cos(arc)*rn-np.sin(arc)*np.sin(depth)*rz
 ez=np.cos(depth)*rz
 def strip(s,span,extra=0.,back=0.):
  # small sweep of the outer barbs toward the tip
  v=s*radius*span+extra
  mag=920/(920-z-v*ez)
  xx=(x+v*ex-back)*mag
  yy=(y+v*ey-v*v*.0068)*mag
  return np.stack((xx,yy),axis=1)
 light=sat(.5+.5*cos(r-.45))
 stem=strip(0.,0.)
 if bill is not None:
  rim=np.concatenate([stem,strip(1,.92*.97,back=7.6*radius/15.8)[:45],
                      strip(-1,1.12*.97,back=7.6*radius/15.8)[:45]])
  witness={}
  p=seat(p,bill,f,rim,witness)
  if c is None:return witness
  # A very short contact shadow holds the damp feather to the top of the beak.
  shade=ease(f,1119,1126)*ease(f,1149,1141)
  if shade>.005:
   ledge=strip(1,.928,back=7.6*radius/15.8)[:45]
   wing=strip(-1,1.128,back=7.6*radius/15.8)[:45]
   d=np.concatenate((ledge,wing[::-1])).tolist()
   with saved(c,clip=bill.map(BILL_OUTLINE)):
    with saved(c,p.x+5,p.y+9,p.s,p.rot):
     fill(c,d,0x561725,.43*shade,blur=4.4)
     pen(c,stem.tolist(),0x341324,4.7,.19*shade,blur=4.)
 with p.save(c):
  for side,coef,top,bottom in [(1,.92,0x1e757f,0x4ab9b2),(-1,1.12,0x4ebdb1,0x167889)]:
   edge=strip(side,coef*.97,back=7.6*radius/15.8)
   notch=strip(side,coef*.64,back=4.2*radius/15.8)
   for j in (9,17,28,33,38):edge[j]=mix(notch[j],stem[j],.14)
   paintcol=blend(top,bottom,light)
   fill(c,np.concatenate([stem[:45],edge[44::-1]]).tolist(),paintcol)
   inner=strip(side,coef*.57,back=4.2*radius/15.8)
   fill(c,np.concatenate((inner[:41],edge[40::-1])).tolist(),blend(0x13485d,0x31968e,light),.73)
   pen(c,edge[:44].tolist(),TWIST,.77,.94)
   for j in range(7,44,4):
    a=stem[j];b=edge[j-3]
    pen(c,[tuple(a),tuple(b)],PEARL,1.13,.77 if side==1 else .59)
    a=notch[j]
    pen(c,[tuple(a),tuple(edge[j-1])],0x14384a,.61,.89)
   for j in range(3,43):
    a=mix(notch[j],stem[j],.067+.59*sin(j*8.6)**2)
    b=mix(edge[j-1],a,.092+.43*cos(j*6.79)**2)
    pen(c,[tuple(a),tuple(b)],PEARL if j%3 else TWIST, .54,.35)
   # Two charcoal tips keep a silhouette when the quill turns edge-on.
   fill(c,np.concatenate([stem[:11],edge[10::-1]]).tolist(),0x163951,.91)
   pen(c,[tuple(stem[6]),tuple(edge[3])],0xffad59,1.5,.87)
  pen(c,stem.tolist(),CARBON,2.85,.88)
  pen(c,stem[8:].tolist(),0xffcf76,1.67,.97)
  pen(c,stem[39:].tolist(),LEAD,2.6)
  x0,y0=stem[-1];dot(c,x0,y0,1.88,0xe83930)
def downstroke(c,f,bill=None):
 # The very last part of the quill clears the frame before the close view of the iris.
 feather_paint(c,f,bill)
