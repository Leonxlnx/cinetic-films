"""The registered cyan plate lifts away and settles in a precise layer hierarchy."""
from stock import *
from banks import Bank, MAIN
from controls import layer, thumbnail, ACTIVE, BLUE_LINE, BAR, LINE, PICK, TEXT, ui_text
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import water
import plate
import selective

DYE=0xff1157ed
WIDTH=324
S=W/WIDTH
HEIGHT=42.25
RH=HEIGHT*S
OPEN=H-3*RH
PHOTO_SIZE=(HEIGHT-1.2)*S
PHOTO_DEST=(33*S,OPEN+RH+.58*S)
def page_y(t):
 return slip(t,(750,546),(798,540),(821,540),(837,457,-15),(857,172,-3),
             (871,OPEN*.53),(915,OPEN*.53),(935,-233))
def ink_offset(t):
 return slip(t,(747,0),(752,135,17),(759,189,2.1),(769,194),(790,181),(821,168),
             (842,141),(868,127))
def printed_color(t,alt=False):
 return 0xff064ff6 if not alt else 0xff132b53

def separated(c,t,alt=False):
 # A two-plate registration study. The chroma is sampled from the actual photograph.
 # The warm field retires first. The remaining water leaves room for a sentence.
 c.clear(MILK)
 h=ink_offset(t)
 if h<.2:
  plate.place(c,2,rect=water.HERO)
  return
 pull=lead(t,747,782,.62)
 drift=slip(t,(747,0),(773,40,1.3),(808,55),(854,-123))
 shadow=lead(t,764,805,.5)
 rise=lead(t,821,863,.5)
 for i in [-1,1]:
  y=i*h+min(0,page_y(t)-CY)
  with at(c,0,y,1,0,0,0):
   if i<0:q=(0,-376,W,916)
   else:q=(0,540,W,1080)
   with inside(c,q):
    # A varied departure on the two plates preserves the width of the river.
    x=drift*i-rise*350
    with at(c,x,CY,1+.12*shadow,0,0,CY):
     # Lay the isolated ink underneath the departing photograph. Its edge
     # must only appear as the full-color field lifts away.
     if pull>0:
      water.lift(c,water.HERO,opacity=1)
      if shadow>.005:water.lift(c,water.HERO,solid=printed_color(t),opacity=shadow*.76)
     if pull<1:
      bend=MAIN.scale_x(.87,MAIN.x(CY))
      if i<0:k=bend.offset(mix(-1687,2183,pull))
      else:k=bend.offset(mix(1760,-2250,pull))
      with inside(c,k.clipping(i<0,-510,H+510,3580 if i<0 else -1250)):
       plate.place(c,2,rect=water.HERO)
 if rise>.001:rect(c,0,0,W,H,alpha(MILK,rise))
def exposure(t):
 to_print=lead(t,820,845,.51)
 tile=lead(t,841,870,.64)
 lim=OPEN+RH
 size=PHOTO_SIZE
 left=mix(-64,PHOTO_DEST[0],tile)
 right=mix(W+64,PHOTO_DEST[0]+size,tile)
 top=mix(1284,mix(lim,PHOTO_DEST[1],tile),to_print)
 bot=mix(1464,mix(H+62,PHOTO_DEST[1]+size,tile),to_print)
 return left,right,top,bot,tile

def band_stage(c,t):
 # A rectangle of print is made out of the picture, then registered to the
 # thumbnail before the nested row opens.
 if t<=820:return
 from controls import preview_box
 left,right,top,bot,tile=exposure(t)
 dx,dy,span,_=preview_box()
 z=mix(1.48,PHOTO_SIZE*span/H/water.SIDE,tile)
 if bot<=top:return
 with inside(c,(left,top,right-left,bot-top)):
  rx=mix(water.HERO[0],PHOTO_DEST[0]+dx*PHOTO_SIZE/H,tile)
  ry=mix(water.HERO[1],PHOTO_DEST[1]+dy*PHOTO_SIZE/H,tile)
  plate.place(c,2,rect=(rx,ry,z*water.SIDE,z*water.SIDE))

