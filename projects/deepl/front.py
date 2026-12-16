"""A change in tone starts the same word on its journey.

The first line grows from the rightmost ink of the name. A passing curl
reserves only the space needed by the part of the verb already unrolled.
"""
from overture import *
import glaze

def front_map(start,end,w,t,sweep=.61):
 # Integrate the visible width along a surface passing from edge-on to flat.
 # F'(x) = 1 - smoothstep((x-x0)/d).
 p=(t-start)/(end-start)
 d=w*(1-sweep)/sweep
 x0=w*p/sweep-d
 x1=x0+d
 def flat(x):
  k=(x-x0)/d
  z=np.clip(k,0,1)
  return x-d*(z**3-.5*z**4+np.maximum(0,k-1))
 z0=flat(0.)
 return x0,d,float(flat(w)-z0),z0

def ribbon(c,m,t,a,b,col=BLUE,sweep=.61,rise=33,gloss=SKY):
 l,top,r,under=m.box
 if t<=a:return
 if t>=b:m.draw(c,col);return
 x0,d,w,z0=front_map(a,b,m.w,t,sweep)
 if w<.12:return
 def curve(x,y):
  local=x-l
  k=(local-x0)/d
  z=np.clip(k,0,1)
  right=local-d*(z**3-.5*z**4+np.maximum(0,k-1))-z0
  fold=z*z*(3-2*z)
  bend=np.sin(fold*pi)
  return (l+right, m.y+(y-m.y)*(1-.29*fold)+rise*fold+.21*rise*bend)
 p=mapto(m,curve,step=3.)
 g=grad((l+x0-z0,0),(l+x0-z0+d*.5,0),[col,mix(col,BLUE,.14),BLUE,gloss,DEEP],[0,.44,.74,.91,1])
 draw(c,p,g)

def name(c,t,variant=0):
 A=promise()
 title=A.before('translates');verb=A.part('translates');full=A.after('translates')
 m0=A.part('your');m1=A.part('words.')
 t1=12;t2=53
 q=gentle(t,t1,t2)
 r=gentle(t,37,77)
 scale0=1+.419*(1-q)+.107*(1-r)
 scale0*=1-.038*(1-press(t,-5,18))
 weight=bump(t,-1,5,14)
 if weight>0:
  c.save()
  scale_at(c,X,Y,1+.006*weight,1-.041*weight)
  c.translate(0,3.8*weight)
 # Angular exposure of the new word, measured from its first printed edge.
 f=front_map(t1,t2,verb.w,t,.506)
 w0=f[2]
 space0=(verb.box[0]-title.box[2])*e(t,t1,t1+12)
 space1=(m0.box[0]-verb.box[2])*e(t,39,52)
 w1=full.w
 k=roll(t,38,78)
 if variant==0:
  f1=front_map(38,76,full.w,t,.46)
  w1=f1[2]
 else:w1*=k
 l=X-(title.w+space0+w0+space1+w1)/2
 c.save();scale_at(c,X,Y,scale0)
 x=l
 p=rake(lerp(title.box[0]-187,title.box[2]+198,roll(t,-3,27)),Y,148,NAVY,NAVY,BLUE,.28)
 # The name catches the light while the verb is being inked.
 title.draw(c,p,dx=x-title.box[0])
 x+=title.w+space0
 c.save();c.translate(x-verb.box[0],0)
 ribbon(c,verb,t,t1,t2,BLUE,.506,30)
 c.restore()
 x+=w0+space1
 if t>38:
  c.save();c.translate(x-full.box[0],0)
  if variant==0:ribbon(c,full,t,38,76,NAVY,.46,-36)
  else:
   kN=e(t,38,69)
   r=1-kN
   c.translate(full.box[0],Y);c.scale(k,1)
   c.translate(-full.box[0],-Y)
   for j,m in enumerate((m0,m1)):
    k0=roll(t,39+j*6,67+j*11)
    if k0<=0:continue
    def lift(x,y):
     h0=np.clip((x-m.box[0])/m.w,0,1)
     phase=np.clip(k0-.2*np.sin(pi*k0)*h0,0,1)
     incline=(1-phase)*pi*.5
     return x,m.box[3]+(y-m.box[3])*np.cos(incline)+21*np.sin(incline)
    if k0<1:
     p=mapto(m,lift,3.8)
     draw(c,p,mix(BLUE,NAVY,k0))
    else:m.draw(c,NAVY)
  c.restore()
 c.restore()
 if weight>0:c.restore()
