"""The suggestion is separate from the human decision. Two different issues resolve to the same one."""
from product import *
import opening

CLAIM=title('Triage flags likely duplicates.',126.,X,192.)
TRI=CLAIM.select('Triage')
ACT=CLAIM.select('flags')
LIKELY=CLAIM.select('likely')
DUP=CLAIM.select('duplicates.')
DECISION=title('You choose which reports to merge.',101.,X,187.)
YOU=DECISION.select('You choose')
WHICH=DECISION.select('which reports')
TO=DECISION.select('to merge.')
NATIVE_Y=771.
EDITOR_H=282.
EDGE_X=210.

def cutglass(d,x,y,w,p=1.):
 """The one dark joint underneath the title becomes the top edge of Triage."""
 if p<.005:return
 d.box(x,y,w,1.55,grad((x,y),(x+w,y),alpha(IRIS,0.),UI_TINT,alpha(IRIS,0.)),a=p)
 d.box(x+3,y+1.6,w-6,1.2,grad((x,y),(x+w,y),alpha(IRIS,0.),UI_BLUE,alpha(IRIS,0.)),a=.48*p)
def invite(d,f):
 p=ease(f,267.,301.)
 q=ease(f,305.,333.)
 if f<340.:
  stock(d)
  with d.pose(0.,-308.*p-19.*q,1.-.172*p-.035*q,pivot=(X,Y)):
   ink=opening.PROMISE
   for word in (opening.TRACK,opening.NAME):
    d.text(word,opening.FINAL_INK)
   d.text(opening.ONCE,BLUE)
   if f<292.:
    u0=mix(-190.,210.,smooth(f,241.,292.))
    with d.cut(opening.ONCE.path):
     with d.cut(section(u0-47.,u0+47.,opening.ONCE_X,opening.ONCE_Y)):
      d.field(grad(loc(u0-47.,0.,opening.ONCE_X,opening.ONCE_Y),loc(u0+47.,0.,opening.ONCE_X,opening.ONCE_Y),
       (0.,alpha(BLUE,0.)),(.43,AZURE),(.524,PERI),(.62,INDIGO),(1.,alpha(BLUE,0.))))
 if f<266.:return
 a=ease(f,266.,299.)
 b=ease(f,305.,340.)
 start_l=opening.ONCE.ink[0]
 start_r=opening.ONCE.ink[2]
 l=mix(start_l,218.,a)-284.*b
 r=mix(start_r,W-218.,a)+284.*b
 top=644.-213.*a-492.*b
 h=3.+a**1.36*889.+b*484.
 radius=min(44.,h*.5)
 if b<.99:
  # The physical edge leads the content by several frames.
  drawer(d,l,top,r-l,h,radius,color(UI_DRAWER,UI_BG,b),color(0xFF414458,UI_BG,b),.76*a*(1.-b),smooth(f,266.,274.))
  cutglass(d,l,top,r-l,crest(f,267.,291.,336.))
 else:d.field(UI_BG)
 if f<271.:return
 # A measured, reduced crop through a two-item queue. Keep only the titles and IDs in the aperture.
 old=smooth(f,280.,293.)*(1.-smooth(f,307.,327.))
 new=smooth(f,338.,350.)
 focus=ease(f,298.,312.)
 progress=ease(f,308.,345.)
 phase=ease(f,307.,346.)
 initial=644.-213.*a
 xt=mix(mix(start_l,218.,a)+130.,TRI.ink[0],phase)
 yt=mix(initial+98.,TRI.anchor()[1],phase)
 st=mix(.43,1.,phase)
 with d.cut(pathrect(l+2.,top+1.,r-l-4.,h-2.,radius)):
  if f<340.:
   y0=yt
   triage_icon(d,xt-52.,y0,65.,UI_BLUE,old)
   if old>.001:
    star(d,xt+(TRI.ink[2]-TRI.ink[0])*st+59.,y0,54.,UI_META,old)
    filter_icon(d,r-205.,y0,54.,UI_DUST,old)
    d.box(r-145.,y0-34.,98.,68.,UI_BAR,17.,old,w=1.7)
    adjust(d,r-96.,y0,51.,UI_DUST,old)
    shadowrule(d,y0+95.,l,r-l,old)
    left=280.
    sy=y_of_opening(f)
    d.box(l+2.,sy-88.,r-l-4.,176.,color(UI_BAR,0xFF2A2D37,focus),a=old)
    shadowrule(d,sy+88.,l,r-l,old)
    d.ui(KEYS[1],43.,r-64.,sy,UI_DUST,old,align=1.,weight=425)
    d.ui(DUP_TITLES[1],54.,left,sy+177.+progress*294.,UI_DUST,old,weight=460)
    d.ui(KEYS[2],43.,r-64.,sy+177.+progress*294.,UI_META,old,align=1.,weight=425)
    shadowrule(d,sy+268.+progress*294.,l,r-l,old)
  if f<345.:
   # The live issue moves into the detail column as the sidebar collapses.
   old_y=top+283.
   target_y=422.
   # The content is deliberately projected into a second plane at a slower rate.
   lead=y_of_opening(f)
   liftword(d,title(DUP_TITLES[0],76.,weight=530,track=-.018,op=27),
      mix(280.,EDGE_X,progress),lead,mix(54./76.,1.,progress),UI_PRIMARY,
      smooth(f,285.,298.),u=0.)
  if f<346.:
   liftword(d,TRI,xt,yt,st,UI_PRIMARY,smooth(f,276.,288.),u=0.)
