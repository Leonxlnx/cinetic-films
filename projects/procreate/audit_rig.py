"""Windward | quantitative registration, exposure, ink bounds and mix preparation."""
import export
from reserve import *
from down import feather_paint
from design import sheet
def contactcheck():
 for f in (1119,1121,1123,1124,1125,1126,1127,1130,1133,1138,1141,1143,1145,1149,1153):
  _,_,face,look,jaw,*_=ensemble(LOOK,f)
  bill=face@rotate_around(26,-56,-jaw*.42)
  witness=feather_paint(None,f,bill)
  if not witness:continue
  x,y=witness['point']
  print('Perch',f,'%.2f %.2f gap %.2f'%(x,y,witness['gap']))
def motion():
 rows=[]
 for f in range(2163,2504):
  view=DETAIL if f<FIRST_WIDE else ID
  shutter=.24 if f<FIRST_WIDE else .28 if f<2396 else .23
  body=in_flight(f)
  scale=body.scale*view.s
  n,opening,span=exposure(f,view,shutter,1.)
  points=tips(body,view)
  visible=(points[:,0]>-37)&(points[:,1]>-37)&(points[:,0]<1957)&(points[:,1]<1117)
  if not visible.any():continue
  vel=np.linalg.norm(tips(in_flight(f+.35),view)-tips(in_flight(f-.35),view),axis=1)/.7
  top=vel[visible].max()
  rows.append([f,int(visible.sum()),top,n,max(top*opening/n,span*opening/shutter/n)])
  if f%75==0:assert_budget()
 data=np.asarray(rows)
 for a,b in [(2163,2229),(2229,2330),(2330,2396),(2396,2446),(2446,2504)]:
  q=data[(data[:,0]>=a)&(data[:,0]<b)]
  k=q[:,4].argmax()
  print('Tern shutter',a,b-1,'median/95/max pitch',np.quantile(q[:,4],[.5,.95,1]).round(2),
        'peak',q[k].round(2))
 np.savetxt(D/'review/primary-spacing.csv',data,delimiter=',',header='frame,landmarks,speed,samples,spacing',fmt='%.4f',comments='')
def stillmark():
 f=Frame(1920);handoff(f,LOCK)
 rgb=f.pix[:,:,0:3].astype('int16')
 diff=np.max(np.abs(rgb-rgb[0,0]),axis=-1)
 for cut in (3,25,48,90):
  y,x=np.nonzero(diff>=cut)
  center=((x.min()+x.max()+1)*.5,(y.min()+y.max()+1)*.5)
  print('Visible',cut,'range',x.min(),x.max(),y.min(),y.max(),'center',center)
 f.save('stills/mark.jpg')
def run():
 print('Signature',export.snapshot(),len(export.PLATES),'active drawing layers',flush=True)
 contactcheck()
 motion()
 stillmark()
 sheet('tenders',[1089,1118,1125,1132,1145,1158,1234,1285,1518,1525,1532,1543],464,4,[1132,1234,1525])
 if '--mix' in sys.argv:
  import mix
  mix.prepare()
if __name__=='__main__':run()
