"""The invented Huekin interface. Roles, lightness ramps, pins, targets and live output."""
from join import *
SURFACE=0xfffdfa
EDGE=0xded7d5
QUIET=0x73656e
TEXT=0x290f23
VIOLET=0x592cbe
FADED=0xede8e4
ACTION=0x6920d4
OK=0x005a43
OK_BG=0xccf0e2
WARN=0x9e3524
WARN_BG=0xffe6da
def icon(c,kind,x,y,col=TEXT,size=32,amount=1,change=0):
 with local(c,x,y,size/32):
  w=2.35
  p=sk.Path()
  if kind=='eye':
   p.moveTo(-14,0).cubicTo(-9,-12,9,-12,14,0).cubicTo(9,12,-9,12,-14,0).close()
   disk(c,0,0,4,col,1,w)
  elif kind=='check':
   p.moveTo(-10,0).lineTo(-3,7).lineTo(11,-8)
  elif kind=='right':
   p.moveTo(-5,-9).lineTo(4,0).lineTo(-5,9)
  elif kind=='down':
   p.moveTo(-7,-3.6).lineTo(0,3.4).lineTo(7,-3.6)
  elif kind in ('undo','redo'):
   d=-1 if kind=='redo' else 1
   p.moveTo(-4*d,-11).lineTo(-12*d,-4).lineTo(-4*d,3)
   p.moveTo(-11*d,-4).lineTo(5*d,-4).cubicTo(15*d,-4,15*d,11,5*d,11).lineTo(2*d,11)
  elif kind=='T':
   block(c,-11.5,-12.5,11.5,-9.1,col,a=amount)
   block(c,-1.7,-9.1,1.7,12.5,col,a=amount)
   return
  elif kind=='base':
   p.moveTo(-13,-12).lineTo(8,-12).lineTo(8,7).lineTo(-13,7).close()
   p.moveTo(-6,11).lineTo(13,11).lineTo(13,-6)
  elif kind=='pair':
   left=sk.Path().moveTo(-3,-8).lineTo(-7,-8)
   left.cubicTo(-18,-8,-18,8,-7,8).lineTo(-3,8)
   for d in (-1,1):
    with local(c,rot=-32+90*(1-d)):colorpath(c,left,col,1,w)
   p.moveTo(-6,3.72).lineTo(6,-3.72)
  elif kind=='pin':
   # The pin carries the protected color. When seated its head is level.
   with local(c,0,0,1,blend(39,0,change)):
    p.moveTo(-9,-12).lineTo(9,-12).lineTo(6,-9).lineTo(6,-3)
    p.lineTo(11,3).lineTo(-11,3).lineTo(-6,-3).lineTo(-6,-9).close()
    colorpath(c,p,col,1,w);colorpath(c,p,col,change)
    line(c,0,3,0,13,col,w)
   return
  elif kind=='alert':
   p.moveTo(-13,9).lineTo(-1,-12).quadTo(0,-14,1,-12).lineTo(13,9).quadTo(14,11,12,11).lineTo(-12,11).quadTo(-14,11,-13,9)
   line(c,0,-4,0,2,col,w)
   disk(c,0,6.6,1.45,col)
  elif kind=='site':
   p.addRoundRect(sk.Rect.MakeLTRB(-14,-11,14,11),3,3)
   p.moveTo(-14,-4).lineTo(14,-4)
   for i in [0,1,2]:disk(c,-10+i*3.4,-7.5,.87,col)
  elif kind=='ticket':
   p.moveTo(-14,-10).lineTo(14,-10).lineTo(14,-3).cubicTo(9,-3,9,3,14,3).lineTo(14,10)
   p.lineTo(-14,10).lineTo(-14,3).cubicTo(-9,3,-9,-3,-14,-3).close()
   for dy in (-6,0,6):line(c,3,dy-1,3,dy+1,col,1.9)
  elif kind=='sign':
   p.moveTo(-10,13).lineTo(-10,-13).moveTo(-13,-8).lineTo(9,-8).lineTo(14,-1).lineTo(9,6).lineTo(-13,6)
  elif kind=='picker':
   p.moveTo(-10,10).lineTo(-9,6).lineTo(2,-5).lineTo(5,-2).lineTo(-6,9).close()
   p.moveTo(-1,-8).lineTo(8,1).moveTo(3,-5).lineTo(9,-11).quadTo(15,-13,13,-7).lineTo(7,-1)
  elif kind=='tools':
   for j in range(2):
    yy=-6+12*j;xx=-4+8*j
    line(c,-13,yy,13,yy,col,w)
    disk(c,xx,yy,4,SURFACE)
    disk(c,xx,yy,4,col,1,w)
   return
  else:raise KeyError(kind)
  if amount>=.999:colorpath(c,p,col,1,w)
  else:outline(c,p,amount,col,w)
