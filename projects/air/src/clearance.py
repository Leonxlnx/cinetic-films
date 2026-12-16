"""Small independent projection check on the three animated silhouettes."""
from common import *
from rig import rotmat
from scipy.spatial import cKDTree
import film,scales,release,open_air
N=192
@lru_cache(1)
def contours():
 out=[]
 for upper,d in [(0.,scales.hind_contour),(1.,scales.fore_contour)]:
  m=sk.PathMeasure(path(d),True,1.)
  points=np.array([[p.x(),p.y()] for p in (m.getPosTan(k*m.getLength()/N)[0] for k in range(N))])
  for side in (-1.,1.):
   out.append(np.column_stack((points[:,0]/1000.,(.802 if upper else .135)-points[:,1]/1000.,np.full(N,upper),np.full(N,side))))
 return np.vstack(out).T
def shape(m,ratio):
 t,u,upper,lr=contours()
 yaw=(.009+.021*m.drive)*(upper-.86)
 px=np.cos(yaw)*t-np.sin(yaw)*u
 py=np.sin(yaw)*t+np.cos(yaw)*u
 angle=radians(m.angle)+lr*.018+m.lag*(u*.77-t*.74-.14*(1.-upper))
 f=np.clip(t/.44,0.,1.)
 bend=np.sin(t*3.14)*(.055+m.drive*.058)+.039*u*t+.0045*np.sin(29.*np.arctan2(u,t+.095)+3.6*t)*f*f*(3.-2.*f)
 z=bend-.015*(1.-upper)
 x=(px-.023)*np.cos(angle)-z*np.sin(angle)
 h=(px-.023)*np.sin(angle)+z*np.cos(angle)
 p=rotmat(m.yaw,m.pitch,m.roll)@np.array([lr*(x+.021),py,h])*m.span*.5
 p+=V(m.x-.5,(.5-m.y)/ratio,m.depth)[:,None]
 perspective=(1.-p[2]*.294)
 return np.column_stack((.5+p[0]/perspective,.5-p[1]*ratio/perspective))
def run():
 groups=[('lift',[(f,[open_air.opening(f)[1]]) for f in range(53,124)],1./.65),
  ('film',[(f+1800,film.models(f)) for f in range(75,375)],16./9),
  ('end',[(f,list(release.beat(f))) for f in range(2368,2515)],1./.65)]
 rows=[];summary=[]
 for name,motion,ratio in groups:
  for f,group in motion:
   for j,m in enumerate(group):
    pts=shape(m,ratio)
    x,y=pts.T
    edge=round(min(x.min(),1.-x.max(),y.min()/ratio,(1.-y.max())/ratio)*1920,2)
    pixels=pts*np.array([1920,1920/ratio])
    if not j:
     blue=(x.min(),x.max())
     index=cKDTree(pixels)
    gap=(x.min()-blue[1] if j==1 else blue[0]-x.max()) if j else None
    distance=round(float(index.query(pixels,k=1)[0].min()),2) if j else None
    rows.append((name,f,j,float(edge),round(float(gap*1920),2) if gap is not None else None,distance))
 for name,_,_ in groups:
  for index in range(3):
   relevant=[r for r in rows if r[0]==name and r[2]==index]
   if not relevant:continue
   last=max([r[1] for r in relevant if r[3]<=0.],default=0)
   covered=[r for r in relevant if r[1]>last+5]
   edge=min(covered,key=lambda r:r[3])
   gap=min(relevant,key=lambda r:r[4]) if index else None
   near=min(relevant,key=lambda r:r[5]) if index else None
   check=dict(stage=name,layer=['Azure','Amber','Pearl'][index],last_partial_frame=last or None,
              margin_after_entry_plus_five=dict(frame=edge[1],px=edge[3]),
              nearest_wing_to_blue=dict(frame=near[1],px=near[5]) if index else None,
              min_horizontal_gap_to_blue=dict(frame=gap[1],px=gap[4]) if index else None)
   summary.append(check)
   print(check)
 details=f'Geometry estimate in the artwork texture normalized to 1920 px wide, before perspective on the device. Samples {N} silhouette points per wing. An overlap on the horizontal axis may indicate vertical separation. Excludes antennae, body, shadow and the deliberately cropped close-up of Detail.'
 (proof/'projected-coverage.json').write_text(json.dumps(dict(method=details,width=1920,columns=['stage','frame','layer','edge_px','x_gap_px','nearest_px'],rows=rows)),encoding='utf-8')
 (proof/'wing-clearances.json').write_text(json.dumps(dict(method=details,summary=summary),indent=2),encoding='utf-8')
if __name__=='__main__':run()