def y_of_opening(f):
 a=ease(f,266.,299.)
 return 927.-213.*a-292.*ease(f,308.,345.)
def workclaim(d,f):
 if f<331. or f>=529.:return
 tx=ease(f,462.,484.)
 # The agent has offered, but has not accepted, a likely duplicate.
 if f>=346.:
  if tx<1.:
   with d.pose(-132.*tx,0.):
    d.text(TRI,UI_PRIMARY,1.-tx,blur=tx*4.)
 if f<503.:
  a1=out(f,331.,350.)
  with d.pose((1.-a1)*27.-132.*tx,0.):
   d.text(ACT,UI_PRIMARY,a1*(1.-tx),blur=tx*4.)
  lower=ease(f,475.,496.)
  hold=out(f,339.,360.)
  if lower<.999:
   with d.cut((0.,77.,W,289.-220.*lower)):
    liftword(d,LIKELY,mix(LIKELY.anchor()[0],X,lower),LIKELY.anchor()[1]-129.*lower,.84+.16*hold,UI_PRIMARY,hold)
  p=out(f,347.,370.)
  if p>.001:
   # The two intervals are a repeated word split across a common print cut.
   mid=DUP.anchor()
   h=(1.-p)
   k=tx
   with d.pose(107.*k+35.*h,0.):
    faceted(d,DUP,[0.],[IRIS,IRIS],[(-54.*h,-54.*h),(54.*h,54.*h)],*mid,a=p*(1.-k))
def decision(d,f):
 if f<477. or f>707.:return
 appear=ease(f,475.,496.)
 claim=ease(f,501.,523.)
 openout=ease(f,664.,696.)
 x0=mix(X,YOU.anchor()[0],claim)
 rise=16.*(1.-appear)
 y0=mix(193.,YOU.anchor()[1],claim)
 scale=(1.34+.20*appear)-.54*claim
 # Begin the next decision in exactly the slot vacated by 'likely'.
 left=YOU.anchor()[0]
 if f<686.:
  visible=1.-smooth(f,660.,681.)
  with d.cut((0.,max(77.,305.-220.*appear),W,267.)):
   liftword(d,YOU,x0,y0+rise+122.*(1.-appear)-129.*openout,scale,color(WHITE,IRIS,claim),visible*smooth(appear,.16,.53))
 for i,word in enumerate((WHICH,TO)):
  u=out(f,518.+i*8.,537.+i*8.,3.)
  if u<.003:continue
  # Readable from the first whole word, on the same baseline as You choose.
  x0=word.anchor()[0]
  take=smooth(f,663.+i*4.,687.+i*4.)
  left=word.ink[0]-10.
  if i==0:left=max(left,mix(X,YOU.anchor()[0],claim)+.5*(YOU.ink[2]-YOU.ink[0])*scale+6.)
  with d.cut((left,104.,word.ink[2]+10.,267.)):
   with d.pose(0.,136.*(1.-u)-164.*take):
    d.text(word,WHITE,u*(1.-take))
def compact_header(d,x,y,key,a):
 issueid(d,x,y,key,'triage',38.,a)
 dots(d,1662.,y,60.,UI_META,a)
