"""The pronoun remains present through four changes of scale, case and speaker."""
from controls import *

def promise():return T('DeepL Pro translates your words.',110)
def pick():return T('You pick the tone.',160)
def focus():return T('Take “you”.',162)
def english():return T(ORIGINAL,144)
def german():return T('In German, it depends.',131)
def center_run(c,source,target,ratio=1,x=X,y=Y):
 c.translate(x,y);c.scale(ratio,ratio);c.translate(-source.x,-source.y)

def rolled_width(w,q,r):
 if q<=0:return 0
 if q>=1:return w
 start=lerp(-r,w,q)
 return max(0.,start+r*sin(min(pi/2,(w-start)/r)))
def opening_edge(c,m,q,col=NAVY,radius=68,flip=False,hot=SKY):
 # As an edge arrives, the next print comes into view. The oblique foreshortening
 # affects only the material currently turning through the final 90 degrees.
 if q<=0:return
 if q>=1:m.draw(c,col);return
 l,t,r,b=m.box
 w=m.w
 radius=min(w*.62,radius)
 p=lerp(-radius,w,q)
 def project(x,y):
  local=r-x if flip else x-l
  a=np.clip((local-p)/radius,0,pi/2)
  depth=(1-np.cos(a))*radius
  xs=np.minimum(local,p)+radius*np.sin(a)
  ny=m.y+(y-m.y)*(1+depth*.0013)+.14*depth
  return (r-xs if flip else l+xs),ny
 pth=mapto(m,project,3.8)
 x0=r-p if flip else l+p
 s=-1 if flip else 1
 g=grad((x0,0),(x0+radius*s,0),[col,mix(col,hot,.3),hot,mix(col,DEEP,.55)],[0,.54,.91,1])
 draw(c,pth,g)
def open_slots(c,line,parts,acts,colors,scale=1,hot=SKY):
 widths=[]
 for m,q in zip(parts,acts):
  radius=min(m.w*.62,68.)
  widths.append(rolled_width(m.w,q,radius))
 gaps=[(p.box[0]-m.box[2])*e(q,0,.24) for m,p,q in zip(parts,parts[1:],acts[1:])]
 x=X-(sum(widths)+sum(gaps))/2
 c.save();scale_at(c,X,Y,scale)
 for i,(m,q,col) in enumerate(zip(parts,acts,colors)):
  c.save();c.translate(x-m.box[0],0)
  opening_edge(c,m,q,col,hot=hot)
  c.restore();x+=widths[i]
  if i<len(gaps):x+=gaps[i]
 c.restore()

def first(c,t):
 A=promise()
 a=gentle(t,15,51);b=roll(t,42,68);d=roll(t,48,77)
 tall=1+.436*(1-a)+.108*(1-gentle(t,38,77))
 tall*=1-.063*(1-press(t,-6,16))
 parts=[A.before('translates'),A.part('translates'),A.part('your'),A.part('words.')]
 # The reflected edge of the first word travels into the verb.
 firstcolor=NAVY
 if t<19:firstcolor=rake(parts[0].box[0]+(parts[0].w+210)*e(t,-8,20)-93,Y,145,NAVY,NAVY,BLUE,.31)
 verb=mix(BLUE,NAVY,e(t,79,102))
 if t<79:
  open_slots(c,A,parts,[1,a,b,d],[firstcolor,verb,NAVY,NAVY],tall)
 else:
  A.before('translates').draw(c,NAVY)
  A.part('translates').draw(c,verb)
  arrow=A.part('you')
  poly_select(c,arrow,e(t,82,112),0,1,PRESS_SELECTED)
  arrow.draw(c,mix(NAVY,BLUE,e(t,84,108)))
  A.after('you').draw(c,NAVY)

def poly_select(c,m,q,off,opacity,color,pad=12):
 if q<=.001 or off>=1:return
 l,t,r,b=m.box
 l0=l-pad*.61;r0=r+pad*.61
 rect(c,lerp(l0,r0,off),t-pad,lerp(l0,r0,q),b+pad,alpha(color,opacity),pad*.29)

def normalized_segments(m):
 l,t,r,b=m.box
 data=[]
 for i,(v,k) in enumerate(m.path):
  if v==sk.Path.kClose_Verb:continue
  if i:k=k[1:]
  data.append(tuple(((p.x()-l)/m.w,(p.y()-t)/m.h) for p in k))
 return data
