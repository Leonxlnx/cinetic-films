"""Pronoun and verb, linked by a single letterpress action."""
from controls import *
from registers import casual
import overture as intro
import front
import permutation
import chord

SIZE=244
CY=656
POWDER=0xff87d3ff

def gentle_pair(form=False):return U('Haben Sie' if form else 'Hast du',SIZE,X,CY)
def headline():return T('DeepL adjusts the verb too.',110,X,343)
def setting(c,t):
 A=casual()
 new=gentle_pair()
 a=gentle(t,1189,1239)
 # The proof is anchored to the pair already on screen.
 # Keep the noun in one piece. Close it onto the departing edge of du
 # so that the navy frame can open on just the pronoun and verb.
 ext=1-e(t,1187,1200)
 night=t>=1200
 color=WHITE if night else NAVY
 col=POWDER if night else BLUE
 phrase=A.after('Hast du')
 if ext>.001:
  dx=(new.part('du').box[2]-A.part('du').box[2])*a
  c.save();c.translate(dx,0)
  front.page(c,phrase,ext,phrase.box[0],1,color,SKY,lift=-9,slant=.055,depth=.68)
  c.restore()
 bridge(c,A.part('Hast'),new.part('Hast'),a,mix(color,col,e(t,1207,1242)))
 bridge(c,A.part('du'),new.part('du'),a,mix(col,color,e(t,1207,1242)))

def stamp(c,A,B,q,ca,cb,dx,lx,tall=1):
 import imprint
 lift=e(q,-.58,-.16)*(1-e(q,.25,.72))
 oldwet=1-gentle(q,-.32,-.035)
 newwet=gentle(q,.012,.37)
 press=bump(q,-.46,.0,.58)
 op=e(q,-.070,.070)
 for m,col,wet,amount,isout in [(A,ca,oldwet,1-op,True),(B,cb,newwet,op,False)]:
  if amount<=.00001:continue
  # Dimensions are always interpolated in the common registration.
  land=.979+.021*wet
  dy=(4 if isout else -4)*(1-wet)-2*lift
  impulse=lift if isout else lift*.94
  imprint.physical(c,m,col,dx-m.x,dy,impulse,wet,amount,lx,land)
def pressure_pair(c,t,formal,variant=0):
 import imprint
 a=gentle_pair(not formal);b=gentle_pair(formal)
 hit=1286 if formal else 1387
 # The paired response travels from right to left, always following the subject.
 p0=(t-hit)/32
 p1=(t-hit-11)/33
 p2=(t-hit-17)/34
 q=e(t,hit-8,hit+21)
 oldverb=a.part('st' if formal else 'ben')
 newverb=b.part('ben' if formal else 'st')
 oldpro=a.words[1];newpro=b.words[1]
 common=a.part('Ha');cw=b.part('Ha')
 grey=POWDER
 lightx=lerp(1610,281,e(t,hit-15,hit+35))
 u0=lerp(oldpro.x,newpro.x,q)
 v0=lerp(oldverb.x,newverb.x,q)
 w0=lerp(common.x,cw.x,q)
 if variant==0:
  stamp(c,oldpro,newpro,p0,WHITE,WHITE,u0,lightx)
  stamp(c,oldverb,newverb,p1,grey,grey,v0,lightx)
  depth=bump(p2,-.68,0,.7)
  imprint.physical(c,common,grey,w0-common.x,-2*depth,depth,.97,1,lightx)
 elif variant==1:
  # Stronger visible bevel where the response passes.
  for ph,m0,m1,col,x in [(p0,oldpro,newpro,WHITE,u0),(p1,oldverb,newverb,grey,v0),(p2,common,cw,grey,w0)]:
   depth=e(ph,-.93,-.33)*(1-e(ph,.38,.9))
   kk=e(ph,-.06,.06)
   wt1=e(abs(ph),.03,.39) if ph!=p2 else .8
   for m,op in [(m0,1-kk),(m1,kk)]:
    if op<=0:continue
    imprint.physical(c,m,col,x-m.x,-14*depth,depth,wt1,op,lightx,1+.043*depth)
 else:
  turn_ink(c,oldpro,newpro,gentle(t,hit-16,hit+16),WHITE,WHITE,87,-.25,-1,SKY)
  turn_ink(c,oldverb,newverb,gentle(t,hit-5,hit+26),grey,grey,82,-.25,-1,WHITE)
  bridge(c,common,cw,q,grey)
def header(c,t):
 A=headline()
 if t<1258:
  flit(c,A,t,[1199,1206,1217,1223,1228],22,[WHITE,WHITE,WHITE,POWDER,WHITE],80,SKY)
 elif t<1425:
  A.accent(c,'verb',POWDER,WHITE)
 else:
  q=e(t,1425,1453)
  A.accent(c,'verb',POWDER,WHITE,opacity=1-q,dy=-33*q)
def active_pair(c,t,formal,variant=3):
 import imprint
 import paper_grain as sheet
 a=gentle_pair(not formal);b=gentle_pair(formal)
 hit=1286 if formal else 1387
 A=a.part('Ha');B=b.part('Ha')
 left_in=a.part('st' if formal else 'ben')
 left_out=b.part('ben' if formal else 'st')
 right_in=a.words[1];right_out=b.words[1]
 # The head stays registered. Only the suffix is renewed.
 q=gentle(t,hit-8,hit+17)
 drive=u(t,hit-17,hit+17)
 reaction=u(t,hit-10,hit+24)
 push=bell(e(t,hit-10,hit+23))
 X0=lerp(A.x,B.x,q)
 dx0=X0-A.x
 dx1=X0-B.x
 if variant in (3,4,5):
  many=variant==4
  k=51 if many else 29
  vertical=variant==5
  sh=rake(lerp(X0+320,X0-310,e(t,hit+2,hit+26)),CY,158,POWDER,POWDER,WHITE,.35)
  A.draw(c,sh,dx=dx0)
  sheet.action(c,left_in,left_out,reaction,POWDER,POWDER,k,vertical,dx0=dx0,dx1=dx1,bend=.68)
  sheet.action(c,right_in,right_out,drive,WHITE,WHITE,k,vertical,bend=.95,phase=.39)
 else:
  dry=1-bump(t,hit-19,hit+1,hit+17)**1.7
  rais=bell(e(t,hit-19,hit+19))
  isold=t<hit
  a0=left_in if isold else left_out
  b0=right_in if isold else right_out
  lifting=1.-bump(t,hit-8,hit,hit+8)
  A.draw(c,POWDER,dx=dx0)
  x=dx0 if isold else dx1
  X1=lerp(right_in.x,right_out.x,q)
  # A single clean change at the bottom of the impression.
  imprint.physical(c,a0,POWDER,x,0,rais,.11+.89*dry,.5+.5*lifting)
  imprint.physical(c,b0,WHITE,X1-b0.x,0,rais,.11+.89*dry,.5+.5*lifting)
def frame(c,t,style=22):
 if t>=1200:c.drawPaint(paint(NAVY))
 if t<1242:setting(c,t)
 elif style>=20:chord.choreograph(c,gentle_pair(),gentle_pair(True),t,t<1354,style-20)
 elif style>=7:permutation.move(c,gentle_pair(),gentle_pair(True),t,t<1354,style-7)
 elif style>=3:active_pair(c,t,t<1354,style)
 elif t<1354:pressure_pair(c,t,True,style)
 else:pressure_pair(c,t,False,style)
 if 1199<t<1453:header(c,t)