LETTERING='reveal'
def layer_name(t):
 # As the plate sits down, it uncovers its own source name. While the
 # photograph is still large let it carry a little of the name along.
 end=PHOTO_DEST[0]+PHOTO_SIZE
 remaining=max(0.,exposure(t)[1]-end)
 grip={'carry':1.,'brake':1.,'reveal':.22,'still':0.}[LETTERING]
 x=(end+remaining*grip)/S+10
 y=HEIGHT*1.516+(1-lead(t,845,865,.54))*107
 return x,y

def print_name(c,t,col):
 x,y=layer_name(t)
 if LETTERING=='carry' or t>=870:
  ui_text(c,'Mississippi',13.1,x,y,col,0,455)
  return
 g=letters('Mississippi',13.1,x,y,'ui',0,True,-.011,455)
 a,l=layer_name(t-.5)
 d,h=layer_name(t+.5)
 # A small directed kernel covers the width of one temporal subsample.
 # The very fast plate can travel 5 pixels even between two of these.
 sx,sy=abs(d-a)*.0196,abs(h-l)*.0196
 p=sk.Paint(paint(col))
 if max(sx,sy)*S>.27:
  p.setImageFilter(sk.ImageFilters.Blur(sx,sy))
 c.drawPath(g.path,p)
def child(t):
 return lead(t,849,872,.54)
def row_data(c,t,small=False):
 a=lead(t,830,853,.55)
 b=lead(t,845,865,.54)
 d=child(t)
 if a<=0:return
 nest=fade(t,853,872)
 first=fade(t,847,854)
 picked=fade(t,868,878)
 # Upper level, embedded photo, adjustment child. Each row moves with its own
 # thumbnail. All share the same registration by frame 889.
 with at(c,0,OPEN,S):
  seat=mix(max(HEIGHT,(exposure(t)[2]-OPEN)/S),HEIGHT,fade(t,842,853))
  rect(c,0,seat,WIDTH,max(0,HEIGHT*3-seat),0xff292929)
  if d>0:
   yy=(1-d)*52
   layer(c,'hsl',2*HEIGHT+yy,WIDTH,32*nest,picked,0,0,True,2,height=HEIGHT)
  if b>0:
   yy=(1-b)*107
   layer(c,'photo',HEIGHT+yy,WIDTH,16,first*(1-picked),nest,0,True,2,height=HEIGHT,name='',waiting=t<870)
   with inside(c,(0,HEIGHT+yy,WIDTH-35,HEIGHT)):
    print_name(c,t,tint(TEXT,WHITE,first*(1-picked)))
  with inside(c,(0,HEIGHT*(1-a),WIDTH,HEIGHT*a)):
   layer(c,'bank',HEIGHT*(1-a),WIDTH,0,1-first,b,0,True,2,height=HEIGHT)

def caption(t):
 v=groups('color',('The','color','has','its own','layer.'))
 times=(751.25,756,763,771,777)
 words=v.at(t,times,duration=(8.5,11,11,11,12),lead=7,move=13)
 z=slip(t,(744,2.4),(761,1.69,-.023),(782,1.016,-.004),(796,1),(914,1),(933,1.13))
 return words,page_y(t),z
def leg(i):
 # The first word opens on its own baseline as the paper appears.
 return 0 if i==0 else (46 if i%2 else -46)
def color_words(c,t,alt=False):
 if t<746:return
 words,y,z=caption(t)
 col=printed_color(t,alt)
 with at(c,CX,y,z,0,CX,CY):
  for i,w in enumerate(words):
   if w.phase<=0:continue
   hue=col if i==1 else INK
   if i==4:hue=tint(INK,col,fade(t,850,882))
   early=1-w.phase
   late=lead(t,913+1.79*i,925+1.79*i,.7)
   more(c,w.ink,alpha(hue,w.phase**.7*(1-late)),w.dx+17*early,
        early*leg(i)+late*(-82+(i-2)*31),blur=early*4.8)
def whiteout(t):
 return lead(t,914,954,.53)
def hierarchy(c,t,alt=False,under=None):
 if t<864:separated(c,t,alt)
 else:c.clear(MILK)
 if under:under(c,t)
 q=whiteout(t)
 with at(c,0,874*q):
  row_data(c,t)
  if t<870:band_stage(c,t)
 if t<936:color_words(c,t,alt)
def show(c,t,alt=False):
 if t<=736:selective.show(c,t)
 elif t<747:
  # Under the outgoing wave, the same source remains perfectly stationary.
  selective.show(c,t)
 else:hierarchy(c,t,alt)
