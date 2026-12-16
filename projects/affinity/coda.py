"""The chosen print preset, the source retained in registration and the closing folio."""
from stock import *
from banks import Bank, MAIN, active
from controls import ui_text, handles, ACTIVE
from headlines import cloud,typographic_ink,phrase,groups,held,middle
import last
import journal
import plate
import water
import pressflow
import leaves

BANK=active(1.)
FIELD=0xff121512
FINAL=0xffa7f175
SIGNATURE=0xff151813
MENU=0xff0f0f0f
BINDER=0xff242424
RED=0xffff7972
LEAF=0xffa7f175
MENU_W=199
MENU_H=8*25.43
MENU_Z=3.82
MW=MENU_W*MENU_Z
CAP=H-MENU_Z*MENU_H
FIT_Z=.547
FIT_X=1340-W*.547*.5
FIT_Y=(CAP+H)*.5-H*FIT_Z*.5
REGISTER=.662
BASE_X=CX-REGISTER*CX
BASE_Y=677-REGISTER*CY

def folio(x,y,z):
 return x-CX*z,y-CY*z,z

def export_pose(t):
 # The same art is first seen close-up, then in print preview at the right.
 z=slip(t,(2218,1),(2255,.662),(2275,.662),(2313,FIT_Z),(2355,FIT_Z))
 x=slip(t,(2222,CX),(2273,CX),(2315,1340),(2357,1340))
 y=slip(t,(2218,CY),(2256,677),(2278,677),(2314,(CAP+H)*.5))
 return folio(x,y,z)
def duplicate(t):
 q=lead(t,2354,2391,.46)
 return mix(FIT_X,BASE_X,q),mix(FIT_Y,BASE_Y,q),mix(FIT_Z,REGISTER,q)
def press_marks(c,amount,locked=False):
 # A 288 × 162 mm reading spread with three millimetres of bleed.
 if amount<=0:return
 n=20*amount
 w=43*amount
 with inside(c,(-w,-w,W+2*w,H+2*w)):
  rect(c,-w,-w,W+2*w,H+2*w,WHITE)
  with inside(c,(-n,-n,W+2*n,H+n*2)):
   rect(c,-n,-n,W+2*n,H+2*n,MILK)
   with inside(c,BANK.clipping(True,-n,H+n,W+n)):
    if locked:plate.register(c,3)
    else:plate.place(c,3)
 if amount<.82:return
 col=alpha(INK,fade(amount,.82,1))
 for x,d in ((0,-1),(W,1)):
  for y,k in ((0,-1),(H,1)):
   line(c,x+22*d,y,x+40*d,y,col,1.71,False)
   line(c,x,y+22*k,x,y+40*k,col,1.71,False)
def corrected(c,marks=0,spine=0,locked=False):
 press_marks(c,marks,locked)
 journal.spread(c,BANK,grade=3,locked=locked)
 if spine>0:journal.gutter(c,weight=spine)
def shadow(c,radius=17,amount=.42,strength=1.):
 import inkshade
 inkshade.under(c,1,15,W-1,H-1,alpha(0xff000000,amount),0,radius,strength)

def ink_switch(c,t):
 # A matched zoom from the open hue control into the export viewport.
 base=lead(t,2222,2259,.42)
 c.clear(FIELD)
 x,y,z=export_pose(t)
 with at(c,x,y,z):
  shadow(c)
  with inside(c,(0,0,W,H),aa=False):
   rect(c,0,0,W,H,MILK)
   ax,ay,az=last.photo_cam(2218)
   with at(c,ax*(1-base),ay*(1-base),mix(az,1,base)):
    area=BANK.clipping(True,mix(-220,0,base),mix(1650,H,base),mix(2910,W,base))
    with inside(c,area):plate.place(c,3)
   if t<2239:
    # Only the editorial answer leaves. The actual photo has already changed.
    for i,w in enumerate(groups('again',('Still','editable.')).parts):
     exit=lead(t,2223+2*i,2235+2*i,.57)
     with at(c,553,320,.94,0,CX,CY):
      more(c,w,alpha(INK if i==0 else last.SHALLOW,1-exit),dx=-100*exit,dy=-42*exit,blur=4*exit)
   if t>=2240:
    q=lead(t,2240,2259,.42)
    journal.furniture(c,alpha(journal.ARTICLE,q))
    journal.body(c,BANK,'tight',alpha(journal.ARTICLE,q))
    journal.gutter(c,weight=q)
 last.inspector(c,t)

