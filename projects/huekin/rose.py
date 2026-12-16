"""The chosen tint reaches the work, then the notch of the H measures the result."""
from first import P1,P2,P3,P4,option,tint_ticks
from shows import *
PAGE=0xffddec
SKIN=0xffcadd
DARK=0x350c24
LILAC=0xbca7fc
STOPS=(0x6a0137,0xb30c5a,0xe83279,0xff679d,PINK,0xffdae7,0xfff7f8)
def lerp_stops(k,colors=STOPS):
 d=clamp(k)*(len(colors)-1)
 i=min(len(colors)-2,int(d));return change(colors[i],colors[i+1],d-i)
def pressure(c,x,y,v,z=1,act=0,ink=WHITE.ink):
 if z<=0:return
 with local(c,x,y,z):
  # All highlights stay on the swatch surface, inside the luminous rim.
  disk(c,0,6,55,BERRY,.08)
  disk(c,0,2,53,BERRY,.19)
  disk(c,0,0,51,ink)
  disk(c,0,0,41,v)
  disk(c,0,0,41,BERRY,.09,1.8)
  if act>0:
   disk(c,0,0,48-7*act,ink,1,7*act)
def chosen(f):
 p=key(f,[(23,.18),(44,.32),(58,.81),(73,2/3),(100,2/3)],move)
 z=openup(f,28,54)
 x=960+z*(p-.5)*842
 y=672
 if f>=92:
  q=move(f,92,126,1.26);r=move(f,131,166,1.56)
  x=1100.33333+433*q-271*r
  y=672-122*sin(pi*q)+33*q+201*r
 return x,y,lerp_stops(p),p
def dial(c,f):
 x,y,v,p=chosen(f)
 if f<=111:
  y0=672+42*push(f,86,111)
  w=842*openup(f,28,54)*(1-.32*push(f,92,111))
  h=38*s(f,28,44)*(1-.78*s(f,97,111))
  if w>0:
   a=1-s(f,95,111)
   grad=linear_fill((960-w*.5,y0,960+w*.5,y0),STOPS)
   block(c,960-w/2,y0-h,960+w/2,y0+h,grad,min(h,19),a)
   tint_ticks(c,960,y0+h+13,w,p,NIGHT,DARK,.62*s(f,32,55)*a,48)
   if f>51:
    # Rounded backing is sampled from the left until the target is picked.
    write(c,web(chosen(floor(f+.5))[2]),36,960+w*(p-.5),y0+96,DARK,506,-.009,a=s(f,51,62)*s(f,103,87),num=True)
 size=spring(f,38,61)*1.02*(1+.25*s(f,83,109))*(1-s(f,161,167))
 pressure(c,x,y,v,size,hump(f,69,81)+hump(f,152,167))
def search(c,f):
 title=display(P1,134,441,-.022)
 def words(col):
  z=key(f,[(0,1.44),(18,1.1),(36,1.),(114,1.)])
  y=key(f,[(0,540),(18,534),(55,452),(84,452),(111,448)])
  with local(c,960,y,z):
   title.sequence(c,f,0,0,col,['You','found','the perfect','pink.'],[-22,1,13,31],dur=14,lead=7,dist=89,mode='film')
  return title
 layers=[]
 left=key(f,[(0,1530),(14,1341),(38,221),(70,-184),(111,-359)],move)
 top=key(f,[(0,316),(35,90),(63,-157),(111,-320)])
 o=coved(left-216,top-66,2140,1190,810,555)
 layers.append((o,Pair(NIGHT,0xfb487d)))
 o=coved(left,top,2210,1190,685,588)
 # The final selection is conspicuous against a still lighter tint of the same hue.
 layers.append((o,Pair(BERRY,glide(PINK,PAGE,s(f,35,79)))))
 rev=key(f,[(0,545),(11,493),(37,-43),(52,-570)])
 layers.insert(0,(coved(-330,-220,rev,679,448,522,'se'),Pair(BERRY,LIGHT)))
 layers.insert(1,(coved(-430,-310,rev-97,627,371,380,'se'),Pair(BERRY,PERI)))
 cutout(c,LOW,layers,words)
 dial(c,f)
def arch_art(c,f,fld,width=1,dt=0):
 # One bounded composition for the original and the corrected design.
 valley=s(f,100,151)
 colorpath(c,coved(-650,304,940,1160,751,727,'ne'),CORN)
 colorpath(c,coved(888,304,2660,1160,730,723,'nw'),IRIS)
 # Clerestories. Only the two outside edges carry the etched wall.
 for i in range(7):
  p0=move(f,106+i*2,139+i*2,1.32)
  xt=-36+i*51+41*(1-p0)
  base=595+22*i-164*p0
  top=base+41*sin(i*.36)
  if p0>0:
   colorpath(c,coved(xt-103,top,xt,1190,128,226,'ne'),0xff9928 if i%2 else POP)
   colorpath(c,coved(1920-xt,top-2,1920-xt+103,1190,116,223,'nw'),0x936cf3 if i%2 else 0x6438d4)
