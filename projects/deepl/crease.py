"""Paper turns, letterpress reveals and optical bends.

The bends below operate on the lettering's actual contours. All distances refer
to the film frame, so exposure samples, art boards and print tests agree.
"""
from paper import *

_flat={}
def outlines(a,step=5.0):
 k=(a.path.getGenerationID(),step)
 if k in _flat:return _flat[k]
 polys=[];points=[]
 for v,b in a.path:
  if v==sk.Path.kMove_Verb:
   if len(points)>2:polys.append(points)
   points=[(b[0].x(),b[0].y())]
  elif v==sk.Path.kClose_Verb:
   if len(points)>2:polys.append(points)
   points=[]
  elif v in (sk.Path.kLine_Verb,sk.Path.kQuad_Verb,sk.Path.kCubic_Verb):
   xy=[(p.x(),p.y()) for p in b]
   length=sum(math.hypot(*[v-u for u,v in zip(A,B)]) for A,B in zip(xy,xy[1:]))
   N=max(1,math.ceil(length/step))
   if len(xy)>2:N=max(N,5)
   for i in range(1,N+1):
    p=xy
    while len(p)>1:p=[tween(r,s,i/N) for r,s in zip(p,p[1:])]
    points.append(p[0])
 if len(points)>2:polys.append(points)
 points=np.concatenate(polys,axis=0).astype(np.float32)
 cuts=np.cumsum([len(xy) for xy in polys]).tolist()
 if len(_flat)>320:_flat.clear()
 _flat[k]=points[:,0],points[:,1],cuts,a.path
 return _flat[k]

def mapto(a,fn,step=5.):
 x,y,cuts,_=outlines(a,step)
 u,v=fn(x,y)
 pts=np.column_stack([u,v]).tolist()
 p=sk.Path()
 j=0
 for i in cuts:
  p.addPoly([tuple(z) for z in pts[j:i]],True);j=i
 p.setFillType(a.path.getFillType())
 return p

def crease_warp(a,x,y,radius,skew,amount=.87,height=0,step=4.2):
 # Compression toward the ridge and a small parallax deflection at its crown.
 def deform(u,v):
  w=u-x+skew*(v-y)
  m=np.maximum(0,1-np.abs(w/radius))
  bend=m*m*(3-2*m)
  dv=height*bend
  return u-amount*w*bend-skew*dv,v+dv
 return mapto(a,deform,step)

def edge(c,x,y,skew,side,bounds=(-40,-40,1960,1120),gap=0,aa=True):
 l,t,r,b=bounds
 xt=x-skew*(t-y)
 xb=x-skew*(b-y)
 if side<0:pts=[(l,t),(xt-gap,t),(xb-gap,b),(l,b)]
 else:pts=[(xt+gap,t),(r,t),(r,b),(xb+gap,b)]
 c.clipPath(path(pts),doAntiAlias=aa)

def sweep_color(x,y,skew,radius,colors,places):
 q=radius/(1+skew**2)
 return grad((x-q,y-skew*q),(x+q,y+skew*q),colors,places)
def pass_letter(c,letter,x,y,radius,skew,col,side,bounds,hot=SKY,height=-6):
 l,t,r,b=letter.box
 left=l-x+min(skew*(t-y),skew*(b-y))
 right=r-x+max(skew*(t-y),skew*(b-y))
 if side*left>radius and side*right>radius:letter.draw(c,col);return
 if side*left<0 and side*right<0:return
 p=crease_warp(letter,x,y,radius,skew,.88,height)
 c.save();edge(c,x,y,skew,side,bounds)
 colors=(col,col,mix(col,hot,.3),hot,mix(col,hot,.05),col,col)
 brush=sweep_color(x,y,skew,radius,colors,(0,.14,.39,.485,.585,.72,1))
 c.drawPath(p,brush)
 c.restore()

def turn_ink(c,a,b,q,ca=NAVY,cb=NAVY,radius=86,skew=.28,dirn=1,hot=SKY,height=-8,shade=0):
 if q<=0:a.draw(c,ca);return
 if q>=1:b.draw(c,cb);return
 l=min(a.box[0],b.box[0]);r=max(a.box[2],b.box[2])
 t=min(a.box[1],b.box[1]);bt=max(a.box[3],b.box[3]);y=(t+bt)/2
 pad=radius+abs(skew)*(bt-t)/2+1
 x=lerp(l-pad,r+pad,q if dirn>0 else 1-q)
 bounds=(l-pad-300,t-pad-100,r+pad+300,bt+pad+100)
 if shade>0:
  g=sweep_color(x,y,skew,radius,
    [alpha(DEEP,0),alpha(DEEP,shade),alpha(WHITE,0),alpha(WHITE,0)],[0,.43,.48,1])
  c.save()
  clip(c,l-80,t-100,r+80,bt+100)
  rect(c,l-80,t-100,r+80,bt+100,g);c.restore()
 pass_letter(c,a,x,y,radius,skew,ca,dirn,bounds,hot,height)
 pass_letter(c,b,x,y,radius,skew,cb,-dirn,bounds,hot,height)

