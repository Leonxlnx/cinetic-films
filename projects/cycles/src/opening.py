"""A three-voice pickup. One e in the source line is the e in the next line, including in the move."""
from plates import *
REPORTS=('The PDF is blank.','Pages are blank.','My export’s blank.')
CLIENTS=('Pilot','Circa','Daymark')
THEME=('The PDF is','Pages are','My export’s')
SUBJECT='Exported PDFs are blank'
MASTER='ENG-421'
KEYS=(MASTER,'ENG-433','ENG-441')
THREE=title('Three customers',164.)
NUM=THREE.select('Three')
PEOPLE=THREE.select('customers')
CHORUS=tuple(THREE.select(k) for k in ('T','hr','ee'))
TARGET=title('report the same bug.',144.,X,619.)
SAME=TARGET.select('same')
VERB=TARGET.select('report the')
BUG=TARGET.select('bug.')
PROMISE=title('Track it once in Linear.',156.)
TRACK=PROMISE.select('Track it')
ONCE=PROMISE.select('once')
NAME=PROMISE.select('in Linear.')
W_FROM=title('same',252.)
W_TO=title('once',252.)
EE0=W_FROM.select('e')
EE1=W_TO.select('e')
EC0=EE0.anchor()[0]
EC1=EE1.anchor()[0]
SAME_X,SAME_Y=SAME.anchor()
ONCE_X,ONCE_Y=ONCE.anchor()
SAME_E=TARGET.select('e',2).anchor()[0]
ONCE_E=PROMISE.select('e',0).anchor()[0]
DARK_SAME=0xFF342F70
FINAL_INK=0xFF101118

@memo(3)
def voices(i):
 p=title(REPORTS[i],87.,track=-.012)
 s=p.select(THEME[i]);b=p.select('blank.')
 return p,s,b
def customer_ink(f):
 """The three original inks leave the heading one at a time as the corresponding reports arrive."""
 return [color(c,WHITE,smooth(f,t-4.,t+6.)) for c,t in zip(TRIO,(25.,36.,47.))]
def first_ink(d,f,scale,x,y,nx,ny,first,u0,u1):
 with d.pose(x-nx*scale,y-ny*scale,scale):
  if f>=53.:d.text(NUM,WHITE)
  else:
   for ink,tint in zip(CHORUS,customer_ink(f)):d.text(ink,tint)
def pickup(d,f):
 """Three at large scale. One continuous expansion into its native phrase."""
 three=NUM
 nx,ny=three.anchor()
 shift=ease(f,9.,32.)
 up=ease(f,22.,43.)
 backdown=ease(f,85.,111.)
 scale=(mix(259./164.,1.,shift)-.105*up+.019*backdown)
 top=Y-223.*up+127.*backdown
 x=X+(nx-X)*scale*shift
 first=1.-smooth(f,9.,29.)
 u0=-71.-190.*smooth(f,9.,30.)
 u1=75.+220.*smooth(f,9.,30.)
 if first>.002:
  hot=183.*sin(f*.096-.88)
  plate(d,u0,u1,0xFF151929,first*.69,X,Y,.76,hot,PERI)
  for iu,u in enumerate((u0,u1)):
   acetate(d,u,first*.98,85.,420.,hot*(1.-2*iu),PERI if iu==0 else IRIS,1. if iu==0 else -1.)
 if f>9.:
  # Pressure of an entire new word displaces the first by precisely its required measure.
  left=x+(three.ink[2]-nx+max(19.,(PEOPLE.ink[0]-three.ink[2])*shift))*scale
  front=out(f,13.,31.,2.33)
  reveal=scale*(.48+.52*shift)
  if front>.005:
   base=top+(PEOPLE.baseline-ny)*scale
   liftbase(d,PEOPLE,left+21.*(1.-front),base,reveal,color(SILVER,WHITE,shift),smooth(f,13.,21.),0.,blur=(1.-front)*4.5)
 first_ink(d,f,scale,x,top,nx,ny,first,u0,u1)
