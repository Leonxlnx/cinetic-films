"""Choose a hue exactly once. Every visible sample is a solved contrast pair."""
from transfers import *
ROOTS=(0x83aaff,0xc0adff,PINK,0xffac8f)
POS=(0.,.15625,.78125,1.)
def raw_at(u):
 for i,x in enumerate(POS[1:]):
  if u<=x:return glide(ROOTS[i],ROOTS[i+1],(u-POS[i])/(x-POS[i]))
 return ROOTS[-1]
@lru_cache(maxsize=16384)
def pressed(v):return Pair(BLANC,v).reach(lock='ink',check_signal=True)
def sample(u):return pressed(raw_at(u))
def edit_pos(f):return blend(POS[2],POS[1],move(f,2165,2232,1.56))
def chosen_pair(f):return sample(edit_pos(f))
def new_phrase(c,f,pair):
 g=display(P17,141,448,-.023)
 def paint_word(c,i,piece,u,a,off):
  v=pair.field if i==2 else TEXT
  l,t,r,b=piece.ink
  with clip(c,(l-8,t-4,r+8,b+5)):
   with local(c,0,g.h*(1-u)):colorpath(c,piece.path,v,blur=4*(1-u))
  return True
 g.sequence(c,f,960,282,TEXT,['Change','the','pink','once.'],[2128,2138,2143,2151],dur=13,dist=89,lead=8,special=paint_word)
@lru_cache(maxsize=1)
def samples():
 return tuple(sample(i/64).field for i in range(65))
def tags(c,pair,f):
 show=openup(f,2132,2154,2.4)
 if show<=.08:return
 with group(c,s(show,.08,.54)):role_tags(c,pair,show)
def role_tags(c,pair,show):
 with clip(c,(126,487,408,795)):
  x=234;v=81*(1-show)
  with local(c,x,621+v,show*1.12):icon(c,'pin',0,0,pair.ink,67,change=1)
  write(c,web(pair.ink),45,x,735+v,pair.ink,496,-.016,a=show,num=True)
 with clip(c,(1490,487,1888,795)):
  x=1686;v=107*(1-show)
  readout(c,x,621+v,pair,1.06*show)
  write(c,web(pair.field),45,x,735+v,pair.ink,496,-.016,a=show,num=True)
def tone_rail(c,f,pair,style=0):
 u=edit_pos(f)
 where=176+1568*u
 x,y,w,h=176,922,1568,88
 block(c,0,808,1920,1081,BLANC)
 if style==0:
  sh=linear_fill((x,0,x+w,0),samples())
  block(c,x,y-h/2,x+w,y+h/2,sh,15)
  tint_ticks(c,x+w*.5,y+h/2+17,w,u,pair.field,DUSK,.73,48)
  pressure(c,where,y,pair.field,1.21,.2*hump(f,2220,2242))
 if style==1:
  w=1920;u=edit_pos(f);where=w*u
  for i,col in enumerate(samples()):
   delta=i/64-u
   q=exp(-(delta/.073)**2)
   high=92*q
   half=14.5
   block(c,i*30-half,896-high,i*30+half,1082,col,0)
  arrow(c,where,861,BLANC,.57,90,1)
  for j in range(64):
   if abs(j/64-u)<.042:continue
   line(c,30*j,881,30*j,881-(19 if j%4 else 32),DUSK,1.8,.52)
 if style==2:
  w=1920;where=w*u
  sh=linear_fill((0,0,w,0),samples())
  block(c,0,899,1920,1082,sh)
  notch0=path((where-65,797),(where-65,854),(where,919),(where+65,854),(where+65,797))
  colorpath(c,notch0,pair.field)
  line(c,where,899,where,1080,BLANC,6.3)
  for j in range(80):
   if abs(j/80-u)<.052:continue
   line(c,24*j,879,24*j,879-(16 if j%4 else 31),DUSK,2.3,.73)
 if style==3:
  w=1920;where=w*u
  for i,col in enumerate(samples()):
   delta=i/64-u
   q=exp(-(delta/.13)**2)
   base=1001-91*q
   gap=1.6+7.5*q
   half=15-.5*gap
   p=arch(i*30,base-81,half*2,1092)
   colorpath(c,p,col)
  p=path((where-48,802),(where,863),(where+48,802))
  colorpath(c,p,pair.field)
  disk(c,where,991,28,BLANC)
  disk(c,where,991,14,pair.field)
