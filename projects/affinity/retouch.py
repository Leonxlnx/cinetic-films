"""Measured controls in the desktop HSL inspector, drawn in 420 × 519 units.

The HSL hue wheel rotates against the conventional angular direction in HSV
coordinates. A negative Hue Shift turns the cyan channel toward blue.
"""
from stock import *
from controls import ui_text,combo,settings,BUTTON,INPUT,LINE,TEXT,HEADER,SOFT,BAR
from functools import lru_cache as memo

PANEL_W=420
PANEL_H=519
SPECTRUM=[0xffff0000,0xffffff00,0xff00ff00,0xff00ffff,0xff0000ff,0xffff00ff,0xffff0000]
def ring(c,x,y,r):
 p=sk.Paint(AntiAlias=True)
 p.setShader(sk.GradientShader.MakeSweep(x,y,SPECTRUM))
 c.drawCircle(x,y,r,p)
def adjusted(theta,hue,sat,light):
 from colorsys import hls_to_rgb
 weight=clip((48.-abs(theta-180.))/28.)
 h=(theta-weight*hue)%360.
 s=min(1.,1.+weight*sat*.01)
 l=.5+.005*light*weight
 r,g,b=hls_to_rgb(h/360.,l,s)
 return 0xff000000|(round(255*r)<<16)|(round(255*g)<<8)|round(255*b)

@lru_cache(88)
def spectrum(hue,sat,light):
 return [adjusted(a,hue,sat,light)for a in range(0,361,2)]
WHEEL=True
def tint_picker(c,x,y,selected,hue=0,sat=0,light=0):
 if WHEEL and selected and (hue or sat or light):
  # The inner wheel keeps the source colors. On the outer wheel the same
  # four nodes as the cyan mask delimit full influence and the two fades.
  paint=sk.Paint(AntiAlias=True)
  colors=spectrum(hue,sat,light)
  paint.setShader(sk.GradientShader.MakeSweep(x,y,colors))
  c.drawCircle(x,y,98,paint)
  ring(c,x,y,86.2)
 else:ring(c,x,y,98)
 circle(c,x,y,86.2,0xffd0d0d0,3.2)
 circle(c,x,y,74.18,BAR)
 if not selected:return
 with at(c,x,y,1,180):
  p=sk.Path()
  p.addArc(box(-86,-86,172,172),-48,96)
  path(c,p,0xff191919,2.7)
  for a in [-48,-20,20,48]:
   r=a*pi/180
   u,v=86*cos(r),86*sin(r)
   circle(c,u,v,5.69,0xff141414)
   circle(c,u,v,3.08,0xffdadada)

def channels(c,amount=1):
 for i in range(7):
  x=117.88+30.92*i
  if i==0:ring(c,x,315.4,9.52)
  else:circle(c,x,315.4,9.52,SPECTRUM[i-1])
  if i==0 or i==4:
   k=1-amount if i==0 else amount
   if k>0:circle(c,x,315.4,10.94,alpha(WHITE,k),2.02)
 rect(c,347,306,54,18.55,0xff4c4c4c if amount>.5 else 0xff303030,2.43)
 ui_text(c,'Picker',10.87,374,315.5,TEXT if amount>.5 else 0xff8a8a8a)

def stripe(c,x,y,w,h,colors):
 p=sk.Paint(AntiAlias=True)
 p.setShader(sk.GradientShader.MakeLinear([(x,y),(x+w,y)],colors))
 c.drawRoundRect(box(x,y-h/2,w,h),h/2,h/2,p)
def dial(c,y,amount,which,active=0,number=True):
 data=(('Hue Shift',180,SPECTRUM,10.51,'°'),
       ('Saturation Shift',100,[0xff878787,0xffff0000],6.42,'%'),
       ('Luminosity Shift',100,[0xff000000,0xffffffff],6.42,'%'))
 title,lim,colors,h,mark=data[which]
 x,w=13.7,323.32
 val=max(-lim,min(lim,amount))
 ui_text(c,title,11.38,x,y-22.29,TEXT,0,470)
 rect(c,x-1,y-h*.5-1.11,w+2,h+2.22,0xff0f0f0f,h)
 stripe(c,x,y,w,h,colors)
 # The source inspector draws the Hue handle larger and in a flat light tone.
 gx=x+(val+lim)/(lim*2)*w
 if which==0:
  circle(c,gx,y+.42,7.53,0x62141414)
  circle(c,gx,y,6.32,0xffe3e3e3)
 else:
  circle(c,gx,y+.34,6.81,0x71242424)
  circle(c,gx,y,5.95,WHITE)
  circle(c,gx,y,2.12,0xff949494 if which==2 else 0xffc45757)
 if not number:return gx
 rect(c,347.5,y-7.92,59.42,16.33,INPUT,3.34)
 val=round(val)
 ui_text(c,str(val)+' '+mark,11.22,350.9,y+.28,WHITE,0,520)
 return gx

