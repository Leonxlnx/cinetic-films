"""A two-week cycle with weekends, issue-count estimates, auto-add enabled and one newly active issue."""
from product import *

T0=0.;NOW=8.375;END=14.
SCOPE=0xFF74767A
START=0xFFE9C214
COMPLETE=0xFF6778ED
RATES=(SCOPE,START,COMPLETE)
HEADS=('Scope','Started','Completed')
TOTALS=(('10','7 · 70%','4 · 40%'),('11','8 · 73%','4 · 36%'))
NAMES=(('Jun 1',.0),('Jun 8',7.),('Jun 15',14.))
DAY=2.*pi
def app(x):return x*2.235+982.
def standard(d,captions=True,proof=False):
 if captions:d.field(UI_BG)
LEFT=975.
FAR=(1031.,851.,789.,274.)
NEAR=(-2080.,1060.,7000.,980.)

class Plot:
 """The same chart is seen at two distances. The lines also lift the new phrase out of the report rows."""
 def __init__(self,pos,amend=0.):
  self.pos=pos
  self.u,self.v,self.w,self.h=lerps(NEAR,FAR,pos)
  self.amend=amend
  self.n=10.+amend
  self.stroke=mix(9.,3.5,pos)
  self.top=self.v-self.h
  self.r=self.u+self.w
  self.now=self.xx(NOW)
 def xx(self,t):
  return self.u+t*self.w/END
 def yy(self,n):
  return self.v-n*self.h/self.n
 def bands(self,d,a):
  # Striped weekends use true chart columns. Their spacing remains physical at both distances.
  if a<.002:return
  lo=self.top;hi=self.v
  tint=color(0xFF24262A,0xFF343537,self.pos)
  half_tan=.54
  stride=mix(24.,12.,self.pos)
  line=mix(2.5,2.1,self.pos)
  for day in (5.,12.):
   x=self.xx(day);r=self.xx(day+2.)
   if r<0. or x>1920.:continue
   with d.cut((x,lo,r,hi)):
    p=sk.Path()
    b=x-self.h*half_tan
    while b<r+stride:
     p.moveTo(b,hi);p.lineTo(b+self.h*half_tan,lo);b+=stride
    d.path(p,tint,a,w=line,cap=False)
 def profile(self,idx):
  if idx==0:return [(0.,10.),(7.,10.),(8.,10.),(NOW,10.+self.amend),(END,10.+self.amend)]
  if idx==1:values=(0.,1.,2.,3.,4.,6.,6.,6.,7.,7.+self.amend)
  else:values=(0.,0.,1.,1.,2.,3.,3.,3.,4.,4.)
  return list(zip((0.,1.,2.,3.,4.,5.,6.,7.,8.,NOW),values))
 def chart_point(self,idx):
  return self.now,self.yy((self.n,7.+self.amend,4.)[idx])
 def curve(self,idx,depth=1.):
  zero=(10.,6.,3.)[idx]
  data=self.profile(idx)
  points=[(self.xx(day),self.yy(mix(zero,n,depth))) for day,n in data]
  slants=[(points[i+1][1]-points[i][1])/(points[i+1][0]-points[i][0]) for i in range(len(points)-1)]
  # Monotone cubic Hermite keeps horizontal stretches perfectly level and forbids overshoot.
  tangents=[slants[0]]
  for g,h in zip(slants[:-1],slants[1:]):tangents.append(2*g*h/(g+h) if g*h>0. else 0.)
  tangents.append(0.)
  p=sk.Path();p.moveTo(*points[0])
  for i,((x,y),(xx,yy)) in enumerate(zip(points[:-1],points[1:])):
   l=(xx-x)/3
   p.cubicTo(x+l,y+l*tangents[i],xx-l,yy-l*tangents[i+1],xx,yy)
  return p,points[-1]
 def draw_line(self,d,idx,depth=1.,a=1.,fill_a=1.,show_dot=1.,tint=None,stroke=None):
  if a<.001:return
  p,end=self.curve(idx,depth)
  tint=tint or RATES[idx]
  if fill_a>.002:
   fill=sk.Path(p)
   fill.lineTo(end[0],self.v)
   fill.lineTo(self.u,self.v)
   fill.close()
   ray=grad((0.,self.yy((10.,7.,4.)[idx])),(0.,self.v),
    (0.,alpha(tint,(.047,.096,.073)[idx])),(.87,alpha(tint,.004)),(1.,alpha(tint,0.)))
   d.path(fill,ray,fill_a*a)
  d.path(p,tint,a,w=stroke or self.stroke,cap=False)
  if idx>0 and show_dot>.002:d.circle(*end,mix(18.,7.3,self.pos)*show_dot,tint,a)
 def ideal(self,d,a):
  if a<.01:return
  days=(0.,5.,7.,12.,14.)
  n=(0.,5.,5.,10.,10.)
  p=linepath(*[(self.xx(t),self.yy(s*self.n/10.)) for t,s in zip(days,n)])
  d.path(p,COMPLETE,a,w=mix(4.2,3.3,self.pos),dash=([mix(8.,4.7,self.pos),mix(12.,8.,self.pos)],0.))
 def captions(self,d,a):
  if a<.002:return
  for i,(tag,day) in enumerate(NAMES):
   x=self.xx(day)
   d.line(x,self.v,x,self.v+14.,UI_META,2.1,a)
   x+=39. if i==0 else (-39. if i==2 else 0.)
   d.ui(tag,28.5,x,self.v+44.,UI_META,a,align=.5,weight=432)