def toolbar(c,f,dy=0,mode='Date',preview=False):
 with local(c,0,dy):
  block(c,0,-2,1920,109,SURFACE)
  line(c,0,109,1920,109,EDGE,1.7)
  brand(c,164,54.5,50,TEXT,POP)
  doc=typeset(EVENT,37,495,-.016)
  detail=typeset(mode,37,455,-.013)
  divide=960+(doc.ink[2]-detail.ink[2])
  inline(c,EVENT,37,divide-30,54,TEXT,495,-.016,1)
  inline(c,mode,37,divide+30,54,QUIET,455,-.013,0)
  line(c,divide-7,70,divide+7,39,0xb6abaf,2.4)
  for i,key in enumerate(('undo','redo')):icon(c,key,1494+67*i,54,TEXT if i==0 else 0xc3b7be)
  line(c,1626,33,1626,74,EDGE,1.7)
  icon(c,'eye',1682,55,TEXT,35)
  write(c,'Preview' if not preview else 'Editing',32,1776,54,TEXT,484,-.01)
def header(c,alpha=1,dy=0):
 with group(c,alpha):toolbar(c,0,dy)
@lru_cache(maxsize=3072)
def ramp_colors(seed):
 # Sample an actual constant-hue locus through the chosen swatch. Chroma falls
 # near white and black. The original swatch occupies its measured OKLab L.
 L,x,y=lab(seed if seed!=BLANC else LIGHT)
 at=lab(seed)[0]
 tones=np.linspace(0,1,73).tolist()
 colors=[]
 for a in tones:
  factor=(sin(pi*a)/max(.19,sin(pi*L)))**.70
  colors.append(color(a,x*factor,y*factor))
 for i,k in enumerate(tones):
  if abs(k-at)<.004:
   colors[i]=seed
   break
 else:
  j=sum(k<at for k in tones)
  tones.insert(j,at);colors.insert(j,seed)
 return colors,tones
def lightbar(c,x,y,w,h,seed,t=1,active=0,side=1,scope=True):
 # This is the functional ruler used in both the editor and its close view.
 colors,values=ramp_colors(seed)
 if side<0:colors=colors[::-1];values=[1-v for v in values[::-1]]
 shader=linear_fill((x,y,x+w,y),colors,values)
 block(c,x,y-h/2,x+w,y+h/2,shader,min(h*.17,13))
 block(c,x,y-h/2,x+w,y+h/2,TEXT,min(h*.17,13),.125,1.65)
 a=lab(seed)[0]
 if side==-1:a=1-a
 tx=x+a*w
 ticks=40 if w>870 else 28
 if t>.001:tint_ticks(c,x+w*.5,y+h/2+12,w,a,seed,TEXT,.7*t,ticks)
 radius=h*.46+active*2.7
 if scope:
  with local(c,tx,y,radius/51):
   disk(c,0,0,54,TEXT,.085)
   disk(c,0,0,53,TEXT,.26)
   disk(c,0,0,50,BLANC)
   disk(c,0,0,39,seed)
   disk(c,0,0,39,TEXT,.19,1.4)
 else:
  line(c,tx,y-h*.51,tx,y+h*.51,TEXT,6)
  line(c,tx,y-h*.51,tx,y+h*.51,BLANC,4.2)
 return tx
