"""The nouns become working color ramps. Their relationship becomes a scale."""
from inspector import *
P5='Pair the text with its background.'
P6='Set a contrast target.'
P7='Keep your pink.'
P8='Huekin deepens the ink'
P9='until the date stands out.'
def flat(c,p,col,x,y,z=1):
 with local(c,x,y,z):colorpath(c,p,col)
def lifted(c,p,x,y,col,f,t,u,h):
 a=1-openup(f,t,u,2.52)
 l,top,r,bottom=bounds(p)
 with clip(c,(x+l-6,y+top-8,x+r+6,y+bottom+2)):
  with local(c,x,y+a*h):colorpath(c,p,col,blur=a*6)
def tie_phrase(c,f,col=TEXT):
 g=display(P5,108,445,-.022)
 left=g.piece('Pair the text')
 w=left.anchor()[0]
 opening=move(f,479,516,1.56)
 k=blend(1.48,1.,move(f,477,513,1.63))
 x=960-(1-opening)*w*k
 y=blend(540,303,move(f,546,588,1.51))
 top=1-move(f,681,707,1.48)
 y-=(1-top)*359
 if f<=705:
  flat(c,left.path,col,x,y,k)
  b1=(x+left.ink[2]*k+10)
  b2=(960+769+8)
  if f>=485 and b1<b2:
   with clip(c,(b1,y-100,b2,y+96)):
    nextword=g.piece('with its background.')
    flat(c,nextword.path,col,x+64*(1-opening),y,k)
def brace_mask(f,d):
 # Left and right support planes turn into the two color controls.
 left=d<0
 n=(0 if left else 5)
 u=move(f,546+n,594+n,1.36)
 enter=move(f,464+n,505+n,1.62)
 wid=blend(128,1689,enter)
 ox=blend(-580,765,enter) if left else blend(2250,765,enter)
 tl=ox-wid if left else ox
 r=ox if left else ox+wid
 a=blend(tl,128 if left else 1193,u)
 b=blend(r,727 if left else 1792,u)
 m=blend(-210,674.5,u)
 q=blend(1300,781.5,u)
 out=blend(625,13,u)
 if u<.88:return coved(a,m,b,q,out,out,'se' if left else 'nw')
 z=13*move(f,586+n,602+n,1.33)
 # Finish the other three corners against the radius of the actual control.
 l1=out if not left else z
 r1=out if left else z
 return path((a+l1,m),(b-z,m),(b-(1-K)*z,m,b,m+(1-K)*z,b,m+z),
             (b,q-r1),(b,q-(1-K)*r1,b-(1-K)*r1,q,b-r1,q),
             (a+z,q),(a+(1-K)*z,q,a,q-(1-K)*z,a,q-z),
             (a,m+l1),(a,m+(1-K)*l1,a+(1-K)*l1,m,a+l1,m))
def resolving_rail(c,f,d,p):
 # As the arched ground detaches from the noun, its own color becomes
 # the handle of a moving ramp. Illuminating the substrate under that
 # handle, from the exact selected hue, avoids a second, tinted slider.
 x=128 if d<0 else 1193
 seed=LIGHT if d<0 else PINK
 offset=0 if d<0 else 5
 t=move(f,576+offset,595+offset,1.31)
 u=move(f,574+offset,592+offset,1.43)
 j=openup(f,576+offset,592+offset,2.37)
 b=lab(seed)[0] if d<0 else 1-lab(seed)[0]
 tx=x+599*b
 y=blend(432,728,u)
 with clip(c,p):
  canvas(c,BERRY if d<0 else PINK)
  tie_phrase(c,f,LIGHT if d<0 else TEXT)
  if t>0:
   colors,points=ramp_colors(seed)
   if d>0:colors=colors[::-1];points=[1-q for q in points[::-1]]
   ink=linear_fill((x,728,x+599,728),colors,points)
   r=t*631
   disk(c,tx,y,r,ink)
 if j>0:
  with local(c,tx,y,107*.46*j/51):
   disk(c,0,0,54,TEXT,.085)
   disk(c,0,0,53,TEXT,.26)
   disk(c,0,0,50,BLANC)
   disk(c,0,0,39,seed)
   disk(c,0,0,39,TEXT,.19,1.4)
 q=s(f,591+offset,603+offset)
 if q>0:
  colorpath(c,p,TEXT,.125*q,1.65)
  tint_ticks(c,x+599*.5,793.5,599,b,seed,TEXT,.7*q,28)
def presentation(c,f):
 canvas(c,glide(BOOK,SURFACE,s(f,510,559)))
 tie_phrase(c,f)
 for d in (-1,1):
  p=brace_mask(f,d)
  resolving_rail(c,f,d,p)
 if f>547:
  header(c,s(f,547,569),-112*(1-openup(f,547,578)))
 if f>562:
  r=move(f,562,597)
  line(c,960-832*r,471,960+832*r,471,EDGE,2)
 # Let the two planes meet the exact final edges before the thumb takes control.
 if f>=587:
  t=openup(f,587,608,1.55)
  with group(c,s(f,587,605)):
   with clip(c,(0,635-116*t,1920,817+129*t)):
    strap(c,f,LOST,0,rails=False)