def page(c,m,k,pivot,sign,shade=NAVY,peak=SKY,lift=0,slant=0,depth=.82,opacity=1):
 """A printed unit turning in projection about a vertical crease."""
 if k<=.00005:return
 opacity*=e(k,0,.048)
 if k>=1:m.draw(c,shade,opacity=opacity);return
 q=sin(k*pi*.5);skew=slant*(1-q)
 z=sqrt(max(0.,1-q*q))*depth/1510.
 def pos(x,y):
  fast=y-Y
  w=sign*(x-pivot+skew*fast)
  p=1./(1.+w*z)
  return pivot+p*(q*w*sign-fast*skew),Y+fast*p+lift*(1-q)
 l,top,r,bt=m.box
 xy=[pos(l,top),pos(r,top),pos(r,bt),pos(l,bt)]
 P=poly_to_quad(l,top,r,bt,xy)
 if P is None:return
 tone=mix(shade,peak,.5*(1-q)**1.4)
 under=mix(shade,DEEP,.43*(1-q))
 if shade==WHITE:under=mix(shade,SKY,.46*(1-q))
 c.save();c.concat(P)
 g=grad((l,0),(r,0),[tone,shade,under] if sign>0 else [under,shade,tone],[0,.42,1])
 m.draw(c,g,opacity=opacity)
 c.restore()
def selected(c,t,variant=0):
 A=promise();B=pick()
 L,a,R=A.split('you');b=B.part('You')
 shift=gentle(t,124,172)
 lift=bell(shift);s=1+.227*lift
 x=lerp(a.x,b.x,shift);y=lerp(a.y,b.y,shift)
 def bbox(k1,k2):
  return enlarged(tween(k1.box,k2.box,shift),x,y,s,-29*lift)
 ay=A.part('y');by=B.part('Y')
 ao=A.part('ou');bo=B.part('ou')
 ybounds=bbox(ay,by);oubounds=bbox(ao,bo)
 l=ybounds[0];right=oubounds[2]
 top=min(oubounds[1],ybounds[1]);bt=max(oubounds[3],ybounds[3])
 # Turn the rest of the line away at the same edges as the selection.
 for side,m,q,dx in [(-1,L,1-e(t,122,142),l-a.box[0]),(1,R,1-e(t,123,140),right-a.box[2])]:
  c.save();c.translate(dx if side>0 else min(0,dx),0)
  if variant==0:
   pivot=m.box[2] if side<0 else m.box[0]
   page(c,m,q,pivot,side,NAVY,SKY,lift=12*side,slant=.08,depth=.86)
  else:
   m.draw(c,mix(NAVY,BLUE,1-q),dy=(1-q)*side*73,sy=cos((1-q)*pi/2),opacity=min(1.,q*1.61))
  c.restore()
 peel=e(t,124,149)
 if peel<1:rect(c,l-7.32,top-12,lerp(right+7.32,l-7.32,peel),bt+12,PRESS_SELECTED,3.48)
 change=gentle(t,129,160)
 color=mix(BLUE,NAVY,e(t,143,169))
 capital(c,ybounds,change,color)
 ao.fit(c,oubounds,color)
 # As the first word reaches its new height, the new verb comes off the press.
 if t>140:
  m=B.after('You')
  dx=max(0,right-b.box[2])
  c.save();c.translate(dx,0)
  if variant==0:
   for j,(a0,p) in enumerate(zip((140,148,156),B.words[1:])):
    q=roll(t,a0,a0+25)
    page(c,p,q,p.box[0],1,BLUE if j==2 else NAVY,SKY,lift=-31,slant=-.09,depth=.38)
  else:
   for j,(a0,p) in enumerate(zip((143,152,162),B.words[1:])):
    reveal(c,p,t,a0,a0+23,BLUE if j==2 else NAVY,dy=60,rise=.41,reverse=True)
  c.restore()
