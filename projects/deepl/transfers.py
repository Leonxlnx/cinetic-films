"""Detect registration mismatches at setup changes, using the vector art only.
Integrate signed areas and first and second moments of the original quadratics.
The proof is color-blind. It measures silhouettes as drawn, counting overprints.
"""
from geometer import *
from fontTools.pens.momentsPen import MomentsPen
def clocks():
 cuts={n for n,shot in SECTIONS}
 modules=['front','tongue','preferences','overture','registers','agreement','alternatives','gift','callback','decision','permutation']
 for module in modules:
  source=(ROOT/(module+'.py')).read_text(encoding='utf-8-sig')
  cuts.update(float(t) for t in re.findall(r'(?<!\w)t\s*(?:==|>=|>|<|<=)\s*([0-9]+(?:\.[0-9]+)?)',source))
  cuts.update(float(t) for t in re.findall(r'([0-9]+(?:\.[0-9]+)?)\s*(?:<=|<|>|>=)\s*t(?!\w)',source))
 cuts.update((HOLD,1744,1788))
 return sorted(set(x for x in cuts if 0<x<DURATION))
def integrate(m):
 s=MomentsPen()
 for v,points in m.form:
  seq=[(p.x(),p.y()) for p in points]
  if v==sk.Path.kMove_Verb:s.moveTo(seq[0])
  if v==sk.Path.kLine_Verb:s.lineTo(seq[1])
  if v==sk.Path.kQuad_Verb:s.qCurveTo(*seq[1:])
  if v==sk.Path.kConic_Verb:s.lineTo(seq[-1])
  if v==sk.Path.kCubic_Verb:s.curveTo(*seq[1:])
  if v==sk.Path.kClose_Verb:s.closePath()
 return m.alpha*(1 if s.area>=0 else -1)*np.array([s.area,s.momentX,s.momentY,s.momentXX,s.momentYY,s.momentXY],float)
def image_mass(t):
 marks,_=check(t)
 if not marks:return np.zeros(13)
 A,x,y,w,h,xy=np.sum([integrate(m) for m in marks],axis=0)
 x=x/A;y=y/A
 w=math.sqrt(max(0,w/A-x*x));h=math.sqrt(max(0,h/A-y*y))
 xy=(xy/A-x*y)/max(w,1)
 B=[m.visible for m in marks if m.visible[2]>m.visible[0]+.5]
 x1=min(b[0] for b in B);x2=max(b[2] for b in B)
 y1=min(b[1] for b in B);y2=max(b[3] for b in B)
 return np.array([A,x,y,w,h,xy,x1,y1,x2,y2])
def tests(dt=1e-4):
 errors={}
 print('Knot tests',len(clocks()),'Differential of integrated vector shape.')
 print('               area, centroid,    standard deviation, covariance, outer bounds')
 for i,cut in enumerate(clocks()):
  if not i%70:guard.budget(ROOT,10)
  a=image_mass(cut-dt)
  b=image_mass(cut+dt)
  delta=b-a
  delta[0]=100*(b[0]-a[0])/a[0]
  if np.max(abs(delta))>.08:
   print('%8g'%cut,'%5s'%('cut' if cut in HARD_CUTS else ''),*(('%+.2f'%v).rjust(6) for v in delta))
   errors[cut]=delta.tolist()
 write('transfers',errors)
if __name__=='__main__':tests()
