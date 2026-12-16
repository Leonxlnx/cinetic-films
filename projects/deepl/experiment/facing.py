"""The chosen address gives way to the formality selector."""
from turnback import *
def inked(c,t,p,paper,txt,mark):
 draw(c,p,paper)
 c.save();c.clipPath(p,doAntiAlias=True)
 live(c,t,txt,mark)
 c.restore()
def newpage(c,t,n):
 # Finish the turn on the word your before the musical reply hands it to
 # the other person. The colors move with the ink, including inside the i.
 l,r,p,q=axis(t)
 rect(c,-2,-2,W+2,H+2,BLUE)
 end=live(c,t,WHITE,WHITE)
 bx,by,bx1,by1=control(t)
 if n==1:
  release=gentle(t,918,953)
  y=lerp(H+57,-74,release)
  k=bell(release)
  z=Y+Y*.4
  field=path([(-24,y+224*k),(425,y+226*k,684,y-135*k,1002,y-135*k),
      (1316,y-135*k,1649,y+218*k,W+24,y+218*k),(W+24,H+35),(-24,H+35)])
  end0,end1=936,959
 elif n==2:
  release=gentle(t,919,950)
  y=lerp(-38,H+57,release)
  k=bell(release)
  field=path([(-8,-30),(W+8,-30),(W+8,y-216*k),
   (1634,y-217*k,1301,y+114*k,1010,y+114*k),(803,y+114*k,361,y-218*k,-8,y-219*k)])
  end0,end1=933,956
 elif n==3:
  release=gentle(t,922,953)
  k=bell(release)
  x=lerp(947,-47,release);x1=lerp(988,W+36,release)
  field=windowed(x,x1,-k*1.6,k*1.56)
  end0,end1=935,958
 elif n==4:
  release=gentle(t,920,951)
  k=bell(release)
  x=lerp(-111,W+96,release)
  field=path([(-4,-4),(x-84*k,-4),(x+186*k,461,x+171*k,738,x-199*k,H+8),(-4,H+8)])
  end0,end1=933,956
 if t>918:inked(c,t,field,WHITE,NAVY,BLUE)
 f=gentle(t,end0,end1)
 g=gentle(t,end0+3,end1)
 # Follow the upper and lower edges in. End the last few pixels inside
 # the real control over which ink of its own is about to be lifted.
 ax=lerp(l,bx+5,f);dx=lerp(r,bx1-5,g)
 ay=lerp(-18,by+5,f);dy=lerp(H+18,by1-5,g)
 if f<1 or g<1:
  if f<=0:shape=windowed(l,r,bell(p),bell(q))
  else:
   rad=lerp(0,8,f)
   shape=sk.Path()
   shape.addRoundRect(sk.Rect.MakeLTRB(ax,ay,dx,dy),rad,rad)
  inked(c,t,shape,PRESS_SELECTED,BLUE,BLUE)
 if end is not None:original.formal_lift(c,t,end)
 if t>=933:original.formal_then_familiar(c,t)
def frame(c,t,n=1):
 if n==0 or t<793 or t>=982:assembly.frame(c,t);return
 if t<833:hold(c,t);return
 if t<863.5:run(c,t);return
 if t<891:roll_open(c,t,2);return
 newpage(c,t,n)

