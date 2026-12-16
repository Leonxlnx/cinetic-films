"""Huekin's paired arch signature and a shared bank of curves."""
from typecase import *
K=.5522847498307936
def path(*segments):
 p=sk.Path()
 for s in segments:
  if len(s)==2:
   if p.isEmpty():p.moveTo(*s)
   else:p.lineTo(*s)
  elif len(s)==4:p.quadTo(*s)
  else:p.cubicTo(*s)
 return p.close()
def arch(x,y,w,b,r=None,lift=0):
 r=w/2 if r is None else min(w/2,r)
 l=x-w/2;t=x+w/2
 return path((l,b),(l,y+r),(l,y+r*(1-K),x-w*.5*K,y,x,y),
             (x+w*.5*K,y,t,y+r*(1-K)+lift,t,y+r+lift),(t,b))
def cove(l,t,r,b,a,rot=0):
 """A long arch seen through one of its four sides."""
 x=(l+r)/2;y=(t+b)/2;w,h=r-l,b-t
 if rot%2:w,h=h,w
 p=arch(0,-h/2,w,h/2,a)
 return affine(p,x,y,1,90*rot)
@lru_cache(maxsize=64)
def symbol(style=0):
 if style==0:
  a=path((0,0),(26,0),(26,40),(35,27,51,18,70,18),(70,42),(44,42,26,60,26,85),(26,100),(0,100))
 elif style==1:
  a=path((0,0),(26,0),(26,38),(33,29,44,21,65,21),(65,45),(40,45,26,62,26,83),(26,100),(0,100))
 elif style==2:
  a=path((0,0),(26,0),(26,36),(38,26,51,20,71,20),(71,43),(48,42,32,55,26,73),(26,100),(0,100))
 elif style==3:
  a=path((0,0),(29,0),(29,39),(36,23,48,18,63,18),(63,41),(46,41,29,58,29,81),(29,100),(0,100))
 elif style==4:
  a=path((0,0),(26,0),(26,39),(35,22,47,19,66,19),(66,41),(43,41,26,55,26,75),(26,100),(0,100))
 elif style==5:
  a=path((0,0),(28,0),(28,40),(36,27,46,16,66,16),(66,41),(44,41,28,58,28,81),(28,100),(0,100))
 elif style==6:
  a=path((0,0),(26,0),(26,33),(34,22,47,15,68,15),(68,40),(44,40,26,53,26,69),(26,100),(0,100))
 elif style==7:
  a=path((0,0),(27,0),(27,33),(39,19,53,12,65,12),(65,37),(43,37,27,54,27,74),(27,100),(0,100))
 elif style==8:
  a=path((0,0),(26,0),(26,29),(37,19,49,15,69,15),(69,41),(50,41,26,51,26,68),(26,100),(0,100))
 elif style==9:
  a=path((0,0),(29,0),(29,36),(41,19,52,16,65,16),(65,42),(48,42,29,53,29,68),(29,100),(0,100))
 b=affine(a,100,100,1,180)
 return a,b
STYLE=6
def mark(c,x,y,size,ink=BERRY,accent=POP,variant=STYLE,separation=0,motion=0):
 u=size/100
 a,b=symbol(variant)
 with local(c,x,y,u,0,(50,50)):
  with local(c,-separation/u,-motion/u):colorpath(c,a,ink)
  with local(c,separation/u,motion/u):colorpath(c,b,accent)
@lru_cache(maxsize=30)
def lockup(sz,variant=STYLE):
 name=typeset('Huekin',sz,512,-.036)
 l,t,r,b=name.ink
 h=round((b-t)*1.12*1000)/1000
 gap=sz*.193
 text_w=r-l
 width=h+gap+text_w
 return name,h,width,-width/2+h/2,width/2-text_w/2
def brand(c,x,y,sz,ink=BERRY,accent=POP,variant=STYLE):
 name,h,w,m,n=lockup(sz,variant)
 mark(c,x+m,y,h,ink,accent,variant)
 with local(c,x+n,y):
  colorpath(c,name.path,ink)
 return w
if __name__=='__main__':
 p=Plate(1240,880);c=p.c;canvas(c,BOOK)
 for i in range(10):
  x=215+373*(i%5);y=173+416*(i//5)
  mark(c,x,y,218,BERRY,POP,i)
  mark(c,x-77,y+188,77,BERRY,BERRY,i)
  mark(c,x+3,y+188,38,BERRY,POP,i)
  write(c,str(i),25,x+86,y+185,BERRY)
 block(c,0,850,1920,1363,BERRY)
 brand(c,560,1090,182,BOOK,PINK)
 brand(c,1480,1090,103,PINK,POP,8)
 p.save('boards/signatures.jpg')
