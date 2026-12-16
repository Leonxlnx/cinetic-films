"""Small independent check of the addressed word and the page that holds it."""
from leaf import *
import importlib, json
from geometer import Measure

def roundto(values,d=3):return [round(float(v),d) for v in values]
def details(lib,t,mode):
 a=translated();b=lib.greeting()
 imm,land,positions=lib.pivot(t,a,b)
 letters=parts(a,b)
 lo,hi=positions
 c=Measure()
 # Measure type alone. Heights are evaluated at the fold at each outline point.
 crest=[];margins=[]
 for j,s in enumerate((-1,1)):
  r=lib.Side(t,mode,s,positions[j],imm[j],land[j])
  pair=(letters[0][j*2],letters[1][j*2])
  r.print(c,pair)
  for i,m in enumerate(pair):
   vi=(1-r.q,r.q)[i]
   if hasattr(r,'spin'):
    if i!=int(t>=r.spin) or r.tilt(i)<.008:continue
   elif vi<.42:continue
   x,y,_,path0=outlines(m,3.)
   if r.q<=.00001 or r.q>=.99999:
    continue
   h,v=r.project(x,y,i)
   distance=s*(h-r.root)
   between=r.fold(v,r.grow if i else r.recede)
   delta=s*(between-h)*(1 if i else -1)
   crest.append(min(float(delta.min()),float(distance.min())))
   margins.extend([float(h.min()),float((W-h).min())])
 lib.printed(c,t,positions,a,b,mode)
 marks,faults=c.check()
 if len(marks)==3:
  left,right,center=[k.visible for k in marks]
  gaps=roundto((center[0]-left[2],right[0]-center[2]))
 else:gaps=[]
 return dict(at=t,count=len(marks),gaps=gaps,collisions=faults,
   clearance=round(min(crest),2) if crest else None,outer=round(min(margins),2) if margins else None)
def retain(lib,t):
 c=Measure()
 end=lib.live(c,t,NAVY,BLUE)
 if end is not None:original.formal_lift(c,t,end)
 marks,hits=c.check()
 return dict(at=t,count=len(marks),collisions=hits)
def contact(module,mode,name,step=1/8):
 lib=importlib.import_module(module)
 times=lambda a,b: [a+i*step for i in range(math.ceil((b-a)/step))]
 page=[details(lib,t,mode) for t in times(863,892)]
 tail=[retain(lib,t) for t in times(945,987)]
 closest=min((o['clearance'],o['at']) for o in page if o['clearance'] is not None)
 safe=min((o['outer'],o['at']) for o in page if o['outer'] is not None)
 collisions=[o for o in page+tail if o['collisions']]
 target=next(o for o in page if o['at']==884)
 result=dict(module=module,variant=mode,page=page,returning=tail,
    min_clearance=closest,min_outer_margin=safe,target=target,collisions=collisions)
 (HERE/(name+'-spacing.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(name,'outline tests',len(page)+len(tail),'collisions',len(collisions),collisions[:1],flush=True)
 print('Minimum inside',closest,'outer',safe,'gaps',target['gaps'],flush=True)
 return result
if __name__=='__main__':
 module,mode,name=sys.argv[1:4]
 contact(module,int(mode),name)

