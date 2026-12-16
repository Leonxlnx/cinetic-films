"""Map the ink supply in two real words across thin strips of the sheet.

Each slice is paired by cumulative occupied length. A counter can split one
source interval into multiple receiving intervals. The map retains the order of
the ink in the paper. All strips recombine into the actual shaped endpoints.
"""
from paper import *

def intervals(m,size,box,vertical=False):
 # 2.5 × supersampling. Each row or column is measured across its central third.
 s=2.5
 x,y,r,b=box
 w,h=math.ceil(s*(r-x)),math.ceil(s*(b-y))
 a=sk.Surface(w,h);c=a.getCanvas();c.clear(0);c.scale(s,s);c.translate(-x,-y)
 m.draw(c,WHITE)
 data=pixels(a)[:,:,3].astype('f')/255
 if vertical:data=data.T
 h,w=data.shape
 start=y if vertical else x
 L=[]
 for j in range(size):
  bar=(j+.5)*h/size
  i0=max(0,int(np.floor(bar-.19*h/size)))
  i1=min(h,int(np.ceil(bar+.19*h/size)))
  coverage=data[i0:i1].mean(axis=0)
  filled=coverage>.44
  edges=np.diff(filled.astype('int8'),prepend=0,append=0)
  left=np.where(edges>0)[0];right=np.where(edges<0)[0]
  spans=[]
  for l,r in zip(left,right):
   u=float(l)
   if l>0:u=l-.5+(.44-coverage[l-1])/(coverage[l]-coverage[l-1])
   v=float(r)
   if r<w:v=r-.5+(coverage[r-1]-.44)/(coverage[r-1]-coverage[r])
   if v>u:
    spans.append((float(start+u/s),float(start+v/s)))
  L.append(spans)
 return L

def partition(x):
 if not x:return []
 plen=sum((r-l) for l,r in x)
 total=0;out=[]
 for i,(l,r) in enumerate(x):
  out.append([total/plen,(total+r-l)/plen,l,r])
  total+=r-l
 return out
def pieces(A,B):
 if not A and not B:return []
 if not B:return [((l,r),((l+r)*.5,(l+r)*.5)) for l,r in A]
 if not A:return [(((l+r)*.5,(l+r)*.5),(l,r)) for l,r in B]
 ans=[]
 for p0,p1,x0,x1 in partition(A):
  for q0,q1,y0,y1 in partition(B):
   left=max(p0,q0)
   right=min(p1,q1)
   if right-left<=1e-6:continue
   def along(z):return lerp(x0,x1,(z-p0)/(p1-p0))
   def new(z):return lerp(y0,y1,(z-q0)/(q1-q0))
   ans.append(((along(left),along(right)),(new(left),new(right))))
 return ans

class Transfer:
 def __init__(self,a,b,count=32,vertical=False):
  self.a=a;self.b=b
  x=min(a.box[0],b.box[0]);y=min(a.box[1],b.box[1]);r=max(a.box[2],b.box[2]);d=max(a.box[3],b.box[3])
  box=(x,y,r,d);self.bounds=box
  A=intervals(a,count,box,vertical);B=intervals(b,count,box,vertical)
  self.vertical=vertical
  self.cells=[]
  origin=x if vertical else y
  stop=r if vertical else d
  dy=(stop-origin)/count
  self.pitch=dy
  for i,(old,new) in enumerate(zip(A,B)):
   z=(i+.5)/count
   self.cells.append((z,lerp(origin,stop,z),pieces(old,new)))

 def draw(self,c,q,col,dx0=0,dx1=0,bend=1.,light=1.,phase=0):
  if q<=0:self.a.draw(c,col,dx0);return
  if q>=1:self.b.draw(c,col,dx1);return
  # The letter edge becomes a sheet boundary while it changes its length.
  start=e(q,0,.135)
  end=e(q,.865,1)
  if start<1:self.a.draw(c,col,dx0,opacity=1-start)
  if end>0:self.b.draw(c,col,dx1,opacity=end)
  r=e(q,.076,.924);k=sin(pi*r)
  amp=(1-end)*start
  x0,y0,x1,y1=self.bounds
  cx=(x0+x1)*.5;cy=(y0+y1)*.5
  scale=self.pitch
  for index,(f,y,cells) in enumerate(self.cells):
   phase0=pi*(1.9*f-1.10*r+phase)
   motion=sin(phase0)
   prog=limit(r+k*(.128*motion+.081*(2*f-1))*bend)
   offset=lerp(dx0,dx1,prog)
   depth=k*(.7+.3*cos(phase0*1.65))
   shear=depth*(.088+motion*.053)*bend
   lift=k*(13*motion+6*cos(phase0*2))*bend
   open0=1-(.24+.18*abs(motion))*depth
   hh=(.485*scale)*open0
   spot=(f-.47)*7-k*3.2+r*3+phase
   hit=exp(-spot*spot)
   shade=limit(.11*depth*(1+sin(phase0*2.7))+.04*depth)
   tint=mix(col,0xff264862,shade)
   tint=mix(tint,WHITE,hit*depth*.68*light)
   if hit*depth*light>.1 and col==WHITE:tint=mix(tint,0xff7acfff,hit*depth*.63*light)
   tint=alpha(tint,amp)
   for (u,v),(s,t) in cells:
    a=lerp(u,s,prog);b=lerp(v,t,prog)
    if b-a<.025:continue
    def vertex(z,high):
     if self.vertical:
      return (y+offset+high*hh+shear*(z-cy),z+lift)
     return (z+offset+lift,y+high*hh+shear*.54*(z-cx))
    pts=[vertex(a,-1),vertex(b,-1),vertex(b,1),vertex(a,1)]
    if depth>.3:
     poly(c,[(x+depth*.7,y_+depth*1.2) for x,y_ in pts],alpha(0xff00162a,.53*depth*amp))
    poly(c,pts,tint)

_cache={}
def transfer(a,b,count=32,vertical=False):
 k=a.path.getGenerationID(),b.path.getGenerationID(),count,vertical
 if k not in _cache:
  if len(_cache)>40:_cache.clear()
  _cache[k]=Transfer(a,b,count,vertical)
 return _cache[k]

def action(c,a,b,q,ca,cb,count=32,vertical=False,**options):
 col=mix(ca,cb,h(q))
 if q<=0:a.draw(c,col,dx=options.get('dx0',0));return
 if q>=1:b.draw(c,col,dx=options.get('dx1',0));return
 transfer(a,b,count,vertical).draw(c,q,col,**options)