def receipt(d,f,i):
 """A customer line arrives from behind its mark. All three share the same position of blank."""
 p,subject,blank=voices(i)
 entry=(23.,34.,45.)[i]
 if f<entry:return
 u=out(f,entry,entry+13.)
 lock=ease(f,79.+.18*i,92.+.18*i)
 group=ease(f,80.,95.)
 press=smooth(f,85.,102.)
 unload=ease(f,77.+i,87.+i)
 edge=1.
 top=Y+93.+(i-1)*118.+168.*(1.-ease(f,22.,43.))
 y=mix(top,SAME_Y,lock)
 x=SAME_X+75.*(1.-group)
 wh=mix(1.,1.26,press)
 # Source lines are baseline aligned at the colored word.
 bx,by=blank.anchor();sy=y-by
 tx=x-bx
 markx=574.
 show=out(f,entry,entry+10.)
 mark_y=top+21.*(1.-show)
 mx=mix(markx,markx-59.,unload)
 a=1.-smooth(f,77.+i,87.+i)
 if a>.002:
  avatar(d,i,mx,mark_y,66.*show*(1.-.21*unload),a=a,turn=-15.*(1.-show))
 if unload<.999:
  scale=(1.-.118*unload)*(.89+.11*u)
  right=x-(bx-subject.ink[2])-78.*unload
  old_y=top+55.*(1.-u)
  baseline=old_y+(p.baseline-by)*scale
  with d.cut((518.,top-58.,x-90.,top+65.)):
   liftbase(d,subject,right,baseline,scale,color(SILVER,WHITE,.6),min(1.,u*1.3)*(1.-unload),1.)
 if f<106.:
  p0=out(f,entry+2.,entry+14.,2.8)
  y+=35.*(1.-p0)
  # Thin planes carrying the three exact instances of the shared word align.
  top0=top-56.
  btm0=top+56.
  xl=x-220.;xr=x+218.
  if f<78.:
   with d.cut((xl,top0,xr,btm0)):
    liftword(d,blank,x+(1.-p0)*45.,y,wh,TRIO[i],p0)
  else:
   # As they approach, each gives up space to its neighbor.
   pad=mix(56.,23.,group)
   upper=(-280.,-pad,pad)[i]
   lower=(-pad,pad,280.)[i]
   # Rotate the two boundaries together into the diagonal cut.
   mid=Y+93.+(SAME_Y-(Y+93.))*group
   turn=ease(f,85.,95.)
   with d.pose(x,mid,angle=45.*turn):
    with d.cut((-366.,upper-1.,366.,lower+1.)):
     with d.pose(angle=-45.*turn):
      liftword(d,blank,0.,y-mid,wh,TRIO[i],edge)
def fork(d,f,ink,sign,inframe,outframe,active=1.):
 """A horizontal type surface turns towards or away from its baseline."""
 enter=out(f,inframe,inframe+16.,2.8)
 leave=inn(f,outframe,outframe+13.,1.7)
 turn=1.-enter+leave
 if turn>.997 or active<.002:return
 x,y=ink.anchor()
 angle=turn*pi*.5
 with d.pose(x,y+sign*44.*(leave-(1.-enter)),1.-.081*turn,cos(angle)):
  with d.pose(-x,-y):d.text(ink,color(WHITE,SILVER,turn),active*(1.-turn**4))
def report(d,f):
 """Resolve three lines into one. Keep the two outside actions tied to same."""
 if f<87.:return
 rise=out(f,97.,109.)
 settle=out(f,95.,115.)
 center_start=SAME_X
 if f<181.:
  fork(d,f,VERB,-1.,96.,160.)
  fork(d,f,BUG,-1.,100.,161.)
 if f<171.:
  spread=44.*(1.-settle)+36.
  cuts=(-spread,spread)
  # The same three tones persist in the merged word before seating into indigo.
  if f>=97.:
   ink=[color(c,IRIS,smooth(f,112.+i*5,146.+i*4)) for i,c in enumerate(TRIO[::-1])]
   opening=1.-rise
   cuts=(-24.-12.*rise,24.+12.*rise)
   with d.pose(s=.84+.16*rise,pivot=(SAME_X,SAME_Y)):
    faceted(d,SAME,cuts,ink,None,SAME_X,SAME_Y,1.)
  if 111<f<149:
   with d.cut(SAME.path):
    u=mix(-165.,185.,smooth(f,111.,149.))
    hardlight(d,u,42.,.63,0.,SAME_X,SAME_Y,IRIS)

def claimpose(f):
 """Common e moves once across the splice between same and once."""
 up=ease(f,171.,191.)
 release=ease(f,207.,236.)
 sx=144./252.+up*(1.-144./252.)-release*(1.-156./252.)
 x=SAME_E+(EC1-SAME_E)*up+(ONCE_E-EC1)*release
 y=SAME_Y+(Y-SAME_Y)*up+(ONCE_Y-Y)*release
 return x,y,sx
