"""Non-raster layout checks. No Surface, GPU, pixel data or sequential artwork.
Track coordinates of printed outlines and test whether any two letters collide.
"""
from assembly import *
from dataclasses import dataclass
import argparse,collections,json

def matrix(t):return sk.Matrix.MakeAll(*t)
I=matrix([1,0,0,0,1,0,0,0,1])
INTER=sk.PathOp.kIntersect_PathOp
DIFF=sk.PathOp.kDifference_PathOp
def mapped(m,p):
 d=sk.Path();p.transform(m,d);return d
def bounds(p):
 b=p.computeTightBounds();return (b.left(),b.top(),b.right(),b.bottom())
def overlap(a,b):
 x1=max(a[0],b[0]);y1=max(a[1],b[1])
 x2=min(a[2],b[2]);y2=min(a[3],b[3])
 return max(0.,x2-x1),max(0.,y2-y1)
def area(p):
 l,t,r,b=bounds(p);return (r-l)*(b-t)
def path_id():
 f=sys._getframe(2)
 trace=[];glyph=None
 for _ in range(13):
  if f is None:break
  k=f.f_code.co_name
  if k=='draw' and isinstance(f.f_locals.get('self'),Mark):glyph=f.f_locals['self'].path.getGenerationID()
  if k not in ('draw','frame','fit','accent','grow','bridge','local','pass_letter'):
   trace.append(k+':'+str(f.f_lineno))
  if k=='frame' or len(trace)==2:break
  f=f.f_back
 return '/'.join(trace),glyph
@dataclass
class Entry:
 ident:tuple
 raw:sk.Path
 bound:tuple
 mask:sk.Path
 alpha:float
 code:str
 label:str=''
 @cached_property
 def form(self):
  if self.mask is None:return self.raw
  return sk.Op(self.raw,self.mask,INTER)
 @cached_property
 def visible(self):
  if self.mask is None:return self.bound
  return bounds(self.form)
 def significant(self):
  l,t,r,b=self.bound
  return (r-l)*(b-t)*self.alpha>24 and self.alpha>.08
class Measure:
 def __init__(self):
  self.m=I;self.mask=None;self.stack=[]
  self.ops=[];self.index=collections.Counter()
  self.cleared=[];self.opaque=0
 def save(self):self.stack.append((self.m,self.mask))
 def restore(self):self.m,self.mask=self.stack.pop()
 def concat(self,m):self.m=sk.Matrix.Concat(self.m,m)
 def translate(self,x,y):self.concat(matrix((1,0,x,0,1,y,0,0,1)))
 def scale(self,x,y):self.concat(matrix((x,0,0,0,y,0,0,0,1)))
 def rotate(self,a):
  a*=pi/180;self.concat(matrix((cos(a),-sin(a),0,sin(a),cos(a),0,0,0,1)))
 def skew(self,x,y):self.concat(matrix((1,x,0,y,1,0,0,0,1)))
 def clipPath(self,p,*args,**kw):
  w=mapped(self.m,p)
  self.mask=sk.Op(w,self.mask,INTER) if self.mask is not None else w
 def clipRect(self,r,*args,**kw):self.clipPath(sk.Path().addRect(r))
 def clipRRect(self,r,*args,**kw):self.clipPath(sk.Path().addRRect(r))
 def drawLine(self,*args,**kw):pass
 def drawRect(self,*args,**kw):pass
 def drawRoundRect(self,*args,**kw):pass
 def drawCircle(self,*args,**kw):pass
 def drawPaint(self,paint):
  if paint.getAlphaf()<.998:return
  if self.mask is None:self.ops.clear();return
  # The most frequent case is an opaque negative printed over the opening line.
  for op in self.ops:
   op.raw=sk.Op(op.raw,self.mask,DIFF)
   op.bound=bounds(op.raw)
  self.opaque+=1
 def drawPath(self,p,paint):
  if not p.countPoints() or paint.getAlphaf()<.035 or paint.getStyle()!=sk.Paint.kFill_Style:return
  if paint.getMaskFilter():return
  key,glyph=path_id()
  if p.countPoints()<8 and not glyph:return
  w=mapped(self.m,p)
  b=bounds(w)
  if b[2]-b[0]<.16 or b[3]-b[1]<.16:return
  self.index[key]+=1
  ident=(key,glyph or self.index[key])
  color='shader' if paint.getShader() else format(int(paint.getColor()),'08x')
  self.ops.append(Entry(ident,w,b,self.mask,paint.getAlphaf(),color))
 def check(self):
  assert len(self.stack)==0 and self.m.get9()==I.get9(),self.stack
  marks=[o for o in self.ops if o.significant()]
  risks=[]
  for i,a in enumerate(marks):
   for j in range(i):
    b=marks[j]
    # Compare visible vector intersections only. Bounds alone over-report
    # collisions between natural kern pairs and oblique edges.
    if a.ident[0].startswith('print_turn') and b.ident[0].startswith('print_turn'):
     # Two layers of the same exposed ink have an intentionally coincident
     # front edge. Degenerate overlaps of their many near-collinear segments
     # are uninformative. Separate words are still checked by their boxes.
     if abs(a.bound[0]-b.bound[0])<13:continue
    dx,dy=overlap(a.bound,b.bound)
    if dx<=.38 or dy<=.38:continue
    try:
     p=sk.Op(a.form,b.form,INTER)
     if p.isEmpty():continue
     l,y,r,d=bounds(p)
     strength=min(a.alpha,b.alpha)
     if min(r-l,d-y)<.52:continue
     if (r-l)*(d-y)*strength<18:continue
     if a.ident[0].startswith('flying_n') and b.ident[0].startswith('flying_n'):continue
     risks.append(dict(pos=[round((l+r)*.5),round((y+d)*.5)],w=round(r-l,2),h=round(d-y,2),
         above=a.ident[0],below=b.ident[0],a=round(a.alpha,2),b=round(b.alpha,2),
         col=a.code+' '+b.code))
    except RuntimeError as err:risks.append(dict(error=str(err),above=a.ident[0],below=b.ident[0],w=0,h=0))
  return marks,risks

