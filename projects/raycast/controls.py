"""Wefto editor chrome and purpose-drawn tools.

The stage width, not an arbitrary camera scale, drives dimension labels.
Pins, repeats and display substitutions read the same values as the art.
"""
from clockwork import *
from brand import *
from typeplay import word,baseline

SELECT=0x335ed6
CARBON=0x21222d
FAINT=0x85848d
RULE=0xe5e2df
GREY=0xf5f4f2
MATTE=0xf7f7f6
PRIMARY=0x252631
SOFTBLUE=0xe1eaff
TOOL=0x384353
CUE=0x5168d5
HHEAD=132
CY=917
PIN_TOP=317
PIN_BASE=758
XL=540
XR=1380

def ui(c,label_text,x,y,z=29,k=CARBON,a=.5,w=535,ls=-.023,o=1):
 return label(c,label_text,x,y,z,k,a,o,FAMILY,w,ls,exact=True)
def strokeicon(c,p,k,w=1.8):
 return shape(c,svg(p),k,1,w)
def emblem(c,name,x,y,n,k=CARBON,fill=False):
 # 24-unit rational icon grid, optical cap height 18–21.
 with move(c,x,y,n/24,anchor=(12,12)):
  if name=='repeat':
   strokeicon(c,'M2.5 9.5V8Q2.5 5.5 5 5.5H20.3M17.3 2.5L20.3 5.5L17.3 8.5 M21.5 14.5V16Q21.5 18.5 19 18.5H3.7M6.7 15.5L3.7 18.5L6.7 21.5',k)
  elif name=='pin':
   strokeicon(c,'M3.3 4V20 M20.7 4V20 M6 12H18 M9.3 8.7L6 12L9.3 15.3 M14.7 8.7L18 12L14.7 15.3',k)
  elif name=='link':
   strokeicon(c,'M13 6L15 4Q18 1 21 4Q24 7 21 10L17 14Q14 17 10.5 14M11 18L9 20Q6 23 3 20Q0 17 3 14L7 10Q10 7 13.5 10',k)
  elif name=='swatch':
   for j in (0,-39,-78):
    with move(c,6,18,1,j):rr(c,-3.3,-15,6.6,18,1.9,k,1,1.65)
  elif name=='format':
   rr(c,3,2,9,16,1.8,k,1,1.85)
   rr(c,7,10,14,11,1.8,k,1,1.85)
  elif name=='width':
   strokeicon(c,'M2 5V19M22 5V19M6 12H18M9 9L6 12L9 15M15 9L18 12L15 15',k)
  elif name=='arrow':
   strokeicon(c,'M4 12H20M14 6L20 12L14 18',k,2)
  elif name=='export':
   strokeicon(c,'M12 15V3 M7 8L12 3L17 8M4 13V18Q4 21 7 21H17Q20 21 20 18V13',k)
  elif name=='play':
   p=svg('M6 4 Q6 2 8 3.2 L20 10.6 Q22.3 12 20 13.4 L8 20.8 Q6 22 6 20 Z')
   shape(c,p,k,1,0 if fill else 1.8)
  elif name=='pause':
   for x0 in (8,16):rr(c,x0-2,3.8,4,16.4,1.7,k)
  elif name=='drop':
   strokeicon(c,'M6 9L12 15L18 9',k,2.4)
  elif name=='check':
   strokeicon(c,'M4 12L9 17L20 6',k,2.4)
  elif name=='plus':
   strokeicon(c,'M4 12H20M12 4V20',k,2)
  elif name=='gear':
   strokeicon(c,'M3 7H8 M14 7H21 M3 17H12 M18 17H21',k)
   for x1,y1 in [(11,7),(15,17)]:dot(c,x1,y1,3,k,1,1.8)
  elif name=='square':rr(c,3,3,18,18,3,k,1,1.85)
  elif name=='profile':dot(c,12,12,9,k,1,1.85)
  elif name=='portrait':rr(c,5.5,2,13,20,2,k,1,1.85)
  elif name=='wide':rr(c,2,5.5,20,13,2,k,1,1.85)
  elif name=='tile':
   for j in range(3):rr(c,3.3+j*6.32,5,4.1,14,1,k,1,1.56)
  elif name=='anchor':
   strokeicon(c,'M5 6H19M7 6V12L4 15H20L17 12V6M12 15V21',k)
  else:raise KeyError(name)

