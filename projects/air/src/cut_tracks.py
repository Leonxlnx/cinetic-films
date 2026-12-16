from cut_tools import *
import film
import wave
# A short 60p project. Time is tracked in frames right through the clip strips and the FCP display.
LEFT=47.
ZOOM=3.25
TOP=552.
RULER=586.
H=63.
LEVEL=717.
YSPAN=74.
def where(frame):return LEFT+frame*ZOOM
def primary(a=0.,b=0.):return LEVEL+34.0*a+34.0*b
def at(i,a=1.,b=1.):
 x=where(film.STARTS[i]);y=primary(a,b)
 if i==0:y-=YSPAN
 if i==1:y-=2*YSPAN
 return x,y
@lru_cache(maxsize=3)
def soundtrack(width):
 # Visible envelopes come from the corresponding 6.25 seconds of the cut.
 with wave.open(str(private/'edit-reference.wav'),'rb') as wav:
  rate=wav.getframerate()
  wav.setpos(30*rate)
  x=np.frombuffer(wav.readframes(round(film.DURATION*rate/60)),dtype='<i2').reshape(-1,2).astype('f4')/32768.
  x=np.max(np.abs(x),axis=1)
 ix=np.round(np.linspace(0,len(x),width+1)).astype(int)
 peaks=np.maximum.reduceat(x,ix[:-1])
 n=round(len(x)/width)
 rms=(np.add.reduceat(x*x,ix[:-1])/max(1,n))**.5
 mix=.67*peaks+.42*rms
 return (.79*mix/(1.e-6+mix.max()))**1.14
@lru_cache(None)
def waveform(w,h):
 pts=soundtrack(w*2)
 p=sk.Path();p.moveTo(0.,0.)
 for i,d in enumerate(pts):
  if i%2==0:p.lineTo(i*.5,-d*h)
  else:p.lineTo(i*.5,-.69*d*h)
 p.lineTo(w,0.);p.close()
 return p
def bar(c,x,y,width,h,name):
 rounded(c,x+.2,y+1.55,width,h,3.54,'07070B',.91)
 rounded(c,x,y,width,h,3.54,'144E2C')
 text(c,name,x+5.,y+13.16,11.44,'86D7A0')
 rule(c,x+.7,y+16.,x+width-.7,y+16.,.63,'232A2A',.47)
 rule(c,x+.6,y+23.,x+width-.6,y+23.,1.,'7DDFA0',.29)
 c.save();c.translate(x,y+h-1.11)
 c.drawPath(waveform(round(width),round(h-15.56)),paint('4E9B71'))
 c.restore()
def filmstrip(c,index,x,y,w,h,fr0,fr1,alpha=1.,rad=0,phase=.5):
 c.save()
 if rad>0:c.clipRRect(rr(x,y,w,h,rad),doAntiAlias=True)
 else:c.clipRect(rect(x,y,w,h))
 count=max(1,int(round(w/(h*16./9.))))
 pitch=w/count
 for j in range(count):
  fr=fr0+(j+phase)/count*(fr1-fr0)
  cell=film.cell(index,fr)
  overlay(c,cell,x+j*pitch-.16,y,pitch+.49,h,alpha)
 c.restore()
def video(c,i,x,y,w,active=False,hover=False,drag=False,alpha=1.,settle=0.):
 # Groups are clips, never decorative duplications. Their individual thumbnail times and labels reflect the source.
 name=film.NAMES[i]
 color='1D3253' if not drag else '244776'
 sh=17.
 rounded(c,x,y+1.17,w,H,3.,'101018',.89*alpha)
 rounded(c,x,y,w,H,3.,color,alpha)
 text(c,name,x+4.3,y+13.09,11.91,'A3C5F1',0,opacity=alpha)
 if hover:rounded(c,x,y,w,sh,2.77,'5898F2',.13*alpha)
 filmstrip(c,i,x+1.06,y+sh,w-2.12,H-sh-1.75,film.MARK_IN[i],film.MARK_OUT[i],alpha)
 rounded(c,x,y,w,H,3.,'263D61',.74*alpha,1.43)
 if active:
  rounded(c,x-.26,y-.23,w+.47,H+.46,3.,YELLOW,alpha,1.89+.31*settle)
 if drag:
  rounded(c,x,y,w,H,3.,'A1CBEF',.26*alpha)
def pin(c,x,y,h):
 rule(c,x,y+3,x,y+h,2.6,'293F61')
 rounded(c,x-1.84,y+h-3.,3.68,6.11,.98,'2B456E')
def ruler(c):
 rule(c,0.,RULER-2.,1470.,RULER-2.,.84,'131313')
 for j in range(30):
  x=where(j*15.)
  heavy=j%4==0
  rule(c,x,RULER+2.,x,RULER+14.2 if heavy else RULER+9.52,.93,'737376' if heavy else '393939')
  if heavy:text(c,timecode(15.*j),x+10.,RULER+13.17,11.04,'939396',0,kern=.016)