def reveal(c,word,t,a,b,col=NAVY,dy=35,rise=.14,opacity=1,reverse=False,skew=0):
 # The mask belongs to the slot. The glyphs start slightly foreshortened.
 q=roll(t,a,b)
 if q<=0 or opacity<=0:return
 if q>=1:word.draw(c,col,opacity=opacity);return
 l,y,r,d=word.box
 k=1-q
 c.save()
 if reverse:clip(c,l-12,y-5,r+12,lerp(y-5,d+5,gentle(t,a,a+(b-a)*.7)),True)
 else:clip(c,l-12,y+word.h*k*.15-4,r+12,d+5,True)
 if skew:
  c.translate(word.x,d);c.skew(skew*k,0);c.translate(-word.x,-d)
 word.draw(c,col,dy=dy*k,opacity=opacity*min(1,q*2.7),sy=1-rise*k,anchor=(word.x,d))
 c.restore()

def flit(c,line,t,starts,duration=19,colors=None,distance=80,hint=None):
 if colors is None:colors=[NAVY]*len(line.words)
 elif isinstance(colors,int):colors=[colors]*len(line.words)
 for i,(m,a,col) in enumerate(zip(line.words,starts,colors)):
  if hint:col=mix(hint,col,e(t,a+2,a+duration*.88))
  reveal(c,m,t,a,a+duration,col,dy=distance,rise=.4)

def hinge(c,a,b,q,ca=NAVY,cb=BLUE,pivot='mid',light=SKY,forward=True):
 """Turn the same baseline through a horizontal fold. Endpoints keep exact outlines."""
 if q<=0:a.draw(c,ca);return
 if q>=1:b.draw(c,cb);return
 a0=pi*q; cs=cos(a0); sn=sin(a0)
 m,col=(a,ca) if cs>0 else (b,cb)
 if abs(cs)<.008:return
 y=lerp(a.y,b.y,q);x=lerp(a.x,b.x,q)
 if pivot=='bottom':y=lerp(a.box[3],b.box[3],q)-m.h/2*abs(cs)
 if pivot=='top':y=lerp(a.box[1],b.box[1],q)+m.h/2*abs(cs)
 sh=.041*sn*(-1 if not forward else 1)
 c.save();c.translate(x,y)
 c.skew(sh,.011*sn);c.scale(1+sn*.036,abs(cs));c.translate(-m.x,-m.y)
 color=mix(col,light,.7*sn**5)
 bottom=mix(col,DEEP,.38*sn)
 brush=grad((m.x,m.box[1]),(m.x,m.box[3]),[color,col,bottom],(0,.63,1))
 m.draw(c,brush)
 c.restore()
def skew_plane(c,x,y,sx,sy,ux,uy):
 c.concat(sk.Matrix.MakeAll(sx,ux,x,uy,sy,y,0,0,1))
def roll_slots(c,line,t,start,end,col=NAVY,spread=.44,from_up=False,warm=BLUE):
 """Unroll individual letters from a low edge, respecting punctuation pairs."""
 l,top,r,bt=line.box;dy=-1 if from_up else 1
 for n,(i,m,_) in enumerate(line.chars):
  if i and line.txt[i] in '.,?!”':k=line.chars[n-1][1].x
  else:k=m.x
  f=(k-l)/(r-l)
  p=start+(end-start)*f*spread
  q=press(t,p,p+(end-start)*(1-spread))
  if q<=0:continue
  if q>=1:m.draw(c,col);continue
  tilt=(1-q)*pi/2
  restore=sin(tilt)
  # This is a face rolling into the baseline. Its visible /lit extent grows.
  c.save()
  clip(c,m.box[0]-25,top-4,m.box[2]+25,bt+4,True)
  sy=cos(tilt)
  c.translate(m.x,line.base);c.skew(-.11*restore,0);c.scale(1,sy)
  c.translate(-m.x,-line.base)
  m.draw(c,mix(col,warm,restore),dy=dy*.38*(1-q)*line.h,opacity=limit(q*5))
  c.restore()

def poly_to_quad(l,t,r,b,xy):
 m=sk.Matrix()
 ok=m.setPolyToPoly([(l,t),(r,t),(r,b),(l,b)],xy)
 if ok is False:return None
 return m
