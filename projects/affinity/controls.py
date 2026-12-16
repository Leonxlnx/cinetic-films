"""Details of the desktop Studios, redrawn in our own type for a motion study.

The Studio switcher is measured in units of one pixel at the resolution of
the help overview. x=0 is the outside of the frame just before its left end.
The two tool highlights are not intended to reproduce the app's branding.
"""
from stock import *
from banks import Bank, MAIN
import plate

NONE=0xff121212
HEADER=0xff151515
LINE=0xff191919
BAR=0xff363636
BUTTON=0xff292929
INPUT=0xff141414
TAB=0xff444444
TEXT=0xffe2e2e2
SOFT=0xffc7c7c7
SECONDARY=0xffafafaf
VECTOR=0xff09cee5
PIXEL=0xffdc88f4
LAYOUT=0xffee957f
PICK=0xff466b8f
BLUE_LINE=0xff00aaff
ACTIVE=0xff1178ec
ICE=0xffe7f8ff
PARENT=0xff505050
COLORS={'Vector':VECTOR,'Pixel':PIXEL,'Layout':LAYOUT}

def v_symbol(c,X,Y,col,w=1.44):
 with at(c,X,Y):
  p=sk.Path()
  p.moveTo(-4.65,-3.3)
  p.cubicTo(-4.6,.6,-3.4,4.35,0,4.35)
  p.cubicTo(3.4,4.35,4.6,.6,4.65,-3.3)
  path(c,p,col,w)
  for sx in (-4.65,4.65):rect(c,sx-1.92,-6.45,3.84,3.81,col,.98,w)
  circle(c,0,4.45,2.25,col,w)

def studio_icon(c,name,x,y,col,bg):
 if name=='Vector':
  with at(c,x,y):
   v_symbol(c,0,0,col,1.58)
   circle(c,0,4.45,1.43,bg)
 elif name=='Pixel':
  circle(c,x,y,6.65,col,1.58)
  p=sk.Path()
  p.moveTo(x,y-3.68)
  p.cubicTo(x+2,y-3.68,x+3.68,y-2,x+3.68,y)
  path(c,p,col,1.56)
 elif name=='Layout':
  rect(c,x-6.55,y-6.98,5.51,13.96,col,.68,1.51)
  rect(c,x+1.94,y-6.98,5.57,5.47,col,.72,1.51)
  line(c,x+1.8,y+2.25,x+7.86,y+2.25,col,1.51,False)
  line(c,x+1.8,y+5.52,x+7.86,y+5.52,col,1.51,False)

# Left edge is 12.5. At the right edge the row is cropped before the fourth Studio.
STUDIO_W=(294-12.5)
STUDIO_S=W/STUDIO_W
def studio_pos(x,y=28):
 return (x-12.5)*STUDIO_S,y*STUDIO_S
def ui_text(c,label,size,x,y,col=TEXT,align=.5,weight=460,track=-.011):
 return say(c,label,size,x,y,col,'ui',align,True,track,weight)
def studio_bar(c,selected,y=0,replaced=False,emphasis=1):
 """A close-up deliberately limited to the first three controls."""
 with at(c,0,y,STUDIO_S,0,12.5,0):
  rect(c,8,-2,299,55,BAR)
  with inside(c,(10,1,293,51)):
   p=sk.Path()
   p.addRoundRect(box(14.55,9.33,386.44,36.98),17,17)
   with inside(c,p):
    band(c,[(0,10),(0,46)],[0xff1e1e1e,0xff292929],(12,9,390,38))
   spec=(('Vector',18.7,88.95,34.65,72.93,28.30),
         ('Pixel',109.3,79.7,128.8,160.36,27.87),
         ('Layout',191,92.9,211.45,248.32,29.28))
   for name,x,w,mark,lx,ly in spec:
    live=selected==name
    bg=tint(BUTTON,COLORS[name],emphasis)if live else BUTTON
    col=tint(SECONDARY,0xff090909,emphasis)if live else SECONDARY
    if live:rect(c,x,10.36,w,34.18,bg,13.75)
    studio_icon(c,name,mark,27.58,col,bg)
    if live and replaced:continue
    ui_text(c,name,13.86,lx,ly,col,.5,560 if live else 465,-.013)
  line(c,8,52.3,297,52.3,LINE,.8,False)

def glyph_eye(c,x,y,s=1,col=TEXT):
 with at(c,x,y,s):
  p=sk.Path()
  p.moveTo(-5.65,0);p.cubicTo(-1.85,-5.7,1.85,-5.7,5.65,0);p.cubicTo(1.85,5.7,-1.85,5.7,-5.65,0);p.close()
  p.addCircle(0,0,2.28);p.setFillType(sk.PathFillType.kEvenOdd)
  path(c,p,col)

