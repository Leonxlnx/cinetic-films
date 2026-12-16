"""Edit page · make a cut, close the gap, compress time."""
from interface import *
from pathlib import Path
import subprocess as sp
def prepare_wave():
 for stem,name,start,dur in [('room','plates/ep05.mp4',.5,26),('score','sound/trailer.mp3',28.154,25)]:
  dst=R/'data'/(stem+'.npy')
  if dst.exists():continue
  q=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-ss',str(start),'-t',str(dur),'-i',str(R/name),'-vn','-ar','24000','-ac','2','-f','f32le','pipe:1'])
  a=np.frombuffer(q,np.float32).reshape(-1,2)
  np.save(dst,a.copy())
@memo(8)
def sound(stem):
 if not (R/'data'/(stem+'.npy')).exists():prepare_wave()
 return np.load(str(R/'data'/(stem+'.npy')))
@memo(45)
def trace(stem,dur=8,start=0,channel=0,n=1200):
 raw=sound(stem)
 a=raw[round(start*24000):round((start+dur)*24000),channel]
 q=max(1,len(a)//n)
 n=min(n,len(a)//q)
 split=a[:n*q].reshape(n,q)
 scale=1/max(.01,np.percentile(np.abs(split),99.74))
 hi=np.minimum(1,np.maximum(.01,split.max(axis=1)*scale))
 lo=np.minimum(1,np.maximum(.01,-split.min(axis=1)*scale))
 p=sk.Path()
 p.moveTo(0,0)
 for i,v in enumerate(hi):p.lineTo(i/n,-v)
 for i in range(n-1,-1,-1):p.lineTo(i/n,lo[i])
 p.close()
 return p
def waveform(c,stem,x,y,w,h,dur=8,start=0,col=0xdceedf,channel=0,n=1100,a=1):
 c.save()
 c.translate(x,y);c.scale(w,h/2)
 c.drawPath(trace(stem,dur,start,channel,n),ink(col,a))
 c.restore()
def audioclip(c,x,y,w,h,stem='score',label='Trailer.wav',dur=8,start=0,edit=True,level=1.,muted=False,selected=False):
 col=0x488b67 if not muted else 0x3f544a
 box(c,x,y,w,h,0x0d0e0e,3.8)
 box(c,x+1,y+1,w-2,h-2,col,3)
 c.save();clip(c,x+3,y+1,w-6,h-2,2)
 a=.63 if muted else 1
 mid=y+(h-23)/2
 waveform(c,stem,x,mid,w,(h-24)*.88*level,dur,start,0xe8f7ed,0,1240,a)
 line(c,x,mid,w+x,mid,0x132c24,.89,.67)
 line(c,x,mid+1,w+x,mid+1,0xd3ffe5,.58,.32)
 box(c,x,y+h-24,w,24,0x254837 if not muted else 0x292f30,a=.45)
 if edit:link_icon(c,x+17,y+h-12,0xe7fff1)
 tx(c,label,x+(33 if edit else 7),y+h-12,15,0xf0fffb if not muted else MUTED,0)
 c.restore()
 if selected:box(c,x+.7,y+.7,w-1.4,h-1.4,RED,3,1,2.4)
def header(c,y,h,video,label,tag='V1',mute=False):
 box(c,-540,y,860,h-1,CHROME)
 box(c,72,y,2,h-1,0x4f819d if video else 0x44835f)
 button(c,92,y+9,43,23,tag,False,0x303a42,14)
 button(c,144,y+9,43,23,tag,True,0x303a42,14)
 tx(c,label,93,y+h*.68,15,0xbec1c8,0,1)
 if video:
  tx(c,'< >',229,y+20,17,0xe9ebee)
  box(c,254,y+13,21,14,MUTED,1,1,1.3)
  for n in [-1,1]:
   for i in range(3):box(c,264+8*n,y+14+i*4,1.6,2.,MUTED)
 else:
  for i,t in enumerate('SM'):
   button(c,209+i*29,y+9,22,22,t,i==1 and mute,0x33343a,13)
  tx(c,'2.0',286,y+20,13,MUTED)
 line(c,-520,y+38,319,y+38,RIM)
 line(c,319,y,319,y+h,RIM)
def strip(c,left,y,w,h,start,count=1,selected=False,zoom=1.88,border=0x437aab,continuous=False,label='Kīlauea.mp4',live=None):
 box(c,left,y,w,h,0x101112,3.2)
 box(c,left+1,y+1,w-2,h-2,border,2.5)
 c.save();clip(c,left+4,y+3,w-8,h-7,1.6)
 sw=(h-29)*16/9
 for i in range(int(w/sw)+1 if continuous else 2):
  x=left+4+i*sw if continuous or not i else left+w-4-sw
  if not continuous and i==1 and w<1.6*sw:continue
  frame_i=int(start+count*i/(w/sw if continuous else 1))
  frame_i=min(frame_i,749)
  if live is not None and i==0:draw(c,live,x,y+4,sw,h-29)
  else:clipthumb(c,frame_i,x,y+4,sw,h-29,0,zoom,.648 if zoom>1.3 else .536,.517)
  box(c,x,y+4,sw,h-29,RIM,1,1,1.)
 if h>=39:
  link_icon(c,left+18,y+h-13)
  tx(c,label,left+33,y+h-13,15.2,TEXT,0)
 c.restore()
 if selected:box(c,left+1.3,y+1.3,w-2.6,h-2.6,RED,3.3,1,2.5)
def speed(c,x,y,w,h,srcpt,amt,active,open_,sel=1,show_curve=1):
 # 'speed point' of the first section controls the duration of source seconds 0 to 4
 border=0x0895bf
 top=y-34*open_
 bottom=top+h+48*open_
 box(c,x,top,w,bottom-top,border,3)
 c.save();clip(c,x+2,top+2,w-4,bottom-top-4,2)
 h0=top+30;h1=bottom-30
 sw=(h1-h0)*16/9
 density=max(1.,500/(srcpt-x))
 for i in range(int(w/sw)+1):
  xx=x+3+i*sw
  frame_i=35+round(min(xx-x,srcpt-x)*density*.76+max(0,xx-srcpt)*.45)
  clipthumb(c,min(frame_i,739),xx,h0+1,sw,h1-h0-1,0,1.84,.646,.508)
  line(c,xx,h0,xx,h1,0x081317,.87,.94)
 box(c,x,h0,w,20,0x013047,a=.69)
 for a,b,delta in [(x+8,srcpt,16/max(1,sqrt(density))),(srcpt+11,x+w,16)]:
  for j in range(int(max(0,(b-a)/delta))):
   tri(c,a+j*delta,h0+10,4.7,0x0fceff,0,0,.98)
 for dy,op in [(top+15,1),(bottom-15,0)]:
  if op:
   for q in [-1,1]:line(c,x+11,dy-4.9*q,x+20,dy+4.9*q,0x10232e,1.7)
   tx(c,'Speed Change',x+28,dy,16.3,TEXT,0,1)
   if w>430:tx(c,'Kīlauea.mp4',x+w*.57,dy,16,TEXT,.5,1)
  else:
   for u,v in [(lerp(x,srcpt,.5),int(round(density*100))),(lerp(srcpt,x+w,.5),100)]:
    tx(c,str(v)+'%',u-5,dy,17,0xe8f4fd,.5,1)
    tri(c,u+26,dy,4.5,0x082b3d,90)
 c.restore()
 line(c,srcpt,h0,srcpt,bottom-5,0x13222f,4.4);line(c,srcpt,h0,srcpt,bottom-5,0xf1f0eb,1.8)
 for yy,inv in [(h0+2,1),(bottom-3,-1)]:
  pts=[(srcpt-9,yy),(srcpt+9,yy),(srcpt+9,yy+inv*10),(srcpt,yy+inv*20),(srcpt-9,yy+inv*10)]
  poly(c,pts,0x162734,2,1,True);poly(c,pts,0xffffff if active else 0xd4e4ee)
  for dx in [-2,2]:line(c,srcpt+dx,yy+inv*4,srcpt+dx,yy+inv*10,0x677780,1.15)
 box(c,x+1,top+1,w-2,bottom-top-2,RED,3,sel,2.56)
 return bottom
def slowdown_curve(c,x,y,w,srcpt):
 box(c,x,y,w,167,0x24252a)
 box(c,x,y,w,28,0x1e1f23)
 box(c,x+7,y+6,15,15,0xb9babe,2,1,1.15);tri(c,x+14.5,y+14,4,0xd8d9de,90)
 tx(c,'Retime Speed',x+31,y+14,15.2,TEXT,0,1)
 tx(c,'300.00%',x+7,y+41,13.4,0xcacdd2,0)
 box(c,x+w-68,y+4,22,20,0x47474a,2)
 for xx in [x+w-56,x+w-26]:
  line(c,xx-7,y+17,xx+7,y+11,MUTED,1.35);ring(c,xx,y+14,2.8,TEXT)
 low=122;high=low-84*unit((500/(srcpt-x)-1)*.5)
 mid=lerp(high,low,.5)
 p=sk.Path();p.moveTo(x,y+high);p.lineTo(srcpt-100,y+high)
 p.cubicTo(srcpt-35,y+high,srcpt-38,y+mid,srcpt,y+mid)
 p.cubicTo(srcpt+38,y+mid,srcpt+35,y+low,srcpt+100,y+low)
 p.lineTo(x+w,y+low)
 c.drawPath(p,ink(0xea564b,1,1.22))
 line(c,srcpt-50,y+mid,srcpt+50,y+mid,0xec6258,1,.75)
 for u in (-50,50):ring(c,srcpt+u,y+mid,2.5,0xb64644)
 ring(c,srcpt,y+mid,4.1,RED)
def edit_geometry(f):
 # Keep each point of contact in the same coordinate system as its controls.
 split=f>=129
 remove=step(f,165,184,soft)
 reveal=step(f,207,225,glide)
 compress=step(f,266,319,soft)
 start=360
 left=lerp(742,start,remove)
 first=lerp(500,500/3,compress)
 mainw=first+420
 ph=key(f,(0,405),(90,742,soft),(166,742),(184,360,soft),(325,360),(378,360+500/3,lambda t:t),(490,360+500/3+287,lambda t:t))
 return split,remove,reveal,compress,left,first,mainw,ph
def edit_cam(f):
 # The source monitor above frame 0 is exactly 16:9.
 y0=201.375; s0=1920/1112
 pull=step(f,9,47,film)
 aim=step(f,60,101,glide)
 focus=step(f,103,127,soft)
 release=step(f,145,190,glide)
 pullback=step(f,191,213)
 close=step(f,222,258)
 slide=step(f,266,319,soft)
 sweep=step(f,328,391,film)
 zoom=geo(s0,1.06,pull)*geo(1,3.55,aim)*geo(1,.907,focus)*geo(1,1.6/(3.55*.907),release)*geo(1,1.16/1.6,pullback)*geo(1,3./1.16,close)*geo(1,.926,slide)
 cx=960-33*pull-206*aim+10*focus+47*release+113*pullback-107*close-138*slide
 cy=lerp(y0,655,pull)-99*aim+152*focus-38*release+4*pullback+20*close+6*slide
 return geo(zoom,s0,sweep),lerp(cx,960,sweep),lerp(cy,y0,sweep)
def ed_source(f):
 if f<93:return max(0,round(f*25/60))
 if f<=324:return 35
 dt=f-325
 return int(round(35+min(dt,53)*3*25/60+max(0,dt-53)*25/60))
def edit(c,f,width=1920):
 s,x,y=edit_cam(f)
 c.save();camera(c,s,x,y)
 split,remove,reveal,compress,left,first,mw,ph=edit_geometry(f)
 box(c,-800,-900,3700,2300,0x151619)
 if f<87 or f>179 and f<238 or f>=325:
  raw=media(ed_source(f),min(1920,max(640,round(width*1112/1920*s))),1.88,.653,.475)
  draw(c,raw,404,-111.375,1112,625.5)
 box(c,-800,514,3700,41,0x202126)
 transport(c,959,534,f<=75 or f>=325,False)
 tx(c,tc((ph-360)*.006),1527,534,16,0xd5d6d8,.95,1)
 edittools(c,555,f>=89 and f<145,77<=f<92)
 box(c,-800,607,3700,410,TRACK)
 ticktrack(c,607,ph,125,(ph-360)/125)
 box(c,-500,607,820,36,CHROME)
 tx(c,tc((ph-360)/125),190,625,22,0xe1e2e3,.5,1)
 y=670
 header(c,644,154,True,'Video 1')
 header(c,799,92,False,'Score','A1')
 header(c,892,94,False,'Crater','A2',True)
 for yy in [643,798,891,986]:line(c,321,yy,2680,yy,RIM,1.35)
 audioclip(c,360,801,1650,88,'score','Trailer.wav',13.2,0,True,1.)
 audioclip(c,360,894,1650,90,'room','Halemaʻumaʻu.wav',13.2,0,False,.65,True)
 if not split:
  strip(c,360,y,1302,119,0,430,False,1.88,0x4478a2,False)
 else:
  if f<165:strip(c,360,y,382,119,0,35,150<=f<165,1.48,0x4478a2)
  if reveal<.04:strip(c,left,y,920,119,35,462,f>=195,1.88,0x4478a2)
  else:
   pt=left+first
   bottom=speed(c,left,y,mw,119,pt,compress,253<=f<=320,reveal)
   if reveal>.98 and f>=222:slowdown_curve(c,left,bottom,mw,pt)
 strip(c,(left+mw if split else 1662),y,780,119,84,108,False,1.01,0x4379a7)
 playhead(c,ph,607,387)
 box(c,392,999,692,8,0x66676c,4)
 pages(c,'Edit',960,1018)
 if f<324:
  px,py=point(f,(42,1078,767),(89,680,580,(782,526)),(99,680,580),(129,742,712,(746,641)),(132,742,712),(150,580,737,(684,774)),(162,580,737),(195,633,719,(628,740)),(224,646,709),(254,857,671,(800,622)),(266,857,671))
  if f>266:px,py=left+first-3,671
  a=step(f,32,49)-step(f,317,324)
  if 92<=f<144:blade_pointer(c,px,py,press(f,129),1.12)
  else:cursor(c,px,py,max(press(f,89),press(f,150),press(f,195),step(f,253,258)-step(f,315,321)),1.08,a)
 c.restore()
if __name__=='__main__':
 guard.budget(R,10);prepare_wave()
 f=int(sys.argv[1]) if len(sys.argv)>1 else 316
 s,c,a=canvas();edit(c,f)
 print(store(f'cut-{f}.jpg',a))


