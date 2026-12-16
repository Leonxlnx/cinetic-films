"""Measure the motion of the printed contours before choosing an exposure.
The measurements are geometric. They do not rasterise a sequence or store images.
Every source path is sampled twice near the exposure centre, with matching
endpoints, tracing controls and individual character transforms. Extra
observations are made along the cuts in the paper.
"""
from assembly import *
from geometer import Measure,bounds,path_id
import json,ctypes,hashlib,time,collections
from folio import LETTERS as PAPER,motion_key
def key():return motion_key()
TRAJECTORY=ROOT/'work'/'exposure.json'
class Study(Measure):
 def __init__(self):
  super().__init__()
  self.ink={}
  self.top=H
  self.bottom=0
  self.paper=False
 def drawPaint(self,*a):pass
 def note(self,ident,box,points=(),k=1.):
  a,b,d,f=box
  if d<-15 or a>W+15 or f<-15 or b>H+15 or k<.009:return
  if f-b>1000:self.paper=True
  self.top=min(self.top,b); self.bottom=max(self.bottom,f)
  step=ident[0]
  self.index[step]+=1
  label=(step,self.index[step])
  self.ink[label]=(np.asarray(tuple(box)+tuple(points),np.float32),k)
 def drawPath(self,p,paint):
  if p.isEmpty():return
  # The advance of a curled or changing letter can be faster than
  # the advance of its bounding box. Include material points in every path.
  b=self.m.mapRect(p.getBounds())
  points=[]
  n=p.countPoints()
  step=max(1,(n+14)//15)
  for i in range(0,n,step):
   pt=p.getPoint(i)
   q=self.m.mapXY(pt.x(),pt.y())
   points.extend((q.x(),q.y()))
  self.note(path_id(),b,points,paint.getAlphaf())
 def drawLine(self,a,b,d,e,p):
  r=sk.Rect.MakeLTRB(min(a,d),min(b,e),max(a,d),max(b,e))
  self.note(path_id(),self.m.mapRect(r),(),p.getAlphaf())
 def drawRect(self,r,p):
  k=self.m.mapRect(r)
  if k.width()>=W-20 and k.height()>=H-20:return
  self.note(path_id(),k,(),p.getAlphaf())
 def drawRoundRect(self,r,a,b,p):self.drawRect(r,p)
 def clipPath(self,p,*args,**kwargs):pass
 def clipRect(self,r,*args,**kwargs):pass
 def clipRRect(self,r,*args,**kwargs):pass
def trajectory(t):
 if 207<t<249:
  q,x,k=front.edge_phase(t)
 elif 2221<t<2266:
  q=gentle(t,2221,2265);x=lerp(-330,X,q);k=.2+.068*bell(q)
 elif 2293<=t<2367:
  q=gentle(t,2296,2359);x=lerp(X,decision.AXIS,q);k=decision.TILT
 elif 2449<t<2517:
  q=gentle(t,2457,2517);x=lerp(decision.AXIS,X,q);k=decision.TILT+.044*bell(q)
 elif 2536<t<2559:
  q=gentle(t,2536,2559);x=lerp(X,-225,q);k=decision.TILT+.036*bell(q)
 else:return None
 return tuple(x+k*v for v in [-Y,0,Y])
def marks(t):
 s=Study();frame(s,t)
 assert not s.stack
 return s
def speeds(f,half=.16):
 if f>=HOLD:return [0.,0,H,'hold']
 left=f-half if f not in HARD_CUTS else f
 right=f+half
 dt=right-left
 candidates=[(0.,'flat')]
 a=marks(left);b=marks(right)
 top=max(0,math.floor(min(a.top,b.top)-68));bot=min(H,math.ceil(max(a.bottom,b.bottom)+68))
 e0=trajectory(left);e1=trajectory(right)
 if e0 and e1:
  direct=max(abs(j-i) for i,j in zip(e0,e1))/dt
  candidates.append((direct,'seam'))
  top=0;bot=H
 if a.paper or b.paper:top=0;bot=H
 for label in a.ink.keys() & b.ink.keys():
  p,k=a.ink[label];q,j=b.ink[label]
  scale=math.sqrt(max(k,j))
  if len(p)!=len(q):p=p[:4];q=q[:4]
  delta=(p-q)/dt
  d=float(np.max(np.hypot(delta[0::2],delta[1::2])))
  if d>166:
   # New face of a rotating word or a changed source path.
   # The two positions are not points on the same exposure.
   d=float(abs(delta[:4]).max())
   if d>166:continue
  if 'form_menu' in label[0] and 'drawRect' not in label[0]:scale*=.88
  candidates.append((d*scale,label[0]))
 x,label=max(candidates)
 if top>=bot:top=0;bot=H
 return [round(x,3),top,bot,label]
def measure():
 start=time.monotonic()
 data=[]
 for i in range(DURATION):
  if i%400==0:guard.budget(ROOT,10)
  data.append(speeds(i))
 # A one-frame lookaround protects a change of contour identity.
 # Keep the tap count stable through a slow deceleration.
 clean=[]
 for f,p in enumerate(data):
  k=p[0]
  if f in HARD_CUTS:k=0.
  elif f+1<len(data):
   if data[f-1][0]>k and data[f+1][0]>k:
    k=max(k,.85*min(data[f-1][0],data[f+1][0]))
  clean.append([round(k,3),p[1],p[2]])
 TRAJECTORY.write_text(json.dumps({'key':key(),'motion':clean},separators=(',',':')),encoding='utf-8')
 (ROOT/'work'/'point-traces.json').write_text(json.dumps(data),encoding='utf-8')
 print('Geometry elapsed',round(time.monotonic()-start,2),flush=True)
 winners={}
 for i,(v,x,y,kind) in enumerate(data):
  winners[kind]=max(winners.get(kind,(0.,0)),(v,i))
 for val,label in sorted([(v,k) for k,v in winners.items()],reverse=True)[:21]:print(val,label)
 return clean
def read():
 data=json.loads(TRAJECTORY.read_text())
 if data['key']!=key():raise ValueError('Picture source changed. Remeasure with shutter.py')
 return data['motion']
def exposure(speed,width=1920,inside=1.):
 # Print and screen. A short global shutter keeps the small letters readable.
 # The exposure is near 140 degrees during the readable portion of a move
 # and narrows to preserve definition at the point of highest acceleration.
 if speed<2.1 or inside<=0:return 1,0.
 aperture=inside*(.228+.158/(1+(speed/28.)**2))
 span=aperture*speed*width/W
 points=max(3,math.ceil(span/1.125))
 return min(59,points+(1-points%2)),aperture
def ray_times(frame_no,n,aperture):
 assert n%2==1
 yield float(frame_no)
 for j in range(1,n//2+1):
  delta=aperture*j/n
  yield frame_no-delta
  yield frame_no+delta
def overview(data):
 for width in [960,W]:
  bundle=collections.Counter()
  pixels=0
  for f,(v,t,b) in enumerate(data):
   n,a=exposure(v,width)
   bundle[n]+=1;pixels+=1+(n-1)*(b-t)/H
  print(width,'integrations',sum(k*v for k,v in bundle.items()),'field equivalent',round(pixels),
         'distribution',dict(sorted(bundle.items())))
if __name__=='__main__':overview(measure())

