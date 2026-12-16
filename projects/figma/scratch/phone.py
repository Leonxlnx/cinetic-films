"""Track a saturated yellow silhouette, independent of silver and graphite."""
from pathlib import Path
import sys,csv
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
D=S/'return-proof'
cap=cv.VideoCapture(str(D/'phone.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
cv.setNumThreads(1)
target={'A':[],'C':[]}
for j in range(120):
    guard.budget(ROOT)
    ok,im=cap.read()
    assert ok
    if j<28:continue
    for side,code in enumerate(['A','C']):
        a=im[:,360*side:360*(side+1)]
        mask=cv.inRange(a,(0,109,91),(182,255,255))
        mask[cv.subtract(a[:,:,1],a[:,:,0])<61]=0
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((7,7),np.uint8))
        _,_,stats,centers=cv.connectedComponentsWithStats(mask)
        k=1+int(np.argmax(stats[1:,4]))
        x,y,w,h,n=stats[k]
        row=[j+1967,*map(lambda v:round(float(v),1),centers[k]),int(w),int(h),round(float(w/h),3)]
        target[code].append(row)
cap.release()
for code,records in target.items():
    with (D/(code+'-path.csv')).open('w',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(('frame','center x (360px)','center y (202px)','width','height','aspect'))
        out.writerows(records)
    print(code,[row for row in records if row[0] in [2014,2030,2035,2036,2037,2042,2056]])