def fail(c,f):
 # At the cut both versions contain the exact same selected pink and heading axis.
 canvas(c,BOOK)
 word=display(P2,136,445,-.022)
 top=178-318*push(f,204,229)
 word.sequence(c,f,960,top,BERRY,['And lost','the date.'],[111,126],dur=12,dist=-17,mode='close')
 block(c,0,304,1920,1080,PERI)
 block(c,0,304,810,1080,POP)
 colonnade(c,move(f,101,151,1.42),move(f,111,196,1.43))
 expand=move(f,211,242,1.65)
 wide=1446+120*openup(f,108,149)+2794*expand
 cf=372-68*openup(f,108,149)-654*expand
 p=arch(960,cf,wide,1300,455+187*expand)
 x0=1262;y0=906
 u=move(f,161,193,1.33)
 splash=sk.Path().addCircle(x0,y0,40+1125*u)
 with clip(c,p):
  canvas(c,OLD if f<193 else PINK)
  if 161<=f<193:colorpath(c,splash,PINK)
  def head(color,bg):
   lettering_lock(c,960,500-55*push(f,213,241),65,color,bg,s(f,113,193))
  head(BOOK,OLD)
  if f>=161:
   with clip(c,splash):head(BERRY,PINK)
  types=display(DATE,131,475,-.02)
  y=704+18*(1-openup(f,111,135))+94*s(f,213,238)
  types.ink(c,960,y,LIGHT)
  # A contact wave through the arch. The date alone remains unpaired.
  if 161<=f<=183:
   disk(c,x0,y0,38+1032*move(f,162,183,1.47),BLUSH,.65*s(f,183,164),10*s(f,184,158))
  if f>=210:
   draw60=move(f,212,237,1.62)
   belt=coved(-330,640,-18+2260*draw60,1090,250,284,'ne')
   with clip(c,belt):types.ink(c,960,y,FIXED.ink)
   if f<232:
    x=-18+2260*draw60
    line(c,x-255,y+102,x-49,y+102,BERRY,3,hump(f,212,232))
 dial(c,f)
 # Two opposing shoulders close on the repaired date.
 if f>=220:
  y=key(f,[(220,-252),(235,667),(243,683),(259,1592)],move)
  gate=coved(-180,-2000,2180,y,510,407,'se')
  with clip(c,gate):reassure(c,f)
def measure(c,x,y,power,scheme,k=1,steps=32):
 # The extent of this wedge is a log-ratio interval. It remains optional outside
 # the editorial design. Its fixed print ticks have no invented numeric readouts.
 units=log(max(1,scheme.value))/log(21)
 m=334*units*k
 for d in (-1,1):
  p=arch(x,y-38*k,164*k,y+76*k,81*k)
  anchor=y+d*m
  for i in range(steps):
   v=i/steps;alpha=s(power,v-.45,v+.05)
   if alpha>0:
    yy=y+d*(9+m*v)
    line(c,x-9*k,yy,x+(14 if i%5 else 27)*k,yy,scheme.ink,1.65*k,alpha*.50)
def reassurance_line(c,f,ink=BOOK,accent=PINK,dx=0):
 t=display(P3,123,448,-.023)
 name=t.piece('Huekin');l,T,r,b=name.ink;w=r-l;glyph=b-T
 s0=openup(f,220,241)
 # The product's two halves meet on the left end of its explanatory line.
 r1=t.piece('keeps').ink[2]
 r2=t.piece('text').ink[2];r3=t.right
 edge=r+(r1-r)*move(f,234,265)+(r2-r1)*move(f,251,272)+(r3-r2)*move(f,263,287)
 size=blend(1.48,1.,move(f,237,274,1.32))
 origin=960-(l-glyph*1.39+edge)/2*size+dx
 y=540-(T+b)*.5*size-100*s(f,259,240)
 with local(c,origin,y,size):
  mark(c,l-glyph*.81,(T+b)*.5,glyph*1.12,ink,accent,separation=28*(1-s0),motion=51*(1-s0))
  colorpath(c,name.path,ink)
  for word,start in [('keeps',246),('text',257),('readable',269)]:
   if f<=start:continue
   piece=t.piece(word);l,t0,r,b=piece.ink
   motion=1-openup(f,start,start+16,2.44)
   with clip(c,(l-5,t0-2,r+6,b+1)):
    with local(c,0,(b-t0+8)*motion):
     colorpath(c,piece.path,accent if word=='readable' else ink,1,blur=motion*5)
def reassure(c,f):
 canvas(c,BERRY)
 reassurance_line(c,f)
def begin(c,f):
 if f<111:search(c,f)
 elif f<259:fail(c,f)
 else:reassure(c,f)
