"""Text Wrap controls measured against Canva's Layout Studio press image."""
from stock import *
from controls import ui_text, combo, chevron, TEXT, ACTIVE
from banks import Bank, MAIN

PANEL=0xff404040
FIELD=0xff464646
GREY=0xff636363
PICK=0xff3168a4
DARKEN=0xff2b2b2b
ICON=0xfff0f0f0
RULE=0xffcbcbcb
W_PIX=960
H_PIX=810
KM=4.65
def control_group(c,y,h,label):
 rect(c,38,y,882,h,FIELD,9)
 rect(c,38,y,882,h,0xff676767,9,1.58)
 ui_text(c,label,19.1,53,y+22,TEXT,0,532)

def wrap_line(c,x,y,u):
 if u-x<.1:return
 line(c,x,y+.51,u,y+.51,0xff1e1e1e,6.1,False)
 line(c,x,y,u,y,RULE,3.8,False)
def wrap_symbol(c,x,y,style,lit):
 # The active tool uses a square selection surround. The interior shapes
 # distinguish the rectangular measure from the contour-sensitive one.
 with at(c,x,y):
  if lit>0:rect(c,-47,-47,94,94,alpha(PICK,lit))
  with at(c,0,0,.83 if lit==1 else 1):
   for j in range(-5,6):
    dy=j*7.28
    if style=='Inside':
     if abs(j)<=1:wrap_line(c,-11,dy,11)
    elif style=='Edge':
     if abs(j)>=5:wrap_line(c,-41,dy,41)
     else:
      gap=(31.65**2-dy*dy)**.5+3.1 if abs(dy)<31.65 else 0
      wrap_line(c,-41,dy,-gap)
      wrap_line(c,gap,dy,41)
      if abs(j)<=1:wrap_line(c,-11,dy,11)
    elif abs(j)>=4 or style=='None':
     wrap_line(c,-41,dy,41)
    elif style not in ('Jump',):
     gap=26.85 if style=='Square'else 2.5+max(0,27.08**2-dy*dy)**.5
     if style in ('Both Sides','Largest Side'):gap=19.65
     if style!='Largest Side':wrap_line(c,-41,dy,-gap)
     wrap_line(c,gap,dy,41)
   if style in ('Both Sides','Largest Side'):
    rect(c,-10.65,-11.6,21.3,23.2,ICON)
   else:
    circle(c,0,0,20.54,0xff202020,7.08)
    circle(c,0,0,20.54,ICON,3.91)
    if style=='Edge':circle(c,0,0,27.4,ICON,3.44)
 ui_text(c,style,19.43,x,y+70,WHITE,.5,490)
def distance_box(c,x,y,label):
 ui_text(c,label,19,x-10,y+19,TEXT,1,510)
 rect(c,x,y,116,40,0xff202020,5)
 ui_text(c,f'{KM:.2f} mm',18.4,x+7,y+20,WHITE,0)
 rect(c,x+119,y,19,40,0xff666666,5)
 chevron(c,x+128,y+10,7.15,WHITE,1.48,180)
 chevron(c,x+128,y+30,7.15,WHITE,1.48)
def wrap_panel(c,tight=False,focus=True,visible=810):
 import inkshade
 inkshade.under(c,0,14,W_PIX,H_PIX,0x85110e0d,22,27)
 rect(c,0,0,W_PIX,H_PIX,PANEL,22)
 rect(c,0,0,W_PIX,H_PIX,0xff908d89,22,1.5)
 for i,k in enumerate([0xfffa7951,0xffffc022,0xff565656]):circle(c,28+39*i,28,11.76,k)
 ui_text(c,'Text Wrap',21.19,480,28.2,WHITE,.5,572)
 control_group(c,94,202,'Wrap Style')
 items=('None','Jump','Square','Tight','Inside','Edge')
 for i,w in enumerate(items):
  on=w==('Tight' if tight else 'Square')
  wrap_symbol(c,108.8+148.97*i,186.74,w,1 if on else 0)
 if visible<317:return
 control_group(c,318,202,'Wrap To')
 wrap_symbol(c,108.8,411,'Both Sides',1)
 wrap_symbol(c,257.7,411,'Largest Side',0)
 if visible<543:return
 control_group(c,544,175,'Distance From Text')
 distance_box(c,260,602,'Left:')
 distance_box(c,260,651,'Top:')
 distance_box(c,637,602,'Right:')
 distance_box(c,637,651,'Bottom:')
 line(c,802,621,811,621,TEXT,2.4)
 line(c,802,665,811,665,TEXT,2.4)
 for j in range(2):rect(c,806,622+22*j,10,19,TEXT,5,2.3)
 line(c,811,636,811,650,TEXT,2.3)
 rect(c,777,738,136,40,0xff626262,6.74)
 ui_text(c,'Close',20,845,758,TEXT,.5,514)
def wrap_loc(t):
 u=lead(t,1139,1174,.51)
 v=lead(t,1221,1248,.53)
 z=slip(t,(1137,1.58),(1177,1.9),(1221,1.9),(1248,1.72))
 x=CX-z*480
 y=mix(1186,479,u)+710*v
 return x,y,z
def show_wrap(c,t):
 if not 1138<t<1248:return
 x,y,z=wrap_loc(t)
 if y>1150:return
 with at(c,x,y,z):wrap_panel(c,t>=1193,visible=(H-y)/z)
def location(t,group=3):
 x,y,z=wrap_loc(t)
 return x+z*(108.8+148.97*group),y+z*186.74