def inspector(c,hue=0,saturation=0,light=0,amount=1,hot=None,short=False):
 """Render a limited view with original action values. Leave the edges to the crop."""
 import inkshade
 inkshade.under(c,0,8,PANEL_W,PANEL_H,0x7b080808,14,8)
 rect(c,0,0,PANEL_W,PANEL_H,0xff363636,14)
 if not short:
  with inside(c,(0,0,PANEL_W,PANEL_H)):
   rect(c,1,1,PANEL_W-2,27,0xff323232,13.4)
   for i in range(3):circle(c,15+22*i,15,6.48,0xfffd5f56 if i==0 else 0xff545454)
   ui_text(c,'HSL',12,210,15,TEXT,.5,500)
   for x,w,label in [(9,77,'Add Preset'),(229,53,'Merge'),(294,51,'Delete'),(353,57,'Reset')]:
    rect(c,x,37,w,18.6,0xff2e2e2e if label=='Merge' else 0xff595959,2.91)
    ui_text(c,label,10.8,x+w*.5,46.6,0xff8b8b8b if label=='Merge' else TEXT,.5,510)
   line(c,0,63,420,63,BUTTON,.9,False)
   rect(c,9,76,13,13,0xff191919,5)
   ui_text(c,'HSV',10.9,27,82,TEXT,0)
 tint_picker(c,209.76,185.6,amount>.5,hue,saturation,light)
 channels(c,amount)
 dial(c,371,hue,0,hot==0)
 dial(c,416,saturation,1,hot==1)
 dial(c,461,light,2,hot==2)
 line(c,0,486,420,486,0xff242424,.93,False)
 ui_text(c,'Opacity:',11.62,9,504,TEXT,0,470)
 combo(c,'100 %',58,493,58,21,TEXT,INPUT,520,True)
 ui_text(c,'Blend Mode:',11.35,181.6,504,TEXT,0,490)
 combo(c,'Normal',254,493,138,21,WHITE,0xff575757,456,'pair')
 settings(c,404.4,503.22,TEXT)
 rect(c,0,0,PANEL_W,PANEL_H,0x55eeeeee,14,1)

def first_values(t):
 q=lead(t,646,681,.5)
 w=lead(t,678,693,.42)
 b=lead(t,688,707,.51)
 return -51*q,12*w,17*b
VIEW='ride'
def first_location(t):
 if VIEW in ('balance','ride'):
  # Pick up the cyan range before the eye follows the three edited
  # settings. The ride stays with the first handle through mid-stroke.
  fast=VIEW=='balance'
  q=lead(t,603,636,.54)
  tail=lead(t,712,742,.60)
  if fast:
   z=slip(t,(603,2.1),(634,2.328,.001),(649,2.341,.003),
          (668,2.556,.009),(683,2.575,-.003),(709,2.32),(742,2.14))
   x=slip(t,(603,64),(637,43),(664,32),(687,30),(710,59),(740,81))
   base=mix(-91,1068,q)-355*lead(t,647,687,.52)-833*tail
  else:
   z=slip(t,(603,2.1),(635,2.337),(665,2.337),(685,2.44),(710,2.34),(742,2.14))
   x=slip(t,(603,64),(633,38),(672,38),(687,33),(710,48),(740,81))
   base=mix(-91,1068,q)-355*lead(t,655,685,.48)-833*tail
  return x,base-PANEL_H*z,z
 if VIEW=='track':
  q=lead(t,603,636,.5)
  z=slip(t,(603,2.1),(637,2.29,.002),(679,2.4),(709,2.21),(742,2.12))
  x=slip(t,(603,94),(646,61),(679,54),(711,68),(740,82))
  base=mix(-91,960,q)-242*lead(t,648,687,.526)-827*lead(t,712,742,.60)
  return x,base-PANEL_H*z,z
 if VIEW=='push':
  q=lead(t,603,636,.54)
  z=slip(t,(603,2.09),(634,2.55,.003),(656,2.586,.002),(675,2.636),(709,2.31),(742,2.15))
  x=slip(t,(603,54),(644,48),(668,18),(710,59),(740,94))
  base=mix(-91,1084,q)-365*lead(t,647,687,.52)-833*lead(t,712,742,.60)
  return x,base-PANEL_H*z,z
 q=lead(t,603,635,.56)
 clear=lead(t,712,742,.60)
 z=slip(t,(603,2.08),(646,2.32,.004),(679,2.4),(709,2.21),(742,2.12))
 x=slip(t,(603,94),(646,61),(679,54),(711,68),(740,82))
 base=mix(-91,702,q)-810*clear
 return x,base-PANEL_H*z,z
def slider_point(t):
 h,s,l=first_values(t)
 x,y,z=first_location(t)
 p=0 if t<681 else 1 if t<693 else 2
 val,lim=[(h,180),(s,100),(l,100)][p]
 return x+z*(13.7+(lim+val)/(lim*2)*323.32),y+z*(371+45*p)
def first(c,t):
 if not 603<t<742:return
 h,s,l=first_values(t)
 x,y,z=first_location(t)
 if y+519*z<-50:return
 with at(c,x,y,z):
  inspector(c,h,s,l,fade(t,628,637),short=VIEW=='plain')

def show(c,t,alt=False):
 c.clear(INK)
 with at(c,125,32,1.94):
  inspector(c,*first_values(t),fade(t,628,637))