def choose_palette(c,f,style=0):
 p=chosen_pair(f)
 canvas(c,BLANC)
 toolbar(c,f,mode='Date')
 new_phrase(c,f,p)
 block(c,0,460,1920,1082,p.field)
 date_title().ink(c,960,Y_DATE,p.ink)
 tags(c,p,f)
 tone_rail(c,f,p,style)
def proof_a(c,f):
 choose_palette(c,f%3000,f//3000)

def ribbon(f):
 # The printed arrow becomes the registration tick. As the input moves, the
 # selected tone meets the field and the lower spectrum follows it.
 q=move(f,2113,2151,1.54)
 x=blend(1684,1920*edit_pos(f),q)
 y=blend(675,856,q)+82*hump(f,2117,2150)
 return x,y,q
def angle(c,f):
 x,y,u=ribbon(f)
 if f<2114:return right_arrow(c,f,PAPER)
 scale=blend(3.01,.70,u)
 with local(c,x,y,scale,90*move(f,2111,2148,1.38)):
  p=path((-48,-10),(14,-10),(-9,-32),(5,-46),(52,0),(5,46),(-9,32),(14,10),(-48,10))
  colorpath(c,p,BLANC)
def join_spectrum(c,f,pair):
 x,y,u=ribbon(f)
 v=move(f,2127,2152,1.44)
 if v<=0:return
 with local(c,0,292*(1-v)):
  block(c,0,808,1920,1081,BLANC)
  tip=path((x-76,795),(x-76,861),(x,937),(x+76,861),(x+76,795))
  colorpath(c,tip,pair.field)
  # Bend the edge only under the tool. The actual pigments are sampled at
  # their straight horizontal coordinate so no hue slides out of registration.
  band=path((-460,1085),(-460,940),(x-392,940),
     (x-168,940,x-174,896,x,896),
     (x+174,896,x+168,940,x+392,940),(2480,940),(2480,1085))
  stops=[i/64 for i in range(65)];cols=list(samples())
  p=edit_pos(f)
  if min(abs(a-p) for a in stops)>1.e-4:
   k=sum(i<p for i in stops)
   cols.insert(k,pair.field);stops.insert(k,p)
  sh=linear_fill((0,0,1920,0),cols,stops)
  colorpath(c,band,sh)
  line(c,x,890,x,1081,BLANC,5.3)
  for j in range(81):
   pos=j*24
   a=abs(pos-x)
   dy=42*exp(-((a/192)**2))
   level=917-dy
   k=s(a,83,133)
   if k>0:line(c,pos,level,pos,level-(19 if j%5 else 43),DUSK,2.1,.69*k)
def painted(c,f):
 if f<2113:return entering(c,f)
 p=chosen_pair(floor(f+.5))
 u=move(f,2113,2135,1.53)
 canvas(c,change(PEAR,BLANC,u))
 if u<1:
  with clip(c,(0,0,1920,160)):
   lettering_lock(c,960,92-168*u,59,DUSK,PEAR,.42)
 v=move(f,2128,2154,1.38)
 if v>0:toolbar(c,f,dy=-112*(1-v),mode='Date')
 if f<2132:
  g=claim(2)
  with clip(c,(277,154,1643,456)):
   g.ink(c,960,Y_TITLE+270*push(f,2124,2132),DUSK)
 else:new_phrase(c,f,p)
 block(c,0,460,1920,1082,p.field)
 date_title().ink(c,960,Y_DATE,p.ink)
 if f<2136:
  retire=1-move(f,2114,2136,1.59)
  y=936+184*push(f,2114,2133)
  inline(c,'Studios',57,241,y,p.ink,489,-.021)
  inline(c,'Entrance',59,1686,y,p.ink,487,-.023,body=57)
  with local(c,960,y,57/55):inline(c,GALLERY,55,0,0,p.ink,493,-.017)
  with local(c,241,675,retire,orig=(241,675)):new_door(c,2114,p)
 tags(c,p,f)
 join_spectrum(c,f,p)
 angle(c,f)