@lru_cache(maxsize=1)
def y_cap_segments():
 # Inter's two y outlines have homologous forks. Subdivide only the short
 # capital stem to accommodate the descender's Bézier control points.
 lower=normalized_segments(promise().part('y'))
 cap=normalized_segments(pick().part('Y'))
 tip=cap[0][0];stem=cap[1][0];right=cap[12][0];foot=cap[13][0]
 def q(a,b,p0,p1):return (tween(a,b,(p0+p1)/2),tween(a,b,p1))
 expanded=[cap[0],(tween(tip,stem,.19),),(tween(tip,stem,.32),),
    q(tip,stem,.32,.49),q(tip,stem,.49,.63),q(tip,stem,.63,.79),cap[1]]
 expanded+=cap[2:13]
 expanded+=[q(right,foot,0,.38),q(right,foot,.38,.72),q(right,foot,.72,1),
            q(foot,tip,0,.5),q(foot,tip,.5,1)]
 assert len(expanded)==len(lower)
 assert [len(z) for z in lower]==[len(z) for z in expanded]
 return lower,expanded
def capital(c,bounds,q,col):
 L,T0,R,B=bounds
 p=sk.Path()
 lo,up=y_cap_segments()
 for i,(a,b) in enumerate(zip(lo,up)):
  out=[]
  for pa,pb in zip(a,b):
   x,y=tween(pa,pb,q)
   out.extend([lerp(L,R,x),lerp(T0,B,y)])
  if not i:p.moveTo(*out)
  elif len(out)==2:p.lineTo(*out)
  else:p.quadTo(*out)
 p.close()
 draw(c,p,col)
def enlarged(bounds,x,y,ratio,dy=0):
 l,t,r,b=bounds
 return x+(l-x)*ratio,y+(t-y)*ratio+dy,x+(r-x)*ratio,y+(b-y)*ratio+dy
def you_transfer(c,t):
 A=promise();B=pick()
 L,a,R=A.split('you');b=B.part('You')
 old=e(t,119,145)
 old_right=e(t,121,138)
 opening_edge(c,L,1-old,NAVY)
 opening_edge(c,R,1-old_right,NAVY,flip=True)
 shift=gentle(t,125,174)
 lift=bell(shift);s=1+.26*lift
 x=lerp(a.x,b.x,shift);y=lerp(a.y,b.y,shift)
 def bbox(k1,k2):
  return enlarged(tween(k1.box,k2.box,shift),x,y,s,-29*lift)
 ay=A.part('y');by=B.part('Y')
 ao=A.part('ou');bo=B.part('ou')
 ybounds=bbox(ay,by);oubounds=bbox(ao,bo)
 l=ybounds[0]
 right=oubounds[2]
 top=min(oubounds[1],ybounds[1])
 bt=max(oubounds[3],ybounds[3])
 peel=e(t,127,150)
 if peel<1:
  rect(c,l-7,top-12,lerp(right+7,l-7,peel),bt+12,PRESS_SELECTED,4)
 change=gentle(t,130,157)
 color=mix(BLUE,NAVY,e(t,144,168))
 capital(c,ybounds,change,color)
 ao.fit(c,oubounds,color)
 # Loose optical room grows ahead of each word. 'pick' pays off the passage.
 for i,(m,start,dur) in enumerate(zip(B.words[1:],[144,158,168],[24,22,26])):
  q=roll(t,start,start+dur)
  if q<=0:continue
  offset=max(0,right-b.box[2])
  c.save()
  c.translate(offset,0)
  opening_edge(c,m,q,NAVY if i!=2 else BLUE,78)
  c.restore()

def promise_tone(c,t,neg=False):
 line=pick(); A=line.before('tone.');m=line.part('tone.')
 A.draw(c,WHITE if neg else NAVY)
 if neg:
  m.draw(c,WHITE);return
 wave=lerp(m.box[0]-160,m.box[2]+180,e(t,191,222))
 tint=rake(wave,Y,133,BLUE,BLUE,0xff51bcff,.2)
 if t<192 or t>=223:m.draw(c,BLUE)
 else:
  def shift(x,y):
   l=np.clip(np.abs(x-wave)/141,0,1)
   return x,y-(1-l*l*(3-2*l))*11.5
  draw(c,mapto(m,shift),tint)

def aperture(t):
 # A flat blue selection borrows its shape from the highlighted tone.
 m=pick().part('tone.')
 on=press(t,204,226);q=gentle(t,223,252)
 l,t0,r,b=m.box
 s=lerp(l-14,-300,q)
 right=lerp(lerp(l-14,r+14,on),2270,q)
 top=lerp(t0-24,-170,q)
 bt=lerp(b+32,1350,q)
 d=bell(q)
 if q<.001:
  p=sk.Path();p.addRoundRect(sk.Rect.MakeLTRB(s,top,max(s+.003,right),bt),8,8);return p
 # The pinched corner accelerates away from the contact and straightens as it leaves.
 return path([(s+128*d,top+40*d),(s+(right-s)*.21,top-58*d,right,top),
              (right+34*d,bt),(s+(right-s)*.33,bt+45*d,s-110*d,bt-44*d),
              (s-135*d,(top+bt)*.53,s-45*d,top+20*d,s+128*d,top+40*d)])
