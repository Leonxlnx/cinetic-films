"""The observation comes out of a sheet. The sheet becomes a request."""
from paper import *
import handoff
PULL=1
from origin import original,drop_position,pearl
from datetime import datetime
import calendar

APP=0xfaf9f5
CAPSULE=0xf0eee7
APPBAR=0xf1efe9
GREY=0x5e5e58
HAIR=0xd9d7d0
NEARBLACK=0x1d1d1b
ASK='Claude, plot the fountain heights by episode.'
STUDY_ASK='Please plot the fountain heights by episode.'
NAME='Kilauea-2025.csv'
CLIP=156
def date_range(a,b,long=False,year=False):
 prefix=calendar.month_name if long else calendar.month_abbr
 s=f'{prefix[a.month]} {a.day}'
 if a!=b:s+='–'+(prefix[b.month]+' ' if a.month!=b.month else '')+str(b.day)
 if year:s+=f', {a.year}'
 return s
def stem(c,x,start,end,d,k,a=1):
 if abs(end-start)>.15 and a>0:line(c,x,start,x,end,k,d,a)
def span(c,y,start,end,d,k=INK,a=1):
 if abs(end-start)>.15 and a>0:line(c,start,y,end,y,k,d,a)
def centered(c,s,x,y,z,k,wt,tr,crop,pct=1):
 if not s or pct<=0 or crop<=0:return
 _,_,_,(l,t,r,b),_=laid(s,x,y,z,wt,tr)
 c.save()
 clip(c,l-2,b-(b-t+4)*crop-2,r-l+4,(b-t+4)*crop+6)
 label(c,s,x,y+z*(1-crop)*.6,z,k,wt,tr,a=pct)
 c.restore()
def ledger(c,f):
 # Typographic treatment of the beginning of the USGS annual extract.
 # Each dated row is one episode, with its own maximum.
 start=step(f,287,335,soft)
 if not start or f>=456:return
 x=477;right=1443
 if f<=425:
  head=step(f,301,338,out);exit=step(f,374,396,soft)
  label(c,'Kīlauea, 2025',960,189+17*(1-head)-exit*12,56,INK,465,-.94,a=head*(1-exit))
  mini=step(f,308,341,out)
  label(c,'USGS Hawaiian Volcano Observatory',960,247+16*(1-mini),27,ASH,439,-.12,a=mini*(1-exit))
  for j,(s1,xpos,a) in enumerate([('Episode',506,0),('Dates',884,0),('Approx. peak',1404,1)]):
   u=step(f,301+(2-j)*6,332+(2-j)*6,soft);v=step(f,371+j*2,393+j*1.4)
   label(c,s1,xpos,350+33*(1-u),31,ASH,474,-.25,a,u*(1-v))
 for idx,(episode,a,b,height) in enumerate(episodes()[:5]):
  t=abs(idx-1)*5
  enter=step(f,296+t,325+t,out)
  leave=step(f,387+idx*4,421+idx*4)
  my=531+(idx-1)*85
  y=my+10*(1-enter)-12*leave
  for j,(s1,xpos,align) in enumerate([(str(episode),509,0),(date_range(a,b,True),884,0),(str(height)+' m',1404,1)]):
   first=step(f,296+t+(2-j)*4,328+t+(2-j)*4,soft)
   last=step(f,375+idx*1.58+j*1.6,393+idx*1.62+j*1.3,soft)
   if last==1 or not first:continue
   hue=BURNT if idx==1 and j==2 else (INK if idx==1 else CHAR)
   opacity=first*(1-last)
   # Reveal columns from the point of interest to the left.
   pos=xpos+(1-first)*18
   label(c,s1,pos,y,42,hue,480 if idx==1 else 428,-.53,align,opacity)
 if PULL and f>=377:return
 # The first six rules become the first six strokes of a tightly set file.
 for i in range(6):
  col=0xb3aea0 if not i else 0xcac6b9
  m=abs(i-2)*5
  u=step(f,282+m,312+m,glide)
  v=step(f,390+2.1*i,419+2.6*i)
  if u and v<1:
   y0=403.5+i*85
   a=lerp(1278,x,u);b=lerp(1278,right,u)
   x0=lerp(a,859,v);x1=lerp(b,1093,v)
   span(c,lerp(531,lerp(y0,357+i*3,v),soft(unit(1.43*u))),x0,x1,1.52,col,.92*(1-v**6))

