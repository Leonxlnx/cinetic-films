"""Editorial crops of documented DeepL Translator interactions.

The formality menu is measured from the Help Center. The alternatives popover
follows the Translator example in DeepL's alternatives feature page. Text
in the editor and suggested alternatives are original, plausible examples.
"""
from crease import *
import castshadow

FORMAL='Formal tone'
FRIEND='Informal tone'
AUTO='Automatic'
OPTIONS=(FORMAL,FRIEND,AUTO)
ORIGINAL='Do you have a minute?'
FORM='Haben Sie eine Minute?'
CASUAL='Hast du eine Minute?'
ENDING='Hast du einen Moment?'
PRESS_INK=0xff0f2b46
PRESS_BLUE=0xff1b3bb2
PRESS_ACTIVE=0xfff2fbff
PRESS_SELECTED=0xffe0f6ff
SUBTLE=0xff6f6f6f

def check(c,x,y,k=1,color=INK,size=28):
 if k<.001:return
 p=path([(x-size*.47,y+.01*size),(x-.15*size,y+.29*size),(x+size*.50,y-.364*size)],False)
 if k<.999:
  m=sk.PathMeasure(p,False)
  segment=sk.Path();m.getSegment(0,m.getLength()*k,segment,True);p=segment
 stroke(p,c,size*.096,color,rounded=False)
def arrow(c,x,y,size,color,open_value=0):
 c.save()
 c.translate(x,y);c.rotate(180*open_value);icon(c,'ChevronDown',0,0,size,color)
 c.restore()
def tag(c,name,x,y,size=54,col=INK,rise=0,expanded=0,opacity=1,w=500):
 m=U(name,size,0,0,w=w,align=0)
 color=alpha(col,opacity)
 m.draw(c,color,dx=x,dy=y-rise)
 arrow(c,x+m.w+size*.98,y-rise,size*1.72,color,expanded)
def toolbar(c,position,height,language='German',tone='Formal tone',alpha_=1,small=False):
 x,y=position
 tag(c,language,x,y,height,col=INK,opacity=alpha_)
def header_pair(c,t,arrive=0,depart=1,opacity=1):
 a=arrive
 w=e(a,.02,.56);i=e(a,.19,.88);z=e(a,.34,1.)
 x=1141
 x0=547
 # Current selector ordering and exact 24-unit switch glyph from the web translator.
 tag(c,'English',x0+68*(1-w),0,59,INK,opacity=w*opacity)
 icon(c,'SwitchHorizontal',960,0,76,alpha(INK,opacity*i))
 tag(c,'German',x-24-50*(1-z),0,59,INK,opacity=z*opacity)
def trigger(c,label,open_q,hold=0,new=None,change=0,opacity=1):
 # 2x Help Center reference coordinates. Right edge stays at x=422.
 sz=28.1
 old=U(label,sz,0,0,500,align=0)
 nxt=U(new or label,sz,0,0,500,align=0)
 current=mix(INK,BLUE,e(open_q,0,.4))
 anchor=341
 left=anchor-lerp(old.w,nxt.w,change)-25
 rect(c,left-.7,39,423,103,alpha(BORDER,opacity),7.4)
 rect(c,left+1.3,41,421,101,alpha(mix(WHITE,HOVER,min(1,open_q+hold)),opacity),5.4)
 c.save()
 clip(c,left+2,43,351,99)
 if change<.38:
  old.draw(c,current,dx=anchor-old.w,dy=70,opacity=opacity)
 elif new:
  nxt.draw(c,current,dx=anchor-nxt.w,dy=70,opacity=opacity)
 c.restore()
 arrow(c,373,71,48,alpha(current,opacity),open_q)