def dropline(c,x,y,w,k=SELECT,a=1):
 for j in range(int(abs(w)/16)+1):
  d=min(7,abs(w)-16*j)
  sign=1 if w>=0 else -1
  line(c,x+16*j*sign,y,x+(16*j+d)*sign,y,2,k,a)

def grip(c,x,top=PIN_TOP,bottom=PIN_BASE,body=1,opacity=1,selected=0,hole=1,side=1,accent=0):
 if body<.001 or opacity<=.001:return
 y=(top+bottom)/2
 length=(bottom-top)*.5
 hi=y-length*body
 lo=y+length*body
 k=tint(SELECT,FLAME,accent)
 # The small split center grip repeats the physical space between endpoints.
 line(c,x,hi,x,lo,2.5,k,.76*opacity)
 for py,q in ((hi,hole),(lo,1)):
  r=9.6*max(0,q)*body
  if r<=0:continue
  dot(c,x,py,r+1.9,k,opacity)
  dot(c,x,py,r-1.6,WHITE,opacity)
  dot(c,x,py,(r-4.4)*selected,k,opacity)
 if body>.5:
  h=26*smooth(body,.5,1)
  rr(c,x-4.5,y-h,9,h*2,4.4,WHITE,opacity)
  rr(c,x-4.5,y-h,9,h*2,4.4,k,opacity,2.6)
def bracket(c,x1,x2,top=PIN_TOP,bottom=PIN_BASE,f=1,op=1):
 if op<=0 or f<=0:return
 n=(x2-x1)*f*.5
 for y in (top,bottom):
  line(c,x1,y,x1+n,y,2.2,SELECT,op*.77)
  line(c,x2,y,x2-n,y,2.2,SELECT,op*.77)
def measure(c,x1,x2,y,t=1,suffix=' px',value=None,integer=True):
 if t<=0:return
 v=int(round(x2-x1))if value is None else value
 p=word((str(v)if integer else str(round(v,1)))+suffix,27,555,-.017)
 mid=(x1+x2)/2
 if x2-x1-p.w>=76:
  for x,d in ((x1,1),(x2,-1)):
   line(c,x,y,mid-d*(p.w/2+17),y,1.9,SELECT,.76*t)
   line(c,x,y-6,x,y+6,1.9,SELECT,t)
 p.set(c,mid,y,.5,SELECT,t)
def toolkit(c,y=68,preview=0,export=0,mode=0,solid=1):
 # Full-width stationary document header.
 if solid>0:
  rr(c,-2,y-69,W+4,HHEAD+.5,0,tint(CLOUD,WHITE,.76),solid)
  line(c,0,y+64,W,y+64,1.4,PRIMARY,.13*solid)
 SIGN.draw(c,185,y,43)
 line(c,310,y-19,298,y+19,2.2,PRIMARY,.25)
 ui(c,'Sunday Fetch',342,y,30,PRIMARY,0,545)
 emblem(c,'drop',562,y+.8,24,FAINT)
 # Fill previews do not depend on a visible mouse pointer.
 p=tint(PRIMARY,SELECT,preview)
 if preview>0:rr(c,1402,y-34,206,68,17,SOFTBLUE,preview)
 emblem(c,'play',1445,y+.2,28,p,preview>.5)
 ui(c,'Preview',1522,y,27.5,p,.5,555)
 held=tint(PRIMARY,SELECT,export)
 rr(c,1631,y-35,193,70,19,held)
 emblem(c,'export',1671,y,31,WHITE)
 ui(c,'Export',1747,y,27.5,WHITE,.5,560)
def toolface(c,x,y,w,h,bright=False):
 k=WHITE if bright else CARBON
 # A crisp small offset promotes this one functional layer. No glass.
 rr(c,x-w/2,y-h/2+4,w,h,28,BLACK,.055)
 rr(c,x-w/2,y-h/2,w,h,28,k)
 if bright:rr(c,x-w/2,y-h/2,w,h,28,PRIMARY,.16,1.5)
