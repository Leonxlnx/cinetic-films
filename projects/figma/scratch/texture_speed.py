"""Screen velocity of fixed fibres on the visible hemisphere. No renderer needed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import court, rally, volley, prototype, poster, edit
from render import Stage
import csv
class Blank:
    def __getattr__(self,key):
        return lambda *a,**kw:None
class Probe:
    c=fg=Blank()
    ball=Stage.ball
    def paper(self,*a):pass
    def trace(self,b):
        self.center=b;self.ground=None;self.balls=[]
        edit.frame(self,b)
        return self.balls[0] if self.balls else None
none=lambda *a,**kw:None
for menu in (court,rally,volley,prototype,poster):
    for name in ('chalk','cursor','cloth','graphic','layer','box','rr','disk','txt','shade','oval','lockup'):
        if hasattr(menu,name):setattr(menu,name,none)
volley.Pose.shade=none
g=Probe()
n=2700
i=np.arange(n)+.5
x=2.*i/n-1.
r=np.sqrt(1.-x*x)
theta=2.*pi*i/((sqrt(5.)+1.)*.5)
field=np.stack((r*np.cos(theta),x,r*np.sin(theta)),axis=-1)
def projection(a):
    spin=mat(a.ax,a.ay,a.az)
    p=field@spin.T
    normal=np.asarray(a.up)
    h=a.squash
    sx=1./sqrt(h)
    p=sx*p+(h-sx)*np.sum(p*normal,axis=1,keepdims=True)*normal
    uv=np.array((a.x,a.y))+p[:,:2]*(sqrt(a.lens*a.lens-1.)/(a.lens-p[:,2:]))*np.array((a.rx,a.ry))
    ok=(p[:,2]>(1./a.lens))&(uv[:,0]>3)&(uv[:,0]<1917)&(uv[:,1]>3)&(uv[:,1]<1077)
    return uv,ok
rows=[]
prev=None
for i in [*range(113),*range(1076,2350)]:
    if i%50==0:guard.budget(ROOT)
    b=i/(B*FPS)
    a=g.trace(b)
    if a is None:
        prev=None;continue
    q=edit.shutter(b,2)
    if prev is not None and prev[0]==i-1:
        k,v,mask=prev
        xy,inside=projection(a)
        ok=mask&inside
        if ok.sum():
            d=np.linalg.norm(xy[ok]-v[ok],axis=1)
            mean,fast,end=np.percentile(d,(50,94,100))
            rows.append([i,b,q,edit.exposure(b),round(mean,2),round(fast,2),round(end,2),round(edit.exposure(b)*fast/q,2),int(ok.sum())])
        prev=i,xy,inside
    else:prev=(i,*projection(a))
with (S/'material.csv').open('w',newline='') as fp:
    wr=csv.writer(fp);wr.writerow(['frame','beat','samples','shutter','median','p94','max','spacing','count'])
    wr.writerows(rows)
for lo,hi,name in [(0,4,'baseline'),(38,45,'preview'),(45,47.2,'takeoff'),(47.2,48.8,'seam'),(48.8,52.46,'net'),(52.62,56.,'line'),(56.,70,'print'),(70,73,'return'),(73,74.2,'follow'),(74.2,75.2,'wipe'),(75.2,81.62,'rest'),(81.62,83.5,'type')]:
    a=[r for r in rows if lo<=r[1]<hi]
    if not a:continue
    v=max(a,key=lambda r:r[7]);z=max(a,key=lambda r:r[5])
    print('%-9s   max step %5.1f at %.3f  with %2d   max p94 %4d at %.3f'%(name,v[7],v[1],v[2],round(z[5]),z[1]))
for p in (47.86,47.93,48.,48.07,48.14,72.25,72.4,72.54,74.49,74.62,74.76):
    v=min(rows,key=lambda row:abs(row[1]-p))
    print('%6.2f   median %5.1f p94 %5.1f   step %4.1fpx'%(v[1],v[4],v[5],v[7]))