def dark_ink(t):
 a=pick().part('tone.')
 q=gentle(t,221,251)
 if q<=0:return a.path
 p=sk.Paint(AntiAlias=True,Style=sk.Paint.kStrokeAndFill_Style)
 p.setStrokeWidth(3320*q*q)
 p.setStrokeJoin(sk.Paint.kRound_Join)
 z=sk.Path();p.getFillPath(a.path,z);return z
def intro_dark(c,t):
 a=focus();g=press(t,239,260)
 c.save()
 scale_at(c,X,Y,.904+.096*g)
 c.translate(0,22*(1-g))
 l,word,r=a.split('you')
 tone=rake(lerp(word.box[0]-177,word.box[2]+210,e(t,266,303)),Y,143,
           SKY,SKY,0xffd5efff,.26)
 rest=1-e(t,306,318)
 l.draw(c,WHITE,opacity=rest);r.draw(c,WHITE,opacity=rest)
 word.draw(c,tone)
 c.restore()
def field(c,t,style=0):
 promise_tone(c,t)
 if t<204:return
 if style==1:
  p=dark_ink(t);color=mix(BLUE,NAVY,e(t,217,243))
  if t<222:return
 else:
  p=aperture(t);color=mix(PRESS_SELECTED,NAVY,e(t,220,232))
 c.save()
 c.clipPath(p,doAntiAlias=True)
 c.drawPaint(paint(color))
 if t<239 and not style:
  light=e(t,221,230)
  m=pick()
  m.before('tone.').draw(c,mix(NAVY,WHITE,light))
  m.part('tone.').draw(c,mix(BLUE,WHITE,light))
 elif t>=239:
  intro_dark(c,t)
 if not style and 224<t<250:
  pbound=p.getBounds()
  l=pbound.left();q=gentle(t,223,252)
  g=grad((l,480),(l+310,544),[alpha(BLUE,.45*bell(q)),alpha(BLUE,0)])
  rect(c,0,0,W,H,g)
 c.restore()

def ask(c,t):
 # One gesture releases the English question around the same lowercase letters.
 A=focus();B=english()
 m=A.part('you');M=B.part('you')
 u0=gentle(t,317,348);extra=14*bell(u0)
 target=tween(m.box,M.box,u0)
 l,top,r,b=target
 m.fit(c,(l,top-extra,r,b-extra),SKY)
 do=B.part('Do')
 g=roll(t,317,339)
 if g>0:
  c.save();c.translate((l-M.box[0])*.65,0)
  opening_edge(c,do,g,WHITE,68,True,SKY);c.restore()
 for j,(part,start) in enumerate(zip(B.words[2:],[326,331,335])):
  c.save();c.translate(max(0,(r-M.box[2])),0)
  opening_edge(c,part,roll(t,start,start+25),WHITE,78,False,SKY)
  c.restore()

def prompt_hold(c,t):
 line=english()
 A,n,B=line.split('you')
 # The first word turn is around the text's actual baseline.
 q=gentle(t,402,427)
 wave=lerp(n.x-300,n.x+300,roll(t,358,403))
 flash=rake(wave,Y,145,SKY,SKY,WHITE,.22)
 if t<405:
  A.draw(c,WHITE);B.draw(c,WHITE)
 else:
  opening_edge(c,A,1-e(t,404,420),WHITE,72,True,SKY)
  c.save();c.translate(q*146,0)
  opening_edge(c,B,1-e(t,404,424),WHITE,93,False,SKY)
  c.restore()
 angle=q*pi*.5
 if cos(angle)>.004:
  n.draw(c,flash,dx=q*110,sx=1+.08*sin(angle),sy=cos(angle))

def language(c,t,hide=0):
 A=german()
 q=press(t,461,505)
 dy=-113*q
 c.save();c.translate(0,dy)
 if t<453:
  reveal(c,A.words[0],t,428,449,NAVY,dy=54)
  word=A.words[1]
  cs=sin(pi/2*roll(t,426,448))
  word.draw(c,BLUE,sy=cs)
  reveal(c,A.words[2],t,436,451,NAVY,dy=51)
  reveal(c,A.words[3],t,441,461,NAVY,dy=64)
 elif t<461:
  # 'depends' has finished its arrival in the previous gesture.
  A.accent(c,'German,')
 else:
  if hide<=0:A.accent(c,'German,')
  else:
   A.accent(c,'German,',dy=-38*hide,sy=1-.18*hide,opacity=1-hide)
 c.restore()
 if t>455:
  c.save();c.translate(-8,665+20*(1-q)+35*hide)
  header_pair(c,t,arrive=u(t,454,489),opacity=1-hide)
  c.restore()
def frame(c,t,style=0):
 if t<119:first(c,t)
 elif t<194:you_transfer(c,t)
 elif t<252:field(c,t,style)
 elif t<427:
  c.drawPaint(paint(NAVY))
  if t<318:intro_dark(c,t)
  elif t<360:ask(c,t)
  else:prompt_hold(c,t)
 else:language(c,t)