def check(t):
 c=Measure()
 frame(c,t)
 return c.check()
def groups(items,gap):
 runs=[]
 for t in items:
  if not runs or runs[-1][-1]+gap<t:runs.append([t])
  else:runs[-1].append(t)
 return [('%.1f'%r[0] if r[0]==r[-1] else ('%.1f..%.1f'%(r[0],r[-1]))) for r in runs]
def write(name,obj):
 (ROOT/'work'/('geometry-'+name+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
def inspect(start,end,step,outfile):
 dates=np.arange(start,end,step)
 faults=collections.defaultdict(list);fringes=collections.defaultdict(list);cuts=[]
 stats={};last={};vel=[]
 for i,t0 in enumerate(dates):
  t=round(float(t0),4)
  if not i%380:guard.budget(ROOT,10)
  marks,risks=check(t)
  for event in risks:
   faults[event['above']+' × '+event['below']].append((t,event))
  active={}
  for k,o in enumerate(marks):
   l,a,r,b=o.visible
   if min(r-l,b-a)<.7:continue
   if l<72 or r>1848 or a<46 or b>1034:
    fringes[o.ident[0]].append((t,[round(v,1) for v in o.visible]))
   if o.mask is not None:continue
   active[o.ident]=o
   if o.ident in last:
    prior=last[o.ident]
    delta=np.abs(np.asarray(o.bound)-np.asarray(prior.bound))/step
    distance=float(delta.max())
    vel.append((distance,t,o.ident[0]))
  last=active
  if marks:
   boxes=[o.visible for o in marks if o.visible[2]>o.visible[0]+1]
   if boxes:
    l=min(p[0] for p in boxes);r=max(p[2] for p in boxes)
    a=min(p[1] for p in boxes);b=max(p[3] for p in boxes)
    stats[t]=[round(v,1) for v in [l,a,r,b]]+[len(marks),len(risks)]
   else:cuts.append(t)
  else:cuts.append(t)
 for title,items in faults.items():
  largest=max(items,key=lambda ab:ab[1]['w']*ab[1]['h'])
  print(title,' '.join(groups([i[0] for i in items],step+.1)),len(items),largest,flush=True)
 for title,items in fringes.items():
  print('margin',title,' '.join(groups([i[0] for i in items],step+.1)),len(items),items[len(items)//2])
 print('small or empty',cuts)
 legs={}
 for d,t,label in sorted(vel,reverse=True):
  if label not in legs:legs[label]=(round(d,1),t)
 print('speeds',list(legs.items())[:12])
 write(outfile,dict(stats=stats,collisions=faults,fringe=fringes,speeds=legs,empty=cuts))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--start',type=float,default=0);p.add_argument('--end',type=float,default=2601)
 p.add_argument('--step',type=float,default=2);p.add_argument('--out',default='first')
 args=p.parse_args()
 inspect(args.start,args.end,args.step,args.out)

