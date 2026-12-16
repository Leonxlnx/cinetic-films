"""Question to target language. The two words changing on the left
share a typographic hinge. The D contains the I, and the bowl of o opens
along its underside to change to the n in the eleven o'clock position.
"""
from front import *
from permutation import bits

def branch(c,t):
 # Keep you while both of its neighbours change.
 A=focus();B=english()
 m=A.part('you');n=B.part('you')
 a=A.before('you');b=B.part('Do')
 g=gentle(t,304,344)
 left,y,right,d=tween(m.box,n.box,g)
 y-=21*bell(g);d-=21*bell(g)
 m.fit(c,(left,y,right,d),SKY)
 if t<319:
  k=1-e(t,299,319)
  dy=-(1-k)*67
  a.draw(c,WHITE,dx=left-m.box[0],dy=dy,sy=k,opacity=limit(k*2.7),anchor=(a.x,a.box[1]))
  rest=A.after('you')
  rest.draw(c,WHITE,dx=right-m.box[2],dy=dy,sy=k,opacity=limit(k*2.7),anchor=(rest.x,a.box[1]))
 if t>312:
  # Do joins the same "you" on the left. The sentence arrives in two breaths.
  q=roll(t,312,337)
  b.draw(c,WHITE,dx=left-n.box[0],dy=45*(1-q),sy=sin(q*pi/2),opacity=min(1.,q*2.3))
 if t>319:
  c.save();c.translate(right-n.box[2],0)
  for m,start,span in ((B.part('have a'),319,25),(B.part('minute?'),325,24)):
   local_roll(c,m,t,start,start+span)
  c.restore()

def local_roll(c,m,t,a,b):
 if t<=a:return
 if t>=b:m.draw(c,WHITE);return
 q=u(t,a,b)
 def rise(x,y):
  local=(x-m.box[0])/m.w
  p=np.clip((q-.23*local)/.77,0,1)
  d=(1-p)**3*(1+3*p)
  r=1-np.cos(pi*.5*d)
  return x,m.box[3]-(m.box[3]-y)*(1-r)+12*d
 z=mapto(m,rise,step=3.)
 brush=rake(lerp(m.box[0]-155,m.box[2]+192,roll(t,a,b)),Y,169,WHITE,SKY,0xffcbecff,.24)
 draw(c,z,brush)
def nothing(c,t):
 # The briefest still point of the English question is immediately after a.
 line=english()
 l,n,r=line.split('you')
 wave=lerp(n.x-212,n.x+224,e(t,361,397))
 n.draw(c,rake(wave,Y,133,SKY,SKY,WHITE,.22))
 l.draw(c,WHITE);r.draw(c,WHITE)
def segments(m):
 result=[]
 for v,p in m.path:
  if v==sk.Path.kClose_Verb:continue
  if v!=sk.Path.kMove_Verb:p=p[1:]
  result.append([((z.x()-m.box[0])/m.w,(z.y()-m.box[1])/m.h) for z in p])
 return result
def trace_marks(keys,run,n=24):
 seq=[]
 p=run[keys[0]][-1]
 seq.append(p)
 for i in keys[1:]:
  curve=run[i]
  for g in range(1,1+16):
   v=[p]+curve
   while len(v)>1:v=[tween(r,s,g/16) for r,s in zip(v,v[1:])]
   seq.append(v[0])
  p=curve[-1]
 seq=np.array(seq)
 a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seq,axis=0),axis=1))]
 b=np.linspace(0,a[-1],n+1)
 return np.column_stack([np.interp(b,a,v) for v in seq.T])[:-1]
@lru_cache(maxsize=1)
def contours():
 # Introduce one zero-width incision joining the two bottom extrema of the o.
 # Outer edge, right stem, inside of the shoulder, then left stem.
 o=segments(english().part('o'))
 n=segments(german().part('n'))
 assert len(o)==26 and len(n)==20
 source=([0,1,2,3],[3,4,5,6],[6,7,8,9],[9,10,11,12],[12,13],
         [13,14,15,16],[16,17,18,19],[19,20,21,22],[22,23,24,25],[25,0])
 target=([2,3],[3,4,5,6,7,8],[8,9,10,11],[11,12],[12,13],
         [13,14],[14,15,16],[16,17,18,19],[19,1],[1,2])
 return tuple(np.vstack([trace_marks(k,m,36) for k in seq]) for seq,m in ((source,o),(target,n)))