def section(c,y,name,color):
 rect(c,1.5,y+.93,182.74,23.31,0xff1d1d1d,1.48)
 rect(c,4.2,y+2.86,3.54,19.5,color)
 ui_text(c,name,12.25,13.4,y+12.96,WHITE,0,626)
def preset(c,y,name,lit):
 if lit>0:
  rect(c,1.8,y+1.12,181.6,22.64,tint(MENU,0xff1f2c39,lit),2.02)
  rect(c,1.8,y+1.12,181.6,22.64,alpha(0xff4977a7,lit),2.02,.92)
 ui_text(c,name,10.48,10.32,y+12.65,WHITE if lit else 0xffe7e7e7,0,500)

def paper_menu(c,t):
 # Close crop of the format column. File-format groups, then individual presets.
 pop=lead(t,2269,2312,.51)
 exit=lead(t,2357,2381,.52)
 if pop<=0 or exit>=1:return
 x=-exit*MW
 y=CAP+(1-pop)*(H-CAP)
 with at(c,x,y,MENU_Z):
  with inside(c,(0,0,MENU_W,MENU_H)):
   rect(c,0,0,MENU_W,MENU_H,MENU)
   for i,(name,col)in enumerate([('SVG',0xffffb467),('EPS',0xff78ead8),('PDF',RED)]):section(c,i*25.43,name,col)
   a=lead(t,2282,2316,.42)
   bright=fade(t,2317,2324)
   with inside(c,(0,3*25.43,190,a*5*25.43)):
    for i,name in enumerate(('PDF (for print)','PDF (press ready)','PDF (digital - small size)',
                             'PDF (digital - high quality)','PDF (for export)')):
     preset(c,(i+3)*25.43,name,bright if i==0 else 0)
   rect(c,186.4,0,11.50,MENU_H,0xff2b2b2b)
   rect(c,189.5,-8,5.25,166,0xff626262,2.4)
   line(c,198.8,0,198.8,MENU_H,0xff090909,1,False)
def send_caption(c,t):
 if not 2239<t<2384:return
 pieces=cloud('print',('Export a','PDF','for print.'),t,(2240,2248,2255),(11,11,13),early=8,shift=16)
 y=slip(t,(2238,86),(2259,159),(2300,154),(2355,154),(2385,109))
 with at(c,CX,y,1,0,CX,CY):
  for i,w in enumerate(pieces):
   leave=lead(t,2354+4*i,2369+4*i,.54)
   if w.phase<=0 or leave>=1:continue
   white=1-w.phase
   key=tint(MILK,RED,fade(t,2260,2290))if i==1 else MILK
   more(c,w.ink,alpha(key,w.phase*(1-leave)),w.dx,white*41-leave*104,blur=4.2*white+4*leave)
def meter(c,t):
 shade=lead(t,2269,2315,.47)
 if shade>0:rect(c,0,CAP,W,H-CAP,alpha(BINDER,shade))
 paper_menu(c,t)
 if t<=2354:
  with at(c,*export_pose(t)):
   shadow(c)
   corrected(c,lead(t,2312,2339,.37),1-fade(t,2259,2294),t>=2316)

def stacked_page(c,t,alt=False):
 # An exploded printing view of the existing vector, photograph, color and type.
 # Each is the actual plate from the edit, and there is only one printed headline.
 a,b,q,h=leaves.travel(t)
 mode='study'if alt else leaves.MODE
 # A single trim has one antialiased edge. Two separated trims each have
 # their own coverage. Hand this coverage over in the first two pixels,
 # while all headlines and the river remain in the same position.
 coverage=round(255*fade(a,0,.014))
 if coverage<255:
  if t<2384:shadow(c,strength=1-fade(t,2371,2384))
  corrected(c)
  if not coverage:return
  under=tint(BINDER,FIELD,lead(t,2367,2390,.44))
  with inside(c,(-6,-6,W+12,H+12),aa=False):
   c.saveLayerAlpha(box(-8,-8,W+16,H+16),coverage)
   try:
    rect(c,-8,-8,W+16,H+16,under)
    leaves.planes(c,a,b,q,h,mode)
   finally:c.restore()
  return
 leaves.planes(c,a,b,q,h,mode)
