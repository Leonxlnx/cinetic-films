"""Independent optical QA for projection. The baseline uses the native device shader at each point."""
from ink import *
import merge,hinge,surface,illumination,exposure
import cv2
cv2.setNumThreads(1)
ORIGINAL=merge.turn,hinge.plane
def select(active):
 merge.turn,hinge.plane=(surface.turn,surface.plane) if active else ORIGINAL
def snapshot(f,width=960):
 select(True)
 a=Desk(width)
 try:exposure.reply.scene(a,float(f))
 finally:select(False)
 return a.image()
def proof_one(f):
 guard.budget(proj,10)
 start=time.perf_counter()
 img=snapshot(f)
 view=exposure.memory(img)
 cv2.imwrite(str(proof/f'surface-{f}.png'),view)
 print('single',f,'seconds',round(time.perf_counter()-start,3),'mean',view.mean(axis=(0,1)))
def comparison(frames):
 guard.budget(proj,10)
 rows=[]
 for f in frames:
  illumination.ACTIVE=False
  select(False)
  start=time.perf_counter()
  baseline=exposure.still(f)
  b1=time.perf_counter()
  illumination.ACTIVE=True
  select(True)
  rebuilt=exposure.still(f)
  b2=time.perf_counter()
  best=exposure.still(f)
  b3=time.perf_counter()
  select(False)
  assert np.array_equal(rebuilt,best)
  diff=cv2.absdiff(baseline,rebuilt)
  changes=diff[:,:,:3].max(axis=2)
  y,x=np.unravel_index(changes.argmax(),changes.shape)
  row=dict(frame=f,exposure=round((b1-start)*1.e3),replacement=round((b2-b1)*1.e3),repeated=round((b3-b2)*1.e3),
    max_delta=int(changes.max()),pixel=[int(x),int(y)],mean=round(float(diff[:,:,:3].mean()),3),over12=int((changes>12).sum()))
  rows.append(row)
  print(row,flush=True)
  if changes.max()>8:
   l=max(0,min(W-411,x-206));t=max(0,min(H-231,y-116))
   board=np.concatenate([q[t:t+231,l:l+411,:3] for q in (baseline,rebuilt,diff)],axis=1)
   cv2.imwrite(str(proof/f'surface-delta-{f}.png'),board)
  guard.budget(proj,10)
 (proof/'surface-deltas.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
if __name__=='__main__':
 guard.budget(proj,10)
 if len(sys.argv)>1:proof_one(int(sys.argv[1]))
 else:comparison([684,688,695,702,707,711,716,720,2090,2094,2101,2109])
