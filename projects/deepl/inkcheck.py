"""Contour travel checks for the changing letters. This produces no images.

A pair of edges whose endpoints travel linearly can only start or stop
crossing when one of four signed areas changes sign. Each area is a
quadratic. Sweep every such interval after broad phase culling. Curved
segments are polygonized at identical parameter values on the two faces.
"""
from assembly import *
from permutation import corresponding,bits
from geometer import Measure
from controls import FORMAL
import json

def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def close_count(path):
 return sum(1 for v,p in path if v==sk.Path.kClose_Verb)
def flatten(m):
 assert close_count(m)==1
 xy=[]
 p=np.array([0.,0.])
 for op,pts in m:
  cr=np.asarray([(x.x(),x.y()) for x in pts])
  if op in [sk.Path.kMove_Verb,sk.Path.kLine_Verb]:xy.append(cr[-1])
  elif op==sk.Path.kQuad_Verb:
   p0,p1,p2=cr
   for j in range(1,13):
    k=j/12;xy.append((1-k)**2*p0+2*(1-k)*k*p1+k*k*p2)
  elif op==sk.Path.kClose_Verb:pass
  else:raise ValueError(op)
 return np.asarray(xy,np.float64)
def graphic(draw):
 def pose(p):
  g=Measure();draw(g,p)
  assert len(g.ops)==1 and not g.stack
  return flatten(g.ops[0].raw)
 return [(pose(0.),pose(1.))]
def whole(A,B):
 parts=[]
 for a,b in zip(bits(A,True),bits(B,True),strict=True):
  s,t=corresponding(a,b)
  def local(x,a,A):
   return (x*np.array([a.w,a.h])+np.array([a.x-A.x,a.y-A.y]))/np.array([A.w,A.h])
  parts.append((local(s,a,A),local(t,b,B)))
 return parts
def specimens():
 A=U(FORMAL,28.1,0,0,500,align=0)
 B=preferences.informal()
 yield 'Pronoun case',graphic(lambda c,q:front.capital(c,(0,0,1,1),q,NAVY))
 yield 'Do to In, lower case',[tongue.contours()]
 yield 'F to f on lift',graphic(lambda c,q:preferences.presswork.bend_f(c,A.part(0),B.part(5),q,(0,0,1,1),NAVY))
 for j in range(1,6):yield 'Formal '+A.txt[j],whole(A.part(j),B.part(j+5))
 A=agreement.gentle_pair();B=agreement.gentle_pair(True)
 yield 's to S',[corresponding(A.part(2),B.part(6))]
 yield 't to i, stem',[corresponding(bits(A.part(3))[1],bits(B.part(7))[0])]
 yield 'u to n',[corresponding(A.part(6),B.part(4),True)]
 A=alternatives.current();B=gift.question()
 known=set()
 for j,ch in enumerate(A.txt):
  if ch==' ' or ch in known:continue
  yield 'Body '+ch,whole(A.part(j),B.part(j))
  known.add(ch)

def orientation(a,b,c,src,delta):
 ori=src[b]-src[a]
 dv=delta[b]-delta[a]
 arm=src[c]-src[a]
 dw=delta[c]-delta[a]
 return np.stack((cross(ori,arm),cross(dv,arm)+cross(ori,dw),cross(dv,dw)),axis=-1)
def roots(poly):
 c,b,a=np.moveaxis(poly,-1,0)
 square=b*b-4*a*c
 d=np.sqrt(np.maximum(0.,square))
 # Standard stable quadratic roots. Collapse invalid roots to the endpoint.
 k=-.5*(b+np.where(b>=0,d,-d))
 sel=(square>=0)&(abs(a)>1e-14)
 one=np.divide(k,a,where=sel,out=np.zeros_like(c))
 two=np.divide(c,k,where=sel&(abs(k)>1e-14),out=np.zeros_like(c))
 straight=np.logical_and(~sel,abs(b)>1e-14)
 np.divide(-c,b,where=straight&(square>=0),out=one)
 return np.clip(np.stack((one,two),axis=-1),0.,1.)
def intervals(src,dst,next_):
 d=dst-src
 lo=np.minimum(np.minimum(src,src[next_]),np.minimum(dst,dst[next_]))
 hi=np.maximum(np.maximum(src,src[next_]),np.maximum(dst,dst[next_]))
 ix,jx=np.triu_indices(len(src),1)
 valid=(jx!=next_[ix])&(ix!=next_[jx])&np.all((lo[ix]<=hi[jx])&(lo[jx]<=hi[ix]),axis=1)
 ix=ix[valid];jx=jx[valid]
 a,b,c,z=ix,next_[ix],jx,next_[jx]
 area=np.stack([orientation(x,y,r,src,d) for x,y,r in [(a,b,c),(a,b,z),(c,z,a),(c,z,b)]],axis=1)
 r=roots(area).reshape(len(ix),8)
 endpoints=np.sort(np.column_stack((np.zeros(len(ix)),r,np.ones(len(ix)))),axis=1)
 q=(.5*(endpoints[:,:-1]+endpoints[:,1:]))[...,None]
 test=area[:,None,:,0]+q*(area[:,None,:,1]+q*area[:,None,:,2])
 one,two,three,four=np.moveaxis(test,-1,0)
 proper=(one*two<-1e-17)&(three*four<-1e-17)&(np.diff(endpoints,axis=1)>1.e-7)
 e,k=np.where(proper)
 return [{'edges':[int(ix[i]),int(jx[i])],
          'range':[round(float(endpoints[i,j]),6),round(float(endpoints[i,j+1]),6)]}for i,j in zip(e,k)]
def check(parts):
 sources=[];dest=[];edges=[];areas=[]
 idx=0
 for a,b in parts:
  assert a.shape==b.shape
  if np.linalg.norm(a[0]-a[-1])<1e-7 and np.linalg.norm(b[0]-b[-1])<1e-7:
   a=a[:-1];b=b[:-1]
  a=a.astype(np.float64);b=b.astype(np.float64)
  next_=np.roll(np.arange(len(a)),-1)
  sources.append(a);dest.append(b);edges.append(next_+idx)
  idx+=len(a)
  q=np.linspace(0,1,41)[:,None,None]
  positions=a+q*(b-a)
  area=.5*cross(positions,positions[:,next_]).sum(axis=1)
  relative=np.sign(area[0])*area/np.linspace(abs(area[0]),abs(area[-1]),41)
  areas.append(round(float(relative.min()),6))
 src=np.vstack(sources);dst=np.vstack(dest)
 crossings=intervals(src,dst,np.hstack(edges))
 dist=np.linalg.norm(dst-src,axis=1)
 return dict(vertices=len(src),crossings=len(crossings),details=crossings[:18],
   maximum_move=round(float(dist.max()),5),minimum_areas=areas)
def inspect():
 guard.budget(ROOT,10)
 report={name:check(data) for name,data in specimens()}
 for name,r in report.items():
  if r['crossings'] or min(r['minimum_areas'])<.88:
   print('Check',name,r['crossings'],r['details'][:1],r['minimum_areas'],flush=True)
 (ROOT/'work/contour-proof.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print('Path pairs',len(report),'crossing intervals',sum(p['crossings'] for p in report.values()),flush=True)
if __name__=='__main__':inspect()
