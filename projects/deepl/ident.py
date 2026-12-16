"""Client and friend share three letters. Keep those printed during the turn."""
from crease import *

def leaf(c,a,b,q,sign=1,ca=NAVY,cb=BLUE):
 if q<=0:a.draw(c,ca);return
 if q>=1:b.draw(c,cb);return
 co=cos(pi*q);sn=sin(pi*q)
 if abs(co)<.006:return
 cur,col=(a,ca) if co>0 else (b,cb)
 x=lerp(a.x,b.x,q)+sign*sn*25
 y=lerp(a.y,b.y,q)-sn*18
 w=cur.w+20
 h=max(a.h,b.h)+44
 left=x-w/2*abs(co);right=x+w/2*abs(co)
 tilt=sn*.13*sign*co/abs(co)
 h1=h*(1+tilt);h2=h*(1-tilt)
 pts=[(left,y-h1/2),(right,y-h2/2),(right,y+h2/2),(left,y+h1/2)]
 m=poly_to_quad(cur.x-w/2,cur.y-h/2,cur.x+w/2,cur.y+h/2,pts)
 if m is None:return
 col0=mix(WHITE,DEEP,.35*sn)
 col1=mix(WHITE,SKY,.13*sn)
 c.save()
 poly(c,pts,grad((left,0),(right,0),[col0,col1] if tilt>0 else [col1,col0]))
 c.concat(m)
 cur.draw(c,mix(col,BLUE,.31*sn));c.restore()
def same(c,q,size=236,x=X,y=Y,variant=1):
 a=T('client',size,x,y)
 b=T('friend',size,x,y)
 if variant==0:
  prism(c,a.all,b.all,q,panels=6)
  return
 l,m,r=a.split('ien')
 L,M,R=b.split('ien')
 if q<=0:a.draw(c,NAVY);return
 if q>=1:b.draw(c,BLUE);return
 body=tween(m.box,M.box,q)
 v=sin(pi*q)
 if variant==1:
  prism(c,l,L,q,panels=2,depth=.25,lift=18,travel=-.17*size)
  prism(c,r,R,q,panels=1,depth=.25,lift=18,travel=.10*size)
  bridge(c,m,M,q,mix(NAVY,BLUE,q))
 elif variant==2:
  # Wave reaches the back letter a few moments later.
  p=roll(q,0,.8)
  z=roll(q,.2,1)
  prism(c,l,L,p,panels=1,depth=.14,lift=10,travel=-.06*size)
  prism(c,r,R,z,panels=1,depth=.17,lift=7,travel=.13*size)
  bridge(c,m,M,h(q),mix(NAVY,BLUE,h(q)))
 elif variant==4:
  leaf(c,l,L,roll(q,0,.92),-1)
  leaf(c,r,R,roll(q,.1,1))
  bridge(c,m,M,h(q),mix(NAVY,BLUE,h(q)))
 else:
  turn_ink(c,l,L,h(q),NAVY,BLUE,radius=85,skew=.21)
  turn_ink(c,r,R,h(q),NAVY,BLUE,radius=62,skew=.21,dirn=-1)
  bridge(c,m,M,h(q),mix(NAVY,BLUE,h(q)))
def test(c,pose):same(c,pose[0],variant=pose[1])

