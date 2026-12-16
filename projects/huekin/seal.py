"""The fixed S and May 16 bridge the example and the invitation."""
from delivery import *
SIZE=144
def invitation():return display(P19,144,475,-.02)
def personal(c,f,col=BLANC):
 prior=date_title()
 g=invitation()
 x0=prior.piece('May 16').anchor()[0]-g.piece('May 16').anchor()[0]
 q=move(f,2425,2467,1.35)
 x=960+x0*(1-q)
 y=Y_DATE+(540-Y_DATE)*q
 z=1+.206*q
 with local(c,x,y,z):
  if f>=2442:return colorpath(c,g.p,col)
  delta=prior.piece('S').anchor()[0]-g.piece('S').anchor()[0]-x0
  with local(c,delta*(1-s(f,2418,2436)),0):colorpath(c,g.piece('S').path,col)
  colorpath(c,g.piece('May 16.' if f>=2427 else 'May 16').path,col)
  # Flip the old name in a single reading group. The S and the actual date
  # never leave their shared coordinates.
  for a,b,start in [('unday,','ee you',2418)]:
   t=move(f,start,start+18,1.42)
   new=g.piece(b);old=prior.piece(a)
   l,t0,r,base=min(old.ink[0]-x0,new.ink[0])-2,g.top-3,max(old.ink[2]-x0,new.ink[2])+3,g.bottom+3
   with clip(c,(l,t0,r,base)):
    if t<1:
     with local(c,-x0,-172*t):colorpath(c,old.path,col,blur=5*hump(f,start,start+15))
    if t>0:
     with local(c,0,172*(1-t)):colorpath(c,new.path,col,blur=5*hump(f,start+2,start+17))
def departure(c,f,arch_height=94):
 # The new date field expands from its center. The sign itself parts on
 # either side and the wording leaves along with the support it sat on.
 canvas(c,OTHER.field)
 up=move(f,2409,2428,1.58)
 if up<1:
  arch_y=arch_height*hump(f,2409,2426)
  dy=-500*up
  # Corner tangent matches the last curve at the entrance.
  with local(c,0,dy):
   edge=path((-1,-2-dy),(1921,-2-dy),(1921,460),
    (1440,460-arch_y,480,460-arch_y,-1,460))
   colorpath(c,edge,PEAR)
   lettering_lock(c,960,92,59,DUSK,PEAR,1-.58*move(f,2351,2418))
   title(c,2,f,OTHER,True)
 sides=move(f,2411,2428,1.48)
 if sides<1:
  with local(c,418*sides,0):
   right_arrow(c,f,OTHER,True)
   inline(c,'Entrance',59,1686,936,OTHER.ink,487,-.023,body=57)
  with local(c,-418*sides,0):
   entrance_mark(c,241,675,317,OTHER.ink,OTHER.field,1)
   inline(c,'Studios',57,241,936,OTHER.ink,489,-.021)
 low=move(f,2409,2425,1.44)
 if low<1:inline(c,GALLERY,57,960,936+185*low,OTHER.ink,493,-.017)
 if f<2418:date_title().ink(c,960,Y_DATE,BLANC)
 else:personal(c,f)
def full_bleed(c,f):
 if f<2409:return second_sign(c,f)
 departure(c,f)
def seal_positions(f,sz=SIZE):
 name,h,w,m,n=lockup(sz)
 # The same two hand-cut shapes pass from wall-sized masks to their final
 # dimensions. Both portions of the name stay inside their visible bounds.
 u=move(f,2440,2510,1.65)
 a=move(f,2462,2545,1.42)
 b=move(f,2542,2586,1.61)
 t=move(f,2562,2599,1.58)
 # Match the exact scaled letterpress mark. Scale follows a log curve to
 # let the large mass release first and the small features arrive last.
 k=blend(3860,1970,a)
 z=exp(blend(log(k),log(h),b))
 sep=1349*(1-u)
 r=260*(1-u)
 return z,sep,r,960+m*t,540,t
def pair_shapes(f):
 z,sep,r,x,y,t=seal_positions(f)
 a,b=symbol(STYLE)
 return affine(a,x-sep,y-r,z/100,0,(50,50)),affine(b,x+sep,y+r,z/100,0,(50,50))
def hush(c,f):
 col=glide(OTHER.field,BERRY,move(f,2452,2503,1.33))
 canvases=[Pair(BERRY,BOOK),Pair(BERRY,PINK)]
 def words(v):
  if f>=2548:return
  personal(c,f,v)
 cutout(c,Pair(BLANC,col),list(zip(pair_shapes(f),canvases)),words)
def wordmark(c,f,variant=1):
 z,sep,r,x,y,t=seal_positions(f)
 name,h,w,m,n=lockup(SIZE)
 canvas(c,BERRY)
 mark(c,x,y,z,BOOK,PINK)
 # The measured name comes into focus to the right of the moving squared stem.
 if f>2574:
  L,T,R,B=name.ink
  gap=SIZE*.193
  ox=x+z*.5+gap
  q=move(f,2574,2603,1.46)
  if variant==0:
   with clip(c,(ox-8,467,ox+456,598)):
    with local(c,ox-L,540+118*(1-q)):colorpath(c,name.path,BOOK,1,blur=5*(1-q))
  elif variant==1:
   with local(c,ox-L,540+39*(1-q)):
    colorpath(c,name.path,BOOK,s(f,2576,2595),blur=8*(1-q))
  else:
   with clip(c,(ox-8,467,ox+456,598)):
    with local(c,ox-L,540):
     for i,piece in enumerate(name.clusters):
      k=1-move(f,2575+i*1.72,2594+i*1.8,1.45)
      with local(c,0,130*k):colorpath(c,piece.path,BOOK,1,blur=k*4)
def seals(c,f):
 if f<2548:return finale(c,f)
 wordmark(c,f%3000,f//3000)
def finale(c,f):
 if f<2409:argument(c,f)
 elif f<2440:full_bleed(c,f)
 elif f<2548:hush(c,f)
 else:wordmark(c,f)