def project_bar(c,n=375,pick=-1,stage=0,connect=0.):
 y=TOP+15.79
 rounded(c,0.,TOP,1470.,31.63,0.,'323233')
 for x in [91.,208.,1387.]:rule(c,x,TOP+1.,x,TOP+30.63,.93,'1B1B1C')
 tool(c,'mark',19.12,y,10.76,'6765FF')
 text(c,'Index',30.4,y+4.41,12.76,'DFDFE0')
 for j,name in enumerate(['connect','insert','overwrite','append']):
  tool(c,name,110.+j*29.,y,17.87,GRAY if not connect else LIGHT,.72 if not connect else 1.)
 tool(c,'below',199.,y,10.,'A4A4A5',1.,2.8)
 tool(c,'select',250.,y,19.1,'98989A')
 tool(c,'below',269.,y,10.69,'A4A4A5',1.,2.2)
 tool(c,'left',554.5,y,14.3,LIGHT,1.,2.4)
 text(c,'Take Flight',655.2,y+4.25,12.84,'E4E4E5',1,.5)
 tool(c,'below',701.51,y,12.91,'BCBCBD',1.,2.47)
 w1=0.
 if pick>=0:
  w1=text(c,timecode(film.length(pick),False),724.,y+4.3,12.82,'D7B72B')
  w1+=text(c,' / ',724.+w1,y+4.31,12.1,'8A8A8B')
 text(c,timecode(n,False),724.+w1,y+4.21,12.47,'B2B2B3')
 tool(c,'right',876.,y,14.3,'838385',1.,2.4)
 for j,name in enumerate(['skimming','speaker','meters','phones','snap','film','effects','transition']):
  x=1213.+j*30.7+(13.1 if j>5 else 0.)
  tool(c,name,x,y,17.61 if j!=5 else 14.72,ACCENT if j in [0,1,4] else 'D0D0D0')
 if stage:rule(c,0.,TOP+31.5,1470.,TOP+31.5,.86,'5352DA',.65)
def playhead(c,frame,selected=True,skim=False):
 x=where(frame);y=RULER-2.
 col='EC594C' if skim else 'F5F5F5' if selected else 'A6A6A6'
 rule(c,x+.52,y+4.,x+.52,940.,2.23,'090A0A',.47)
 rule(c,x,y+4.,x,940.,1.16,col,.95)
 if not skim:
  c.save();c.translate(x,y)
  c.drawPath(path('M-3.74 0 L3.74 0 L3.74 6.59 L0 10.37 L-3.74 6.59 Z'),paint(col))
  c.restore()
def timeline(c,s):
 a=s.a;b=s.b;y=primary(a,b)
 rounded(c,0.,TOP,1470.,956.-TOP,0.,'202020')
 project_bar(c,film.DURATION,s.selected,s.focus=='timeline',s.src>=0)
 ruler(c)
 rounded(c,LEFT,y-2.68,(1470.-LEFT),H+5.36,0.,'181819')
 rounded(c,LEFT,y+H+6.,1470.-LEFT,61.,0.,'242525')
 text(c,'Music',5.04,y+H+27.,10.62,'3C8C5D')
 bar(c,LEFT,y+H+10.,film.DURATION*ZOOM,46.24,'Too Fly – Ketsa')
 pin(c,LEFT+4.,y+H-1.,10.)
 for i in [2,3,0,1]:
  if i==3 and not s.azure:continue
  if i in (0,1) and not (s.stack & (1<<i)):continue
  xx,yy=at(i,a,b)
  h=film.length(i)*ZOOM
  if i in (0,1):pin(c,xx+4.,yy+H-1.,y-yy-H+6.1)
  video(c,i,xx+1.,yy,h-2.,s.selected==i,s.hover==i,settle=s.strike)
 if s.drag is not None:
  i,frame,level,op=s.drag
  tx=where(frame)
  if i in (0,1):pin(c,tx+4.,level+H-1.,max(2.,y-level-H+6.1))
  video(c,i,tx+1.,level,film.length(i)*ZOOM-2.,True,False,True,.30+.62*op)
  if op>.72:
   rule(c,tx,RULER+1.,tx,y+H+4.,.89,YELLOW,.96)
   c.drawCircle(tx,y+H+4.,1.77,paint('FFCB18'))
 playhead(c,s.play,s.focus=='timeline')
 if s.skim>=0:playhead(c,s.skim,True,True)
 # macOS lower right resizing arc
 for j in range(2):rule(c,1458.+4.*j,950.,1466.,942.+4.*j,.81,'7C7C7D',.38)