def form_menu(c,t,at,choose,last,current,x,y,scale,show=1,line=0,extend=0,instant=False,trim=0):
 """Show and select an item with the corresponding check and collapsed value.

 x, y is the centre of the measured 390 × 244 list, not the trigger.
 """
 if show<=.00001:return
 a=roll(t,at,at+16);z=gentle(t,choose+13,choose+29)
 q=a*(1-z)
 active=e(t,choose-14,choose-7)*(1-e(t,choose+4,choose+15))
 pressed=bump(t,choose-3,choose+1,choose+6)
 change=e(t,choose+3,choose+15)
 c.save()
 c.translate(x,y);c.scale(scale,scale);c.translate(-227,-250)
 if line>0:
  span=205+extend
  rule(c,(227-span+trim/scale,124),(227+span,124),1.9,alpha(BORDER,line*show),False)
 trigger(c,OPTIONS[last],q,bump(t,at-8,at,at+6),OPTIONS[current],change,show)
 if q<.001:
  c.restore();return
 c.save()
 c.translate(0,-8*(1-q))
 l=31;w=392;top=127;h=246
 hq=lerp(2,h,q)
 clipq=limit(q*2.7)*show
 # Close shadows preserve the hierarchy of menu over text.
 castshadow.shadow(c,l,top,w,hq,4.3,clipq,[(1.55,4.3,.105)])
 rect(c,l,top,l+w,top+hq,alpha(BORDER,clipq),4)
 rect(c,l+2,top+2,l+w-2,top+hq-2,alpha(WHITE,clipq),2.6)
 c.save();clip(c,l+1.85,top+1.85,l+w-1.85,top+hq-1.85)
 for j,label in enumerate(OPTIONS):
  cy=177+j*70
  reveal=press(t,at+2+j*1.6,at+14+j*1.6)
  y1=cy+5*(1-reveal)
  if j==current and active>.001:
   rect(c,l+1.9,cy-35,l+w-1.9,cy+35,alpha(mix(HOVER,BORDER,pressed),active*show))
  label_ink=U(label,28.1,69,cy,500,align=0)
  label_ink.draw(c,INK,dy=y1-cy+1.86*pressed*(j==current),opacity=reveal*show)
  if j==last:
   check(c,366,y1,1-e(t,choose-1,choose+4),alpha(INK,show*reveal))
  if j==current:
   check(c,366,y1,e(t,choose+1,choose+8),alpha(INK,show*reveal))
 c.restore();c.restore();c.restore()

def star(c,x,y,r,color):
 # Four curved points in the illustrated Translator tab.
 p=path([(x,y-r),(x+.3*r,y-.3*r),(x+r,y),(x+.3*r,y+.3*r),
         (x,y+r),(x-.3*r,y+.3*r),(x-r,y),(x-.3*r,y-.3*r)])
 c.drawPath(p,use(color))
def alternatives_icon(c,x,y,scale,color=PRESS_BLUE):
 c.save();c.translate(x,y);c.scale(scale,scale)
 for x0,y0,r in [(-14,-15,9.5),(-23,0,6.4),(-14,15,9.5)]:star(c,x0,y0,r,color)
 for row in (-15,0,15):rule(c,(1,row),(28,row),3,color,False)
 c.restore()
def book(c,x,y,size,col=PRESS_INK):
 c.save();c.translate(x,y);c.scale(size/56,size/56)
 stroke(path([(0,-17),(-13,-24,-27,-17),(-27,20),(-14,14,0,20),(14,14,27,20),(27,-17),(13,-24,0,-17)]),c,3,col)
 rule(c,(0,-17),(0,20),3,col)
 c.restore()