def tether(c,x1,x2,y,d,power=1,col=TEXT,w=3.1):
 # An S keeper made out of two opposing quarter circles.
 p=sk.Path().moveTo(x1,y+d).lineTo((x1+x2)/2-42,y+d)
 p.cubicTo((x1+x2)*.5+3,y+d,(x1+x2)*.5-3,y-d,(x1+x2)*.5+42,y-d)
 p.lineTo(x2,y-d)
 outline(c,p,power,col,w)
def choose(c,x,y,z,title,ink,bg,active=0,ready=1):
 a=1-.065*active
 with local(c,x,y,z*a):
  w=204 if title=='Pair' else 248
  block(c,-w/2,-49,w/2,49,bg,25)
  icon(c,'pair' if title=='Pair' else 'check',-w*.24,1,ink,39,ready)
  write(c,title,43,26,0,ink,507,-.018)
def readout(c,x,y,pair,z=1,showstate=1):
 with local(c,x,y,z):
  col=OK if pair.value>=4.5 else WARN
  if showstate:
   block(c,-123,-39,123,39,OK_BG if pair.value>=4.5 else WARN_BG,16)
   icon(c,'check' if pair.value>=4.5 else 'alert',-79,0,col,32)
  write(c,pair.readout,44,19 if showstate else 0,0,col if showstate else TEXT,501,-.018,num=True)
def switch_pin(c,x,y,pinned=0,press=0):
 with local(c,x,y,1-.10*press):
  a=pinned
  block(c,-35,-35,35,35,change(SURFACE,TEXT,a),17)
  block(c,-35,-35,35,35,TEXT,17,.29+.3*a,2)
  icon(c,'pin',0,0,change(TEXT,LIGHT,a),35,change=a)
def anchor_icon(c,x,y,v,z=1):
 with local(c,x,y,z):
  block(c,-33,-33,33,33,v,12)
  block(c,-33,-33,33,33,BERRY,12,.17,1.6)
def inspector_half(c,x,y,role,v,pinned=0,press=0,active=0,arrive=1,rail=True):
 fg=role=='Text'
 b=100
 icon(c,'T' if fg else 'base',x+17,y,TEXT,36)
 inline(c,role,42,x+57,y,TEXT,506,-.014,0)
 switch_pin(c,x+563,y,pinned,press)
 if rail:lightbar(c,x,y+132,599,107,v,t=arrive,active=active,side=1 if fg else -1)
 anchor_icon(c,x+33,y+291,v)
 write(c,web(v),47,x+105,y+291,TEXT,474,-.012,0,num=True)
 icon(c,'down',x+386,y+292,QUIET,32)
 icon(c,'picker',x+566,y+290,QUIET,36)
def strap(c,f,pair=LOST,connected=1,pinned=0,rails=True):
 # One uninterrupted color instrument. The protected color never changes during
 # the other side's solve. All labels and the readout are computed from the pair.
 x1,x2=128,1193
 y=596
 inspector_half(c,x1,y,'Text',pair.ink,rail=rails)
 inspector_half(c,x2,y,'Background',pair.field,pinned,rail=rails)
 for d in (-1,1):
  p=sk.Path().moveTo(960+d*228,728).lineTo(960+d*192,728)
  p.cubicTo(960+d*155,728,960+d*168,700,960+d*116,700)
  outline(c,p,.28+.72*connected,TEXT,3.4,opacity=.39+.46*connected)
 if connected<.53:choose(c,960,700,1,'Pair',BOOK,TEXT,hump(f,635,655))
 else:choose(c,960,700,1,'Paired',BOOK,OK,hump(f,642,658),openup(f,642,659))
 readout(c,960,885,pair,.9)
def editor_demo(c,f):
 canvas(c,SURFACE)
 toolbar(c,f)
 display('Pair the text with its background.',108,445,-.022).ink(c,960,306,TEXT)
 line(c,128,471,1792,471,EDGE,2)
 strap(c,f,LOST if f<800 else FIXED,s(f,626,655),s(f,850,870))