def prism(c,front,back,q,ca=NAVY,cb=BLUE,sheet=WHITE,panels=6,depth=.16,shade=.88,lift=18,travel=0,order=1):
 """A pleated anamorphosis with two printed faces per ridge.

 Each image occupies one set of faces. At either eye position all the opposing
 faces are edge-on. The projected ridge sees both images for only an instant.
 """
 if q<=0:front.draw(c,ca);return
 if q>=1:back.draw(c,cb);return
 A,B=front,back
 # A ray parallel to the crease direction sees zero width of the far face.
 total=sin(q*pi)
 basewidth=lerp(A.w,B.w,q)
 cx=lerp(A.x,B.x,q)+travel*total
 cy=lerp(A.y,B.y,q)-lift*total
 radius=basewidth*(1+depth*total)/2
 height=max(A.h,B.h)+75
 l,r=cx-radius,cx+radius
 n=panels
 # Spacing varies as the surface flexes. Keep the two endpoint prints exact.
 stops=[i/n+total*.014*sin(i*pi/n)*sin(2*pi*q+i*2.2) for i in range(n+1)]
 for i in range(n):
  lo=l+2*radius*stops[i];hi=l+2*radius*stops[i+1]
  tau=limit(q+.08*total*(.5-(i+.5)/n)*order)
  g=tau*pi/2
  f=cos(g)/(cos(g)+sin(g))
  inner=lerp(lo,hi,f)
  liftk=total*(.9+.1*sin(i*1.12+q*pi))
  ztop=cy-height/2
  zbt=cy+height/2
  lift1=height*.072*liftk
  # The ridge, not an arbitrary panel edge, receives the grazing highlight.
  line0=(ztop+lift1*.74,zbt-lift1*.18)
  line1=(ztop-lift1*1.04,zbt+lift1*.82)
  line2=(ztop+lift1*.74,zbt-lift1*.18)
  for face,ch,col,u0,u1,p0,p1 in [(0,A,ca,lo,inner,line0,line1),(1,B,cb,inner,hi,line1,line2)]:
   if u1-u0<.08:continue
   srcA=ch.box[0]+ch.w*i/n
   srcB=ch.box[0]+ch.w*(i+1)/n
   pts=[(u0,p0[0]),(u1,p1[0]),(u1,p1[1]),(u0,p0[1])]
   map_=poly_to_quad(srcA,ch.y-height/2,srcB,ch.y+height/2,pts)
   if map_ is None:continue
   shadow=shade*total
   if sheet:
    base=mix(sheet,SKY,.13*shadow)
    hot=mix(sheet,WHITE,.6*shadow)
    dark=mix(sheet,DEEP,.37*shadow)
    if face==0:colors=(mix(base,DEEP,.1*shadow),base,hot)
    else:colors=(mix(base,DEEP,.16*shadow),dark,mix(base,DEEP,.26*shadow))
    poly(c,pts,grad((u0,cy),(u1,cy),colors))
   c.save();c.clipPath(path(pts),doAntiAlias=True)
   c.concat(map_)
   hot=mix(col,SKY,.33*shadow)
   black=mix(col,NAVY,.55*shadow)
   g=grad((srcA,0),(srcB,0),[black,col,hot] if face==0 else [black,hot,col])
   ch.draw(c,g);c.restore()

def sheet_turn(c,progress,draw_old,draw_new,background=WHITE,tint=ICE,reverse=False,skew=.21,guide=0):
 """Opposed moving edges, like two pieces of paper changing places.
 Both callbacks draw their own ground with drawPaint or through the clip.
 """
 if progress<=0:draw_old(c);return
 if progress>=1:draw_new(c);return
 dirn=-1 if reverse else 1
 q=1-progress if reverse else progress
 x=lerp(-330,2250,q);r=118
 draw_old(c)
 c.save();edge(c,x,Y,skew,-dirn,(-500,-600,2430,1780));draw_new(c);c.restore()
 # A single soft cut shadow cast into the leaving face.
 xx=x+dirn*r*.31
 edge_a=sweep_color(xx,Y,skew*1.,r,
   [alpha(NAVY,0),alpha(NAVY,0),alpha(NAVY,.095),alpha(NAVY,.017),alpha(NAVY,0)],
   (0,.336,.348,.54,1))
 rect(c,-10,-10,W+10,H+10,edge_a)
 if guide>0:
  p=sweep_color(x,Y,skew,65,[alpha(tint,0),alpha(tint,guide),alpha(tint,0)],(0,.485,1))
  rect(c,0,0,W,H,p)

