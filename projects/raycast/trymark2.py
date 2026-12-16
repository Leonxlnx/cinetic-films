from trymark import *

@memo(64)
def canon(t,x=0,y=0,z=1,rot=0):
 p=P(t)
 mat=sk.Matrix()
 mat.setRotate(rot,0,0)
 mat.postScale(z,z)
 mat.postTranslate(x,y)
 p.transform(mat)
 return p
def body_stroke(pts,n):
 p=P()
 b=ink(WHITE,1,n)
 b.getFillPath(path(pts),p)
 return p
def ball(x,y,r):
 return P().addCircle(x,y,r)
def join(a,b):
 return sk.Op(a,b,sk.PathOp.kUnion_PathOp)
def cut(a,b):
 return sk.Op(a,b,sk.PathOp.kDifference_PathOp)
def pair(a,*p):
 for m in p:a=join(a,m)
 return a
@memo(32)
def glyph(i):
 d=ball(50,50,50)
 if i==0:
  for x in [18,49,80]:
   d=cut(d,body_stroke([(x+18,-8),(x-14,109)],12))
  return d
 if i==1:
  for x in [23,50,77]:
   d=cut(d,body_stroke([(x+16,-13),(x-8,72)],13))
   if x==50:d=join(d,ball(x+7,17,7))
  return d
 if i==2:
  w=body_stroke([(18,34),(31,73),(50,36),(69,73),(82,34)],12)
  return cut(cut(d,w),ball(33,31,6.6))
 if i in (3,4):
  w=body_stroke([(3,27),(22,83),(26,95,31,83),(47,30),(51,19,55,30),(70,83),(75,96,79,83),(99,27)],18)
  return join(w,ball(51 if i==3 else 78,1 if i==3 else 27,11))
 if i in (5,6):
  w=body_stroke([(6,18),(26,76),(29,85,32,76),(49,24),(52,15,55,24),(72,76),(75,86,78,76),(98,18)],18)
  return join(w,ball(29 if i==5 else 75,14,9.5))
 if i==7:
  w=body_stroke([(0,23),(15,74),(20,93,26,74),(43,23)],18)
  w2=body_stroke([(43,23),(60,74),(65,93,71,74),(86,23)],18)
  return pair(w,w2,ball(43,-1,11))
 if i==8:
  b=pair(*[body_stroke([(n*30+x+18,y),(n*30+x-5,78)],21)for n,(x,y) in enumerate([(14,11),(14,31),(10,11)])])
  return join(b,ball(58,3,11))
 if i==9:
  a=body_stroke([(26,17),(5,82)],22)
  b=body_stroke([(50,43),(37,82)],22)
  h=body_stroke([(90,17),(69,82)],22)
  return pair(a,b,h,ball(59,15,11))
 if i==10:
  a=body_stroke([(4,17),(23,80)],22)
  b=body_stroke([(36,17),(52,69),(59,92,67,69),(84,17)],22)
  return pair(a,b,ball(96,80,11))
 if i==11:
  a=body_stroke([(4,17),(23,80)],22)
  b=body_stroke([(36,17),(52,69),(59,92,67,69),(84,17)],22)
  h=cut(body_stroke([(39,15),(24,75)],22),body_stroke([(36,17),(55,80)],31))
  return pair(a,b,h,ball(96,80,11))
def place(c,p,x,y,h,k):
 b=p.computeTightBounds()
 with move(c,x,y,h/b.height(),anchor=(b.centerX(),b.centerY())):
  shape(c,p,k)
if __name__=='__main__':
 s,c=dest(W,H,CANVAS)
 for i in range(12):
  x=134+i%3*629;y=118+i//3*256
  ff=('plusjakartasans','dmsans','manrope','dmsans')[i//3]
  place(c,glyph(i),x,y,94,SIENNA)
  label(c,'wefto',x+88,y,103,DEEP,f=ff,wt=515,ls=-.045,opt=30,exact=True)
  center(c,ff+' '+str(i),x+156,y+109,24,DEEP,f='dmsans',wt=460)
  place(c,glyph(i),x+295,y+109,33,SIENNA)
 write_snapshot(s,D/'proof/identity-options-2.png')
