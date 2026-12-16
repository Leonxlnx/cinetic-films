from pathlib import Path
import sys,json,collections
sys.path.insert(0,"projects")
import guard
guard.gentle()
import cv2,numpy as np
cv2.setNumThreads(1)
def check(path):
 info=json.loads(path.read_text())
 name=path.parent.name
 movie=path.parents[2]/info['file']
 shots=collections.defaultdict(list)
 extra=info["inspect"]
 for point,where in extra["local_flashes_xy"].items():
  frame=int(point)
  for t in range(frame-2,frame+3):
   shots[t].append((frame,*where))
 for first,last in extra['near_solid_runs']:
  for t in range(first-2,first+3):shots[t].append((first,.5,.5))
 if not shots:return
 count=0
 table={}
 v=cv2.VideoCapture(str(movie),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
 for q in sorted(shots):
  if q>=info['frames'] or q<0:continue
  if count>q or q-count>80:
   v.set(cv2.CAP_PROP_POS_FRAMES,q)
  else:
   for _ in range(q-count):v.grab()
  ok,frame=v.read()
  if not ok: raise OSError
  count=q+1
  for index,fx,fy in shots[q]:
   if index not in table: table[index]=np.full((189,1050,3),23,np.uint8)
   row=table[index]
   x,y=round(fx*frame.shape[1]),round(fy*frame.shape[0])
   if q==index:
    w=cv2.resize(frame,(288,162),interpolation=cv2.INTER_AREA)
    cv2.circle(w,(round(fx*288),round(fy*162)),10,(50,255,255),1,16); row[1:163,:288]=w
    cv2.putText(row,name+' '+str(q),(4,181),0,.49,(242,235,219),1,16)
   x0,y0=np.clip(x-75,0,frame.shape[1]-150),np.clip(y-75,0,frame.shape[0]-150)
   lx=292+151*(q-index+2)
   row[1:151,lx:lx+150]=frame[y0:y0+150,x0:x0+150]
   cv2.putText(row,'f '+str(q),(lx+9,173),0,.45,(0,220,255) if q==index else (190,195,191),1,16)
 v.release()
 im=np.vstack([table[k] for k in sorted(table)])
 out=Path('work')/('flags-'+name+'.jpg')
 cv2.imwrite(str(out),im,[1,95]);print(out,len(table),flush=True)
if __name__=='__main__':
 for path in Path('work/conform/').glob('*/*/Review/*/report.json'):
  receipt=path.parents[3]/'accepted.json'
  if receipt.exists() and path.parents[2].name!=json.loads(receipt.read_bytes())['proof']:continue
  if len(sys.argv)==1 or path.parent.name in sys.argv[1:]:check(path)