def alternative_window(c,t,open_at=1612,choose=1680,x=1180,y=635,scale=1.02):
 """x, y is the centre of the two-item popover."""
 q=press(t,open_at,open_at+18)
 off=gentle(t,choose+10,choose+28)
 q*=1-off
 if q<=.000001:return
 hover=e(t,choose-26,choose-16)*(1-e(t,choose+2,choose+15))
 down=bump(t,choose-3,choose,choose+5)
 width=848;h=363
 c.save()
 c.translate(x,y-18*(1-q));c.scale(scale,scale)
 c.translate(-width/2,-h/2)
 vis=max(0,q*h)
 op=e(q,0,.44)
 rad=24
 castshadow.shadow(c,1,0,width-2,vis,rad,op,[(5.3,11.65,.158)])
 rect(c,0,0,width,vis,alpha(0xffeaeaea,op),rad)
 rect(c,1,1,width-1,vis-1,alpha(WHITE,op),rad-1)
 rr=sk.RRect.MakeRectXY(sk.Rect.MakeLTRB(1,1,width-1,vis-1),rad-1,rad-1)
 c.clipRRect(rr,doAntiAlias=True)
 rect(c,0,0,364,120,alpha(PRESS_ACTIVE,op))
 alternatives_icon(c,73.75,61,1,alpha(PRESS_BLUE,op))
 U('Alternatives',36,135,74.5,600,align=0,base=True,tr=-.011).draw(c,PRESS_BLUE,opacity=op)
 book(c,452,61,56,alpha(PRESS_INK,op))
 U('Dictionary',36,515,74.5,600,align=0,base=True,tr=-.009).draw(c,PRESS_INK,opacity=op)
 rule(c,(728,1),(728,120),1.5,alpha(0xffe8e8e8,op),False)
 for direction in (1,-1):rule(c,(769,61+18*direction),(805,61-18*direction),3,alpha(PRESS_INK,op),False)
 rule(c,(0,120),(width,120),1.5,alpha(0xffe8e8e8,op),False)
 for j,name in enumerate(['Moment …','Augenblick …']):
  if not j and hover>0:
   rect(c,1,121,width-1,241,alpha(mix(PRESS_ACTIVE,PRESS_SELECTED,down),hover))
  show=press(t,open_at+3+2*j,open_at+18+2*j)
  U(name,48,49,181+121*j,400,align=0).draw(c,mix(PRESS_INK,PRESS_BLUE,hover*(j==0)),
      dy=6*(1-show)+2*down*(j==0),opacity=op*show)
  if not j:rule(c,(13,242),(width-13,242),1.5,alpha(0xffe8e8e8,op),False)
 c.restore()

def formal_crop(c,t,second=False,layout=0):
 if second:
  choose=1045;at=998
  last=0;current=1
 else:
  choose=704;at=657
  last=2;current=0
 hold_begin=at-28;leave=choose+28
 appear=roll(t,hold_begin,at-2)
 depart=e(t,leave,leave+25)
 horizontal=layout==0 or (layout==2 and not second)
 if horizontal:
  # Lower right list. The button above is included in the visual centre.
  x0=1327;y0=635;size=1.96
  title= T('Go informal.' if second else 'Try formal.',128 if second else 143,488,525)
  offset=0
 else:
  x0=922;y0=727;size=1.73
  title=T('Go informal.' if second else 'Try formal.',150,960,224)
  offset=0
 fi=title.part('informal' if second else 'formal')
 title.accent(c,'informal' if second else 'formal')
 form_menu(c,t,at,choose,last,current,x0,y0+offset,size,appear,1,34)
def alternative_crop(c,t,layout=0):
 line=T('Pick an alternative.',119,X,190)
 line.accent(c,'alternative')
 target=U(CASUAL,92,X,414)
 m=target.part('Minute')
 rect(c,m.box[0]-8,m.box[1]-15,m.box[2]+8,m.box[3]+15,PRESS_SELECTED,7)
 target.draw(c,PRESS_INK)
 alternative_window(c,t,x=m.x-93,y=721,scale=1.22)
def bilingual(c,t,second=False):
 # A crop through the language header and toolbar in the help example.
 rule(c,(0,350),(W,350),2,BORDER,False)
 rule(c,(0,511),(W,511),2,BORDER,False)
 rule(c,(960,511),(960,H),2,BORDER,False)
 tag(c,'English',87,272,48)
 icon(c,'SwitchHorizontal',960,272,61,INK)
 tag(c,'German',1044,272,48)
 c.save();c.translate(1822,433);c.scale(1.70,1.70);c.translate(-422,-71)
 trigger(c,OPTIONS[int(second)],0)
 c.restore()
 U(ORIGINAL,75,84,657,align=0).draw(c,INK)
 U(CASUAL if second else FORM,75,1044,657,align=0).draw(c,INK)

def compare(c,pose):
 k,t,variant=pose
 if k==1:formal_crop(c,t,False,variant)
 if k==2:formal_crop(c,t,True,variant)
 if k==3:bilingual(c,t)
 if k==4:alternative_crop(c,t,variant)