def answer(c,f):
 canvas(c,SURFACE)
 toolbar(c,f)
 tie_phrase(c,min(681,f))
 line(c,128,471,1792,471,EDGE,2)
 strap(c,f,LOST,s(f,625,655))
def station(v):return log((light(v)+.05)/.05)/log(21)
def at_ratio(x):return log(max(1.,x))/log(21.)
@lru_cache(maxsize=32)
def gauge_inks():
 # In this ramp, horizontal distance measures the log of actual contrast.
 # Place every displayed ink at its exact relative luminance coordinate.
 knots=[0x000000,0x390e28,LOST.reach(7).ink,FIXED.ink,
        LOST.reach(3).ink,0xbd6a8e,0xe68bac,PINK,LIGHT,BLANC]
 assert np.all(np.diff(list(map(station,knots)))>0)
 cols=[]
 for a,b in zip(knots,knots[1:]):
  cols+=[glide(a,b,i/13) for i in range(13)]
 cols.append(BLANC)
 cols=list(sorted(set(cols),key=station))
 return cols,[station(v) for v in cols]
def chart_bar(c,x,y,w,h,r=17,fade=1):
 cols,where=gauge_inks()
 shader=linear_fill((x,y,x+w,y),cols,where)
 block(c,x,y-h/2,x+w,y+h/2,shader,r,fade)
 block(c,x,y-h/2,x+w,y+h/2,TEXT,r,.19*fade,1.9)
def markstop(c,x,y,mode='field',v=PINK,size=1,act=0,tag=True):
 fg=mode=='ink'
 with local(c,x,y,size):
  block(c,-44,-61,44,61,TEXT,21,.14)
  block(c,-42,-59,42,59,BLANC,20)
  block(c,-33,-50,33,50,v,13)
  block(c,-33,-50,33,50,TEXT,13,.1,1.65)
  if fg:icon(c,'T',0,0,dark_or_light(v),30)
  elif act>0:icon(c,'pin',0,0,TEXT,34,change=act)
  else:icon(c,'base',0,0,TEXT,28)
def target_badge(c,x,y,ratio_num,w=1,p=0):
 with local(c,x,y,w):
  block(c,-105,-40,105,40,TEXT,19)
  write(c,ratio_num,52,0,0,BOOK,501,-.019)
def setting(c,x,y,amount,active):
 # Segmented minimum control. No interpolation between numeric presets.
 with local(c,x,y,1-.018*active):
  block(c,-348,-58,348,58,FADED,23)
  x=blend(-226,0,amount)
  block(c,x-112,-50,x+112,50,TEXT,17)
  for i,t in enumerate(('3:1','4.5:1','7:1')):
   spot=(i-1)*226
   write(c,t,49,spot,0,TEXT,504,-.015)
   with clip(c,(x-113,-51,x+113,51)):
    write(c,t,49,spot,0,SURFACE,504,-.015)
def gauge(c,f,x=163,y=615,w=1594,h=128,markers=True):
 v=move(f,779,817,1.52)
 target=blend(log(3),log(4.5),v)
 q=exp(target)
 bg=x+station(PINK)*w
 ink=x+station(LIGHT)*w
 low=bg-at_ratio(q)*w
 chart_bar(c,x,y,w,h)
 ticks=72
 for i in range(ticks+1):
  u=i/ticks
  ll=x+u*w
  height=(23 if i%6==0 else (16 if i%3==0 else 9))
  line(c,ll,y+h*.5+14,ll,y+h*.5+14+height,TEXT,1.55 if i%3 else 2,.48)
 if markers:
  markstop(c,bg,y)
  markstop(c,ink,y,'ink',LIGHT)
 # The moving boundary is the closest acceptable dark text on the chosen ground.
 peak=y-h*.5-65
 a=move(f,694,741)
 low=blend(bg-21,low,a)
 sep=(bg+low)/2
 with group(c,a):
  guide=sk.Path().moveTo(low,y-h/2+3)
  guide.lineTo(low,peak+14).quadTo(low,peak,low+14,peak).lineTo(bg-14,peak)
  guide.quadTo(bg,peak,bg,peak+14).lineTo(bg,y-h*.5)
  colorpath(c,guide,TEXT,1,2.68)
  line(c,low,y-h*.5+1,low,y+h*.5-1,BOOK,3.8,.83)
  setting_frame=move(floor(f+.5),779,817,1.52)
  number=exp(blend(log(3),log(4.5),setting_frame))
  target_badge(c,sep,peak,f'{number:.1f}:1' if .0001<setting_frame<.99999 else ('3:1' if setting_frame<.5 else '4.5:1'))
  # This is an outline until the pin determines which side actually moves.
  block(c,low-42,y-h*.5-8,low+42,y+h*.5+8,BOOK,18,.18)
  block(c,low-42,y-h*.5-8,low+42,y+h*.5+8,BOOK,18,.93,2.5)
 setting(c,960,865,v,hump(f,784,814))
def ruler(c,f):
 canvas(c,SURFACE)
 toolbar(c,f)
 text=display(P6,130,445,-.022)
 text.sequence(c,f,960,270,TEXT,['Set a','contrast','target.'],[720,733,745],dur=14,lead=9,dist=39,mode='rise')
 gauge(c,f)
def assemble(c,f):
 if f<609:presentation(c,f)
 elif f<682:answer(c,f)
 else:ruler(c,f)