def edge_phase(t):
 q=gentle(t,207,249)
 x=lerp(2354,-370,q)
 return q,x,.196+.085*bell(q)
def press_pass(c,t,dark):
 A=pick();B=focus()
 a=A.part('You');b=B.part('you')
 q=gentle(t,220,260)
 p=e(t,218,237)
 gap=A.after('You').box[0]-a.box[2]
 x=lerp(a.x,b.x,q);y=lerp(a.y,b.y,q)
 size=1+.161*bell(q)
 lo=enlarged(tween(A.part('Y').box,B.part('y').box,q),x,y,size,-17*bell(q))
 tail=enlarged(tween(A.part('ou').box,B.part('ou').box,q),x,y,size,-17*bell(q))
 accent=SKY if dark else BLUE
 ground=WHITE if dark else NAVY
 col=mix(ground,accent,e(t,221,240))
 if t<238:
  m=A.after('You');pivot=m.box[2]
  # Old pair folds into the far edge. Negative and positive use the same print.
  if p>0:
   old=A.range(4,A.txt.index('tone.'))
   page(c,old,1-p,pivot,-1,ground,SKY,slant=.17,depth=.25)
   page(c,A.part('tone.'),1-p,pivot,-1,WHITE if dark else BLUE,SKY,slant=.17,depth=.25)
  else:
   m0=A.range(4,A.txt.index('tone.'))
   m0.draw(c,ground)
   m=A.part('tone.')
   wave=lerp(m.box[0]-120,m.box[2]+120,e(t,191,218))
   def lift(a1,b1):
    w=np.clip(np.abs(a1-wave)/141,0,1)
    return a1,b1-(1-w*w*(3-2*w))*10.3
   g=rake(wave,Y,133,BLUE,BLUE,0xff51bcff,.2)
   if t<=191 or t>=218:m.draw(c,WHITE if dark else BLUE)
   else:draw(c,mapto(m,lift),WHITE if dark else g)
 # The writer's You returns to the quoted word, using the same two contours.
 capital(c,lo,1-gentle(t,221,251),col)
 A.part('ou').fit(c,tail,col)
 if t>229:
  k=roll(t,229,260)
  c.save();c.translate(lo[0]-b.box[0],0)
  m=B.part('Take')
  page(c,m,k,m.box[2],-1,ground,SKY,slant=.09,depth=.6)
  c.restore()
 if t>236:
  k=roll(t,236,254)
  B.part('“').draw(c,ground,dx=lo[0]-b.box[0],opacity=k)
  B.after('you').draw(c,ground,dx=tail[2]-b.box[2],opacity=k)
def tide(c,t,mode=0):
 q,x,k=edge_phase(t)
 if q==0:press_pass(c,t,False);return
 if q==1:
  c.drawPaint(paint(NAVY));press_pass(c,t,True);return
 press_pass(c,t,False)
 c.save()
 if mode==0:edge(c,x,Y,k,1,(-1160,-400,3540,1490),aa=True)
 else:
  width=bell(q)*173
  pts=[(x+k*570,-30),(x+width,Y-165,x-width*.22,Y+95,x-k*570,H+30),(2330,H+30),(2630,-30)]
  c.clipPath(path(pts),doAntiAlias=True)
 c.drawPaint(paint(NAVY))
 press_pass(c,t,True)
 c.restore()
 if mode==0:
  glaze.standard(c,x,Y,k,184,[alpha(NAVY,0),alpha(NAVY,.128),alpha(BLUE,0),alpha(BLUE,.43),alpha(NAVY,0)],
                [0,.475,.495,.503,1])
def frame(c,t,variant=0):
 if t<79:
  if variant==0:
   from curl import name as open_sheet
   open_sheet(c,t,5)
  else:name(c,t,variant)
 elif t<117:first(c,t)
 elif t<188:selected(c,t,variant)
 elif t<260:tide(c,t,variant)
 elif t<318:
  c.drawPaint(paint(NAVY));intro_dark(c,t)
 else:
  from overture import frame as original
  original(c,t)