def chevron(c,x,y,w=6,col=SOFT,r=1.1,rotate=0):
 with at(c,x,y,1,rotate):
  points(c,[(-w*.5,-w*.25),(0,w*.25),(w*.5,-w*.25)],col,r,False)

def lock(c,x,y,col):
 rect(c,x-3.8,y-1.25,7.6,6.89,col,1.21)
 rect(c,x-2.35,y-5.3,4.7,7,col,2.07,1.3)
def settings(c,x,y,col):
 with at(c,x,y):
  ring=sk.Path()
  ring.setFillType(sk.PathFillType.kEvenOdd)
  ring.addCircle(0,0,4.67)
  ring.addCircle(0,0,2.8)
  path(c,ring,col)
  for i in range(8):
   with at(c,0,0,1,45*i+19):rect(c,-.98,4,1.96,2,col,.4)

def panel_tabs(c,x,y,width=316,items=('Layers','Path Brushes','Quick FX','Styles'),chosen=0):
 with at(c,x,y):
  rect(c,0,0,width,37,HEADER)
  rect(c,7,8,4.75,21,TAB,2.37)
  px=20
  for i,name in enumerate(items):
   live=chosen==i
   weight=580 if live else 480
   g=letters(name,11.38,0,0,'ui',0,True,-.008,weight)
   gw=g.ink[2]-g.ink[0]
   if px+gw+14>width-20:break
   if live:rect(c,px,7.4,gw+14,22.26,TAB,3.3)
   more(c,g,WHITE if live else SOFT,px+7,19.5)
   px+=gw+15
  rect(c,width-18,11.5,13.7,13.7,SOFT,2.7,.98)
  chevron(c,width-11.11,18.3,6.2,TEXT,1.28)
def combo(c,label,x,y,w,h=25,col=TEXT,bg=BUTTON,weight=460,caret=True,mono=False):
 rect(c,x,y,w,h,bg,3.35)
 if label:ui_text(c,label,11.45,x+5.26,y+h*.51,col,0,weight)
 if caret is True:
  line(c,x+w-15,y+1,x+w-15,y+h-1,alpha(SECONDARY,.14),.87,False)
  chevron(c,x+w-7.5,y+h*.52,5.3,col,1.)
 if caret=='pair':
  chevron(c,x+w-8.5,y+h*.37,4.2,col,.9,180)
  chevron(c,x+w-8.5,y+h*.68,4.2,col,.9)
def layers_chrome(c,width=316):
 panel_tabs(c,0,0,width)
 rect(c,0,37,width,39,BAR)
 ui_text(c,'Opacity:',11.45,5.2,57,TEXT,0,525)
 combo(c,'100 %',56.5,44,65,24,TEXT,INPUT)
 combo(c,'Normal',124.1,44,width-161,24,TEXT,BUTTON,470,'pair')
 settings(c,width-23.9,56.6,TEXT)
 lock(c,width-9,56.6,SOFT)
 line(c,0,75.44,width,75.44,LINE,1.75,False)

def type_symbol(c,kind,x,y,col):
 with at(c,x,y):
  if kind=='photo':
   rect(c,-4,-5.2,8,10.4,col,.6,.81)
   circle(c,-1.2,-2.14,.86,col)
   points(c,[(-3.52,3.78),(-.58,.44),(.42,1.36),(1.6,-.46),(3.44,2.53)],col,.75,False)
  elif kind=='bank':
   p=sk.Path()
   p.moveTo(-3.4,-5.8)
   p.cubicTo(4,-4.59,-4,4.85,3.14,5.81)
   path(c,p,col,.84)
   circle(c,-3.4,-5.8,.93,col,.68)
   circle(c,3.14,5.71,.93,col,.68)
   line(c,3.52,-5.42,-3.52,5.53,col,.8)
   circle(c,3.52,-5.42,.84,col,.65)
   circle(c,-3.52,5.53,.84,col,.65)
  elif kind=='hsl':
   circle(c,0,0,4.51,col,1.1)
   p=sk.Path();p.moveTo(-3.16,3.16)
   p.cubicTo(-8.1,-2.57,-1.98,-8.19,3.16,-3.16);p.close()
   path(c,p,col)
  elif kind=='type':
   rect(c,-5,-5.4,10,10.8,col,1,.75)
   ui_text(c,'T',8,0,0,col,.5,490)
PREVIEWS='full'
def preview_box():
 return (0.,0.,float(H),float(H)) if PREVIEWS=='full' else (-488.,-120.,1570.,1570.)