def alter_do(c,t,col):
 A=english();B=german()
 D=A.part('D');I=B.part('I')
 o=A.part('o');n=B.part('n')
 if t<=400:A.part('Do').draw(c,col);return
 if t>=429:B.part('In').draw(c,col);return
 bowl,stem=bits(D)
 p=gentle(t,400,426)
 q=gentle(t,404,429)
 # Fit the bowl about its left attachment. The wedge passes behind the
 # surviving stem as the latter glides to its final position.
 pL=tween(stem.box,I.box,p)
 left=pL[0]+(bowl.box[0]-D.box[0])*(1-p)
 right=lerp(bowl.box[2],I.box[2],p)
 bowl.fit(c,(left,pL[1],right,pL[3]),col,opacity=1-e(p,.83,1))
 bridge(c,stem,I,p,col)
 if q<=0:o.draw(c,col)
 elif q>=1:n.draw(c,col)
 else:
  l,y,r,d=tween(o.box,n.box,q)
  A0,A1=contours()
  xy=A0+(A1-A0)*q
  xy[:,0]=l+xy[:,0]*(r-l)
  xy[:,1]=y+xy[:,1]*(d-y)
  p=sk.Path();p.addPoly(list(map(tuple,xy)),True)
  draw(c,p,col)

def translation(c,t,variant=0):
 A=english();B=german()
 dark=t<427
 if dark:c.drawPaint(paint(NAVY))
 col=WHITE if dark else NAVY
 focus_col=SKY if dark else BLUE
 alter_do(c,t,col)
 a=A.part('you');b=B.part('German,')
 # Both title beginnings share a left bearing. The old clause clears
 # the wider target just before the new clause unfolds from its outside.
 p=e(t,405,426)
 if variant==0:
  q0=cos(pi*p)
  m=a if q0>0 else b
  if abs(q0)>.004:
   m.draw(c,focus_col,dy=11*sin(pi*p),sy=abs(q0),anchor=(m.x,m.y))
 elif variant==1:
  flip=e(t,402,429)
  v=abs(cos(pi*flip))
  m=a if flip<.5 else b
  m.draw(c,focus_col,dy=-9*sin(pi*flip),sx=v,sy=1+.09*sin(pi*p),anchor=(m.box[0],m.y))
 elif variant==2:
  if p<.5:page(c,a,1-2*p,a.box[0],1,focus_col,WHITE,slant=.12,lift=-26)
  else:page(c,b,2*p-1,b.box[0],1,focus_col,WHITE,slant=.12,lift=-26)
 elif variant==3:
  q=e(t,402,426)
  upper=min(a.box[1],b.box[1])-17
  lower=max(a.box[3],b.box[3])+18
  c.save();clip(c,260,upper,1130,lower,True)
  d=lower-upper
  a.draw(c,focus_col,dy=q*d)
  b.draw(c,focus_col,dy=(q-1)*d)
  c.restore()
 if t<418:
  for i,m in enumerate((A.part('have a'),A.part('minute?'))):
   s=1-e(t,397+3*i,414+3*i)
   m.draw(c,col,dy=47*(1-s),sy=1-.6*(1-s),opacity=s)
 if t>417:
  for m,start,end in [(B.part('it'),417,438),(B.part('depends.'),422,451)]:
   k=roll(t,start,end)
   if k>0:
    m.draw(c,col,dy=-46*(1-k),sy=1-.37*(1-k),opacity=limit(k*2))
def frame(c,t,trial=0):
 if t<299:
  c.drawPaint(paint(NAVY));intro_dark(c,t)
 elif t<357:
  c.drawPaint(paint(NAVY));branch(c,t)
 elif t<397:
  c.drawPaint(paint(NAVY));nothing(c,t)
 elif t<453:translation(c,t,trial)
 else:language(c,t)