def button(c,x,y,w,icon,text,active=0,sel=0,bright=False):
 ink=CARBON if bright else WHITE
 idle=0x3f4350
 if active>0:
  rr(c,x-w/2,y-35,w,70,17,SELECT if bright else WHITE,active)
 k=tint(ink,WHITE if bright else CARBON,active)
 p=word(text,28.5,555,-.022)
 span=p.w+46
 if icon:
  emblem(c,icon,x-span/2+16,y,33,k)
  p.set(c,x-span/2+46,y+.25,0,k)
 else:p.set(c,x,y,.5,k)

def dock(c,y=CY,pin=0,repeat=0,spacing=64,mode=0,bright=False,expand=1):
 width=810+108*expand
 left=960-width/2
 toolface(c,960,y,width,98,bright)
 dock_guts(c,left,y,width,pin,repeat,spacing,bright)
def dock_guts(c,left,y,width,pin,repeat,spacing,bright=False):
 button(c,left+127,y,222,'pin','Pin ends',pin,bright=bright)
 button(c,left+352,y,192,'repeat','Repeat',repeat,bright=bright)
 k=CARBON if bright else WHITE
 line(c,left+465,y-20,left+465,y+20,1.5,k,.23)
 ui(c,'Spacing',left+499,y,27,k,0,500,o=.75)
 x=left+width-128
 rr(c,x-99,y-32,203,64,15,k,.07 if bright else .125)
 p=word(str(int(round(spacing))),28,560,-.025)
 p.set(c,x-21,y,1,k)
 ui(c,'px',x-11,y+2,25,k,0,485,o=.82)
 emblem(c,'drop',x+71,y+1,23,k)
def rod_label(c,x,y,text,icon='pin',k=SELECT,open=1):
 if open<=0:return
 p=word(text,28,553,-.022)
 w=p.w+49 if icon else p.w
 with cropped(c,x-(w*.5+3)*open,y-31,(w+7)*open,62):
  if icon:emblem(c,icon,x-w/2+17,y,32,k)
  p.set(c,x+w*.5,y,1,k)
def handle_slot(c,x1,x2,y,use=1):
 w=x2-x1
 if w<=0 or use<=0:return
 line(c,x1,y,x2,y,2.3,SELECT,.43*use)
 for x in (x1,x2):
  dot(c,x,y,6,SELECT,use)
  dot(c,x,y,3.5,WHITE,use)

def focus_card(c,fold,lift,y0,value,k1=0):
 # Collapse around the numeric inspector, then bring only that control
 # into the cloth room. The hard edit preserves its center and geometry.
 width=lerp(918,283,fold)
 h=lerp(98,90,fold)
 x=960
 y=lerp(y0,540,lift)
 left=x-width/2
 radius=lerp(28,21,fold)
 rr(c,left,y-h/2+4,width,h,radius,0x390e10,.055+.065*fold)
 rr(c,left,y-h/2,width,h,radius,CARBON)
 first=left+127-501*fold
 if first+355>left:
  with cropped(c,left+4,y-h/2+4,width-8,h-8,radius-4):
   button(c,first,y,222,'pin','Pin ends',.18)
   button(c,first+225,y,192,'repeat','Repeat',1.)
   line(c,first+338,y-20,first+338,y+20,1.5,WHITE,.23*(1-smooth(fold,.5,.75)))
 f=fold
 with move(c,x,y):
  if f<1:
   w=203*(1-.39*f)
   cx=lerp(331,53,f)
   rr(c,cx-w/2-2*f,-32,w,64,15,WHITE,.125*(1-f))
   if f<.67:
    with move(c,lerp(402,93,f),1,1-smooth(f,.13,.67)):
     emblem(c,'drop',0,0,23,WHITE)
  label_word=word('Spacing',27,500,-.023)
  ui(c,'Spacing',lerp(40+label_word.w/2,-53,f),lerp(0,-.2,f),27+5*f,WHITE,w=500,o=.75+.25*f)
  # Keep the number right-aligned as the beat changes.
  ui(c,str(round(value)),lerp(310,67,f),-f,28+7*f,WHITE,a=1,w=565)
  ui(c,'px',lerp(320,77,f),lerp(2,1.3,f),25+5*f,WHITE,a=0,w=475,o=.82-.02*f)
