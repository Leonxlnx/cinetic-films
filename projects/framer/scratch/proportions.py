"""Track the full .49-frame swept rectangles in absolute screen pixels."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wrap import *
from spacing import screen
import itertools,json
pairs=list(itertools.combinations(range(7),2))
def geometry(t):
    x,y,z,p=proof_time(t)
    w=spine_size(p)
    frame_origin=np.array([960.,540.])-z*np.array([x+(w-1920.)*.5,y])
    boxes=screen(p,w,rectangles(p))*z+np.tile(frame_origin,2)
    return boxes
def test(where=None):
    rows=[]
    for f in range(2220,2354):
        subs=np.array([geometry((f+u)/60.) for u in np.linspace(-.245,.245,21)])
        data=np.hstack((subs[:,:,:2].min(axis=0),subs[:,:,2:].max(axis=0)))
        gaps=[]
        for i,j in pairs:
            (x,y,r,b),(x1,y1,r1,b1)=data[i],data[j]
            gaps.append((round(max(x-r1,y-b1,x1-r,y1-b),2),[i,j]))
        gap,pair=min(gaps)
        rows.append((f,float(gap),pair,round(float(data[6,2]-data[6,0]),2),round(float(data[6,3]-data[6,1]),2)))
    print('worst',min(rows,key=lambda a:a[1]),'portrait photo',min(rows,key=lambda a:a[3]),'landscape photo',min(rows,key=lambda a:a[4]))
    for row in rows:
        if row[1]<4:print(row)
    if where:(Path(where)/'swept.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':test(sys.argv[1] if len(sys.argv)>1 else None)