def placepivot(d,ink,anchor,x,y,s,c,a=1.,dx=0.,dy=0.):
 with d.pose(x+dx-s*anchor,y+dy-Y*s,s):
  d.text(ink,c,a)
def splice(d,f):
 """The e remains registered to the last e in same while new letters come in from the right."""
 x,y,s=claimpose(f)
 outer=ease(f,180.,208.)
 # Ease into the letters then hold a constant traverse through the stems.
 u=tween(f,175.,1350.,184.,410.,201.,-360.,213.,-1310.,e=norm)
 if f<183.:
  placepivot(d,W_FROM,EC0,x,y,s,IRIS)
  if f<175.:return
 if f<212.:
  with d.cut(section(u,BORDER)):
   stock(d)
  if f>=183.:
   with d.cut(section(-BORDER,u+.62)):
    placepivot(d,W_FROM,EC0,x,y,s,IRIS)
  width=crest(f,174.,191.,214.)
  with d.cut(section(u+98.*width-.51,BORDER)):
   placepivot(d,W_TO,EC1,x,y,s,BLUE)
  # Each narrow face carries only its own slice of the ink. Their edges meet exactly.
  for j,(delta,w,op) in enumerate(((98.,51.,.68),(47.,29.,.59),(18.,18.,.65))):
   b=u+delta*width
   a=b-w*width
   with d.cut(section(a-.26,b+.24)):
    d.field([IRIS,PERI,AZURE][j],.55+.33*width)
    placepivot(d,W_TO,EC1,x,y,s,[BLUE,PITCH,WHITE][j],dx=(j+1)*5.*width,dy=(j+1)*5.*width)
   acetate(d,b,op*width,20.,380.,-210.+(f-184)*12.,WHITE,-1.)
  acetate(d,u,1.,72.,420.,(f-189.)*21.,IRIS,-1.)
  acetate(d,u-.8,.92,32.,380.,125.-(f-184.)*17.,PALE,1.)
  return
 stock(d)
 release=out(f,207.,234.,3.4)
 # Pressure is released one side at a time. Both surrounding phrases keep their final advances.
 l=x-s*(EC1-W_TO.ink[0]);r=x+s*(W_TO.ink[2]-EC1)
 if f>=212.:
  leftstep=ease(f,211.,233.)
  rightstep=ease(f,217.,241.)
  for word,sgn,step in ((TRACK,-1.,leftstep),(NAME,1.,rightstep)):
   if step<=0.:continue
   gap=ONCE.ink[0]-word.ink[2] if sgn<0 else word.ink[0]-ONCE.ink[2]
   edge=(l if sgn<0 else r)+sgn*mix(34.,gap,step)
   baseline=y+s*(W_TO.baseline-Y)
   zoom=.62+.38*step
   liftbase(d,word,edge,baseline,zoom,color(BLUE,FINAL_INK,step),smooth(step,.09,.63),1. if sgn<0 else 0.,blur=(1.-step)*3.2)
 if f<238.:
  placepivot(d,W_TO,EC1,x,y,s,BLUE)
 else:
  d.text(ONCE,BLUE)
  if 241.<f<292.:
   u0=mix(-190.,210.,smooth(f,241.,292.))
   with d.cut(ONCE.path):
    with d.cut(section(u0-47.,u0+47.,ONCE_X,ONCE_Y)):
     d.field(grad(loc(u0-47.,0.,ONCE_X,ONCE_Y),loc(u0+47.,0.,ONCE_X,ONCE_Y),
       (0.,alpha(BLUE,0.)),(.43,AZURE),(.524,PERI),(.62,INDIGO),(1.,alpha(BLUE,0.))))
def scene(d,f):
 if f<212.:
  dark(d,shift=150.*sin(f*.019))
  orientation(d,.42+f*.018,open_amount=between(f,5.,34.,136.,194.)*.85)
  if f<183.:
   if f<164.:pickup(d,f)
   elif f<177.:
    drop=inn(f,164.,177.,1.7)
    with d.pose(0.,-62.*drop,1.-.07*drop,cos(drop*pi*.5),pivot=(X,444.)):
     pickup(d,f)
   if f<97.:
    for i in range(3):receipt(d,f,i)
   report(d,f)
 if f>=171.:splice(d,f)
if __name__=='__main__':
 d=Desk(960);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 76.)
 print('registered e',SAME_E,ONCE_E,EC0,EC1,flush=True)
 d.save('pickup.png')