@memo(1)
def file_grid():
 z=65;wt=452;tr=-.97
 b,x,y,bb,adv=laid(NAME,960,523,z,wt,tr)
 _,(l,t,r,d),_=lettering('.',z,wt,tr)
 u=x+tw('Kilauea-2025',z,wt,tr)+tr+(l+r)*.5
 return x,y,u,y+(t+d)*.5
def drop_file(f):
 if f<=384:return drop_position(max(f,330))
 _,_,x,y=file_grid()
 if PULL:return handoff.anchor(f,(x,y),PULL)
 if f<=438:
  return arc(progress(f,384,438),(1278,531),(1242,371),(x,y))
 return x,y
@memo(2)
def first_stop(variant):
 # The inside edge of the final stop is measured on the entire shaped line.
 # This preserves the small kerning difference in the two first words.
 z=38*1.411
 tr=-.29*1.411
 term=STUDY_ASK if variant else ASK
 _,_,y,(_,_,right,_),_=laid(term,960,545,z,439,tr)
 _,(l,t,r,d),_=lettering('.',z,439,tr)
 return right-.5*(r-l),y+.5*(t+d),.25*(r-l+d-t)
def request_stop(c,f,variant):
 if f<=486 or f>=553:return
 x,y,d=first_stop(variant)
 start=drop_file(486)
 # Sail above the phrase. Drop vertically when the last word has landed.
 def at(t):return handoff.request(t,start,(x,y))
 u1,v1=at(f)
 u0,v0=at(f-.47)
 end=step(f,537,552)
 radius=lerp(4.52,d,step(f,510,537,soft))
 line(c,u0,v0,u1,v1,lerpk(LAVA,NEARBLACK,end),2*radius,1-end)
def file_motion(c,f,variant=0):
 if f<330 or f>=539:return
 x,y,dx,dy=file_grid()
 if PULL:handoff.draw(c,f,(dx,dy),first_stop(variant),PULL)
 elif 377<f<490:
  # More rows from the same historical extract appear behind the six baselines.
  # Each level carries its own horizontal travel, proportional to its value.
  for i,(_,a,b,h) in enumerate(episodes()):
   rise=step(f,388+i*.5,407+i*.5,soft)
   setx=step(f,406+i*.52,432+i*.52,soft)
   if rise==0 or setx==1:continue
   y1=lerp(409+i*12.3,319+3.56*i,rise)
   y1=lerp(y1,dy,min(1,setx*setx))
   x1=lerp(507,618+57*math.sin(i*.28),rise);x2=x1+604+76*h/479
   x1=lerp(x1,dx,setx);x2=lerp(x2,dx,setx)
   hue=BURNT if i==1 else (0x8c958c if h>284 else 0x6a7c7b)
   span(c,y1,x1,x2,1.25,hue,.69*rise*(1-setx**5))
 if f>412 and f<524:
  for i,s in enumerate(['Kilauea-2025','csv']):
   u=step(f,417+i*4,445+i*5,out)
   v=step(f,475+i,506+i*2)
   bx=x
   if i==1:bx=x+tw('Kilauea-2025.',65,452,-.97)-.97
   t=1-v
   blob,bounds,adv=lettering(s,65,452,-.97)
   c.save();clip(c,600,458,740,113)
   c.drawTextBlob(blob,bx,y+95*(1-u)-100*v,ink(INK,u*t))
   c.restore()
  u=step(f,421,451,soft);v=step(f,472,492)
  label(c,'36 episodes',960,601+19*(1-u)-26*v,32,ASH,445,-.3,a=u*(1-v))
 if f>486:return
 px,py=drop_file(f);qx,qy=drop_file(f-.49)
 d=tween(f,388,437,6.1,4.52,soft)
 line(c,qx,qy,px,py,LAVA,2*d)