def dashboard(d,f,a=1.,step=0.,arrive=1.):
 if a<.002:return
 shift=34.*(1.-arrive)
 # Date tags and title. Dimensions sampled from Linear's cycle detail sidebar.
 with d.pose(0.,shift):
  d.box(1026.,133.,132.,52.,0xFF202123,6.,a)
  d.box(1169.,133.,298.,52.,0xFF202123,6.,a)
  d.ui('Current',27.5,1092.,159.,UI_DUST,a,align=.5)
  d.ui('Jun 1',27.5,1191.,159.,UI_DUST,a,weight=438)
  d.line(1290.,159.,1312.,159.,UI_META,2.9,a)
  d.path(linepath((1304.,150.),(1313.,159.),(1304.,168.)),UI_META,a,w=2.9)
  d.ui('Jun 14',27.5,1344.,159.,UI_DUST,a,weight=438)
  d.ui('Cycle 24',43.,1031.,242.,UI_PRIMARY,a,weight=495)
  star(d,1739.,242.,38.,UI_META,a);dots(d,1800.,242.,36.,UI_META,a)
  shadowrule(d,316.,LEFT,W-LEFT,a)
  d.ui('Progress',32.,1031.,385.,UI_DUST,a,weight=487)
  d.path(poly([(1191.,380.),(1204.,380.),(1197.5,391.)]),UI_META,a)
  for i,xx in enumerate((1040.,1273.,1545.)):
   # The three legend totals change together only after ENG-421 starts.
   d.box(xx,454.,14.,14.,RATES[i],2.2,a)
   d.ui(HEADS[i],29.,xx+30.,462.,UI_SECOND,a,weight=445)
   with d.cut((xx+18.,486.,xx+258.,537.)):
    for j in (0,1):
     if (j==0 and step>.999) or (j==1 and step<.001):continue
     value=TOTALS[j][i]
     d.ui(value,33.,xx+30.,511.+(j-step)*47.,UI_PRIMARY,a,weight=495,tab=True)
def chart_field(d,f,p,exposure=1.,dot=1.,body=1.,legend=1.,muted=0.):
 pos=p.pos
 fade=exposure*body
 if fade<.001:return
 d.box(LEFT,0.,W-LEFT,H,UI_BG,a=pos*body)
 d.box(LEFT,0.,1.7,H,UI_EDGE,a=smooth(pos,.82,1.)*body)
 p.bands(d,mix(.21,.72,pos)*fade)
 p.ideal(d,mix(.24,.91,pos)*fade)
 for i in range(3):
  shade=color(RATES[i],UI_BG,muted)
  p.draw_line(d,i,1.,fade,1.,dot,shade)
 a=smooth(pos,.69,1.)*body*legend
 p.captions(d,a)
 dashboard(d,f,a,p.amend,smooth(pos,.67,1.))

if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280,bg=UI_BG)
 p=Plot(1.,1.)
 chart_field(d,1190.,p)
 d.save('chart-native.png')