def miniature(k):
 if PREVIEWS!='full':return -406.,0.,1.
 width=W-k.min_x
 z=min(H/width,1.)
 return .5*(H-z*width)-k.min_x*z,.5*H*(1.-z),z
def thumbnail(c,kind,x,y,size,grade=0,next_grade=None,step=0,clipped=False,k=MAIN,row=None):
 with at(c,x,y,size/H):
  rect(c,0,0,H,H,row if row is not None and kind=='hsl' else 0xff262626)
  if kind in ('bank','photo'):
   with inside(c,(0,0,H,H)):
    if kind=='bank':
     with at(c,*miniature(k)):
      with inside(c,k.clipping(outer=W)):
       if clipped:plate.place(c,grade,next_grade,step)
       else:rect(c,0,0,W,H,LIME)
    else:
     plate.place(c,grade,next_grade,step,rect=preview_box())
  elif kind=='hsl':
   # The two concentric tracks identify the HSL adjustment type.
   for r in [357,184]:
    p=sk.Path();p.addArc(box(540-r,540-r,r*2,r*2),-19,309)
    path(c,p,TEXT,52)
   circle(c,786,278,86,TEXT)
  elif kind=='type':ui_text(c,'M',760,H/2,H/2,TEXT)
def layer(c,kind,y,width=316,indent=0,selected=0,open=0,highlight=0,clipped=False,grade=0,
          next_grade=None,step=0,name=None,height=50,k=MAIN,visible=True,waiting=False):
 label={'photo':'Mississippi','bank':'Riverbank','hsl':'HSL Shift Adjustment','type':'Meander'}[kind]if name is None else name
 with at(c,0,y):
  row=tint(0xff333333,PICK,selected)
  if indent>0:rect(c,0,0,indent,height,PARENT)
  rect(c,indent,0,width-indent,height,row)
  line(c,indent,0,indent,height,LINE,.94,False)
  thick=height-1.2
  if waiting:rect(c,indent+17,.58,thick,thick,0xff262626)
  else:thumbnail(c,kind,indent+17,.58,thick,grade,next_grade,step,clipped,k,row)
  line(c,indent+16.68,0,indent+16.68,height,LINE,.87,False)
  line(c,indent+17.15+thick,0,indent+17.15+thick,height,LINE,.83,False)
  type_symbol(c,kind,indent+8.29,height*.5-5.46*open,SECONDARY)
  if open>0:chevron(c,indent+8.34,height*.5+10.11,6.33,alpha(TEXT,open),.92,-90*(1-open))
  x=indent+thick+27
  if label:
   font_size=fit(label,width-46-x,13.1,'ui',-.011,455)
   ui_text(c,label,font_size,x,height*.516,tint(TEXT,WHITE,selected),0,455)
  if visible:glyph_eye(c,width-20.75,height*.499,1.08)
  line(c,indent,height-.39,width,height-.39,LINE,1.,False)
  if highlight>0:rect(c,.7,.65,width-1.78,height-1.26,alpha(BLUE_LINE,highlight),0,1.33)
def layer_stack(c,z=1,level=1,hsl=0,select='photo',width=316,grade=0,next_grade=None,step=0,k=MAIN):
 """Open hierarchy, visible rows only."""
 layers_chrome(c,width)
 layer(c,'bank',76,width,0,int(select=='bank'),level,clipped=True,grade=grade,next_grade=next_grade,step=step,k=k)
 if level>0:
  with inside(c,(0,126,width,level*50*(1+hsl))):
   layer(c,'photo',126,width,16*level,int(select=='photo'),hsl,grade=grade,next_grade=next_grade,step=step)
   if hsl>0:
    layer(c,'hsl',176,width,32*level,int(select=='hsl'))
def handles(c,k,ix=2,power=1,scale=1,light=1,start=0,end=1080,mark=True):
 """Smooth path selected in blue. The direction handles share the tangent."""
 if light<=0:return
 col=alpha(ACTIVE,light)
 white=alpha(WHITE,light)
 with inside(c,(-48,start,2020,max(.01,end-start))):
  path(c,k.trace(),col,2.97*scale)
 if ix is not None and power>.001:
  x,y=k.node(ix)
  for xy in k.control(ix):
   if xy is None:continue
   u,v=xy
   a,b=mix(x,u,power),mix(y,v,power)
   line(c,x,y,a,b,col,2.15*scale)
   circle(c,a,b,4.44*scale,white)
   circle(c,a,b,4.44*scale,col,1.89*scale)
 if mark:
  for i,(y,x,_) in enumerate(k.v):
   if start<=y<=end:
    r=8.31*scale
    circle(c,x,y,r,col if i==ix else white)
    circle(c,x,y,r,white if i==ix else col,2.37*scale)