def switch(c,x=960,y=52,a=1):
 if a<=0:return
 # The three visible modes and proportions are measured from the first-party
 # desktop conversation used for the periodic table example.
 w=455.;h=68.
 box(c,x-w/2,y-h/2,w,h,APPBAR,21,a)
 box(c,x-w/2,y-h/2,w,h,0xdedbd4,21,a*.78,1.5)
 box(c,x-w/2+5,y-h/2+5,w/3-4,h-10,0xffffff,16,a)
 box(c,x-w/2+5,y-h/2+5,w/3-4,h-10,0xe4e1d8,16,a*.91,1.1)
 for i,(title,inkcol) in enumerate([('Chat',NEARBLACK),('Cowork',GREY),('Code',GREY)]):
  label(c,title,x+(i-1)*w/3,y+1,28,inkcol,463,-.15,a=a)
def chrome(c,top,bottom=None):
 if bottom is None:bottom=top
 if top>0:
  y=lerp(-60,52,top)
  switch(c,960,y,top)
  span(c,y+54,0,1920,1.6,HAIR,top)
 if bottom>0:
  y=lerp(1134,980,bottom)
  shadow(c,122,y,1676,245,48,13,.045*bottom,1)
  box(c,122,y,1676,245,0xffffff,48,bottom)
  box(c,122,y,1676,245,0xd8d5cd,48,bottom,1.4)
  label(c,'Reply…',169,y+65,37,0x7d7a72,426,-.21,0,bottom)
def prompt_metrics(s,zoom=1):
 return tw(s,38,439,-.29)*zoom+78*zoom,101*zoom
def bubble(c,s,x,y,zoom=1,a=1,show=1,align=1,inkcolor=NEARBLACK,fill=CAPSULE):
 w,h=prompt_metrics(s,zoom)
 cx=x+w*(.5-align)
 if show:
  box(c,cx-w/2,y-h/2,w,h,fill,31*zoom,a*show)
 label(c,s,cx,y,38*zoom,inkcolor,439,-.29*zoom,a=a)
 return cx-w/2,y-h/2,w,h
def first_prompt(c,f,variant=0):
 if f<477 or f>854:return
 q=step(f,487,537,soft)
 opacity=1.-step(f,776,819)
 s=STUDY_ASK if variant else ASK
 z=lerp(1.411,1,step(f,553,607))
 w,h=prompt_metrics(s,z)
 phase=step(f,553,607)
 box_progress=step(f,503,556,soft)
 px=lerp(960,1714-w*.5,phase)
 py=lerp(545,211,phase)

 top=step(f,554,611)-step(f,786,835)
 chrome(c,top)
 if q==1:
  bubble(c,s,px,py-48*(1-opacity),z,opacity,box_progress,.5)
 else:
  box(c,px-w*.5,py-h*.5,w,h,CAPSULE,31*z,box_progress)
  # Two thoughts, with "by episode." claiming the space opened by the suffix.
  c.save()
  clip(c,243,493,1434,114)

  intro='Please' if variant else 'Claude,'
  for j,part in enumerate([intro,'plot the fountain heights','by episode']):
   words=['',intro+' ',intro+' plot the fountain heights '][j]
   run,bb,span1=lettering(part,38*z,439,-.29*z)
   _,x0,y0,_,_=laid(s,px,py,38*z,439,-.29*z)
   x0+=tw(words,38*z,439,-.29*z)+(-.29*z if words else 0)
   v=step(f,487+7*j,523+7*j,out)
   c.drawTextBlob(run,x0,y0+58*(1-v),ink(NEARBLACK,v))
  c.restore()
def paint(c,f,w=1920,variant=0,full=None,seed=0):
 if f<=330:original(c,f,w,full)
 else:paper(c,lerpk(PAPER,APP,step(f,451,530)))
 if f>285 and f<460:ledger(c,f)
 if f>330:file_motion(c,f,variant)
 first_prompt(c,f,variant)
 request_stop(c,f,variant)