def suggested(d,f,i,cards_y,a,pan=0.):
 """The native suggestion cluster, duplicate chip and independent Apply affordance."""
 title_y=cards_y-95.
 text=title(DUP_TITLES[i],76.,EDGE_X,title_y,align=0.,weight=530,op=27.,track=-.018)
 visible=a*(1.-smooth(pan,.03,.35))
 if f>=345.:d.text(text,UI_PRIMARY,visible)
 compact_header(d,EDGE_X,title_y-104.,KEYS[i+1],visible*smooth(f,341.,355.))
 if i==0:
  header=out(f,346.,370.);entry=out(f,365.,385.);exact=out(f,386.,402.)
  match=out(f,399.,418.);hot=out(f,421.,440.)
  hover=push=0.
 else:
  header=entry=exact=1.
  match=out(f,584.,602.);hot=out(f,611.,622.);hover=smooth(f,620.,636.)
  push=crest(f,643.,650.,656.)
 l=EDGE_X;r=W-EDGE_X;w=r-l;y=cards_y
 height=118.+entry*101.+exact*109.
 drawer(d,l,y,w,height,17.,UI_BLOCK,UI_EDGE,0.,a*header)
 if header<.002:return
 intelligence(d,l+70.,y+66.,52.,UI_DUST,a*header,crest(f,347.,364.,389.))
 d.ui('Triage Intelligence',44.,l+124.,y+66.,UI_PRIMARY,a*header,weight=460)
 dots(d,r-69.,y+66.,50.,UI_META,a*header)
 if entry>.002:
  yy=y+165.
  with d.cut((l+2.,y+109.,r-2.,y+height-2.)):
   q=a*entry*(1.-smooth(pan,.29,.88))
   d.ui('Suggestions',45.,l+43.,yy,UI_DUST,q,weight=416)
   dash_chip(d,l+347.,yy,205.,76.,q,.47)
   person(d,l+386.,yy,49.,'ML',q)
   d.ui('mina',44.,l+427.,yy,UI_PRIMARY,q,weight=455)
   dash_chip(d,l+570.,yy,171.,76.,q,.1)
   tag(d,'Bug',l+611.,yy,UI_BUG,UI_PRIMARY,q)
 if exact>.002:
  yy=y+256.
  with d.cut((l+2.,y+206.,r-2.,y+height-2.)):
   d.ui('Duplicate of',45.,l+43.,yy,UI_DUST,a*exact,weight=416)
   with d.pose(27.*(1.-match),0.):
    d.box(l+347.,yy-42.,866.,84.,color(UI_HOVER,0xFF2F343F,hot),14.,a*hot)
    canon(d,yy,x=l+371.,s=45.,a=a*match,hover=hot)
   if hot>.001:
    with d.pose(s=1.-.037*push,pivot=(l+1312.,yy)):
     if hover>.001:
      d.box(l+1231.,yy-43.,167.,86.,color(UI_HOT,0xFF525866,push),13.,a*hover)
     d.ui('Apply',46.,l+1314.,yy,UI_PRIMARY,a*hot,align=.5,weight=480)
    dots(d,r-53.,yy,49.,UI_DUST,a*hot)
def popover(d,f,u):
 if u<.002:return
 l=556.;w=998.;h=532.;y=434.
 hover=smooth(f,535.,553.)
 pressed=crest(f,562.,569.,575.)
 # The native hover card's scale is anchored to the row that creates it.
 with d.pose(0.,-13.*(1.-u),.97+.03*u,pivot=(l+214.,y)):
  drawer(d,l,y,w,h,17.,0xFF1E1F22,0xFF464853,.74,u)
  d.ui(SUBJECT,47.,l+47.,y+71.,UI_PRIMARY,u,weight=475)
  yy=y+148.
  status(d,l+69.,yy,51.,'backlog',u)
  d.ui('Backlog',40.,l+109.,yy,UI_PRIMARY,u,weight=448)
  person(d,l+333.,yy,50.,'ML',u)
  d.ui('mina',40.,l+375.,yy,UI_PRIMARY,u,weight=448)
  priority(d,l+565.,yy,47.,0,UI_META,u)
  d.ui('No priority',40.,l+613.,yy,UI_DUST,u,weight=425)
  shadowrule(d,y+213.,l+47.,w-94.,u)
  d.ui('Why this looks like a duplicate',43.,l+47.,y+276.,UI_PRIMARY,u,weight=480)
  d.circle(l+67.,y+348.,5.8,UI_META,u)
  d.ui('Both describe blank PDF exports.',43.,l+98.,y+348.,UI_DUST,u,weight=430)
  choice(d,l+47.,y+447.,790.,93.,'Mark as duplicate',u,hover,pressed,duplicate,0.,44.)
  thumb(d,l+896.,y+447.,50.,UI_DUST,u)
def report_detail(d,f):
 if f<325.:return
 a=out(f,325.,345.)
 up=ease(f,444.,473.)
 down=ease(f,584.,609.)
 # The suggestion remains pinned under its native popover while the rest of the issue moves.
 pan=up*(1.-down)
 top=517.-427.*pan
 swap=float(f>=584.)
 bound_y=mix(283.,272.,pan)
 with d.cut((0.,bound_y,W,H)):
  suggested(d,f,int(swap),top,a,pan)
  if pan>.004:
   d.box(0.,bound_y,W,57.,grad((0,bound_y),(0,bound_y+57.),UI_BG,alpha(UI_BG,0.)),a=pan)
 if f>460. and f<587.:
  popover(d,f,out(f,460.,477.)*(1.-smooth(f,574.,586.)))
def scene(d,f):
 if f<266.:opening.scene(d,f);return
 if f<346.:invite(d,f)
 else:d.field(UI_BG)
 if f>320.:
  report_detail(d,f)
  workclaim(d,f)
  decision(d,f)
if __name__=='__main__':
 n=int(sys.argv[1]) if len(sys.argv)>1 else 563
 d=Desk(1280);scene(d,n);d.save('triage-one.png')