def print_pass(c):
 corrected(c,1)
def peel(c,t,alt=False):
 if t<=2354:return
 q=lead(t,2357,2388,.53)
 rect(c,0,CAP,W,H-CAP,alpha(FIELD,lead(t,2367,2390,.44)))
 with at(c,*duplicate(t)):
  stacked_page(c,t,alt)
 if t<2388:
  x=FIT_X+q*1447
  y=FIT_Y-47*ripple(t,2357,2388)
  vx=1447*(lead(t+.5,2357,2388,.53)-lead(t-.5,2357,2388,.53))
  with at(c,x,y,FIT_Z):shadow(c,32,.59,lead(t,2357,2366))
  pressflow.sweep(c,x,y,vx,FIT_Z,print_pass,(FIT_X,FIT_Y))
def keep_caption(c,t):
 if not 2368<t<2540:return
 parts=cloud('keep',('Keep','your layers','for the next edit.'),t,(2369,2377,2386),(10,12,12),early=6,shift=14)
 with at(c,CX,158,1,0,CX,CY):
  for i,w in enumerate(parts):
   leave=lead(t,2514+2*i,2530+2*i,.45)
   if leave>=1 or w.phase<=0:continue
   p=1-w.phase
   hue=LIME if i==1 else MILK
   more(c,w.ink,alpha(hue,w.phase*(1-leave)),w.dx+16*p,69*p-83*leave,blur=5*p+4.4*leave)

def sign(c,t,alt=False):
 # The compressed folio opens once. The entire signature shares the same transform.
 if t>=2592:
  c.clear(FINAL)
  held(c,'title',SIGNATURE)
  return
 c.clear(FIELD)
 if t<2542:
  u=lead(t,2511,2542,.62)
  hh=mix(CY*REGISTER,4,u)
  yy=mix(677,CY,u)
  # The folio is already cut to its final edge. Lift the aperture clear
  # before closing it, so it cannot soften that edge a second time.
  pad=2*(1-fade(t,2512,2518))
  with inside(c,(BASE_X-pad,yy-hh-pad,W*REGISTER+2*pad,2*hh+2*pad)):
   amount=round(255*fade(t,2533,2540))
   # Tint the entire compressed sheet in one pass so the fine closing
   # aperture only contributes once at each antialiased pixel.
   isolate=0<amount<255
   if isolate:c.saveLayer(box(BASE_X-4,yy-hh-4,W*REGISTER+8,2*hh+8),None)
   try:
    if amount<255:
     with at(c,CX,yy,REGISTER,0,CX,CY):corrected(c)
    if amount:rect(c,0,0,W,H,alpha(FINAL,amount/255))
   finally:
    if isolate:c.restore()
  keep_caption(c,t)
  return
 u=fluid(t,2542,2592)
 a=lead(t,2542,2592,.54)
 hw=mix(CX*REGISTER,CX+1,u)
 hh=mix(4,CY+.02,a)
 with inside(c,(CX-hw,CY-hh,2*hw,2*hh)):
  rect(c,0,0,W,H,FINAL)
  k=fade(t,2549,2566)
  if k>0:
   z=mix(.897,1,lead(t,2545,2592,.39))
   held(c,'title',alpha(SIGNATURE,k),CX,CY,z)

def show(c,t,alt=False):
 if t<2218:last.show(c,t);return
 if t<2259:
  ink_switch(c,t)
  send_caption(c,t)
 elif t<2511:
  c.clear(FIELD)
  meter(c,t)
  peel(c,t,alt)
  send_caption(c,t)
  keep_caption(c,t)
 else:sign(c,t,alt)
