"""Independent limits either side of selected continuous artwork transitions.

Each test uses the same instant to both sides of a branch. No sequence of
output frames is stored. Full passes belong on the shared workstation queue.
"""
from film import *
import json

CONTINUOUS=(220,232,651,733,1110,1192,1222,1225,1270,1366,1380,1572,
            1876,2004,2223,2235,2298,2400,2446,2545,2584)

def compare(f,detail=False):
    assert f in CONTINUOUS
    def limit(sign):
        s,c=dest(W,H,0x999999)
        compose(c,f+1e-7*sign,MAIN)
        return s.makeImageSnapshot().toarray()
    a=limit(-1)
    b=limit(1)
    d=cv2.absdiff(a,b)
    peak=cv2.max(cv2.max(d[:,:,0],d[:,:,1]),d[:,:,2])
    _,m,_,p=cv2.minMaxLoc(peak)
    n=int(cv2.countNonZero(peak))
    affected=cv2.compare(peak,9,cv2.CMP_GT)
    result=dict(position=f,changed=n,above9=cv2.countNonZero(affected),
                largest=m,at=p,average=round(cv2.mean(peak)[0],6))
    if detail and n:
        groups,_=cv2.findContours(cv2.dilate(affected,np.ones((25,25),np.uint8)),
                                 cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        result['areas']=sorted((cv2.boundingRect(v)for v in groups),key=lambda p:-p[2]*p[3])[:8]
        x,y=p
        x=min(W-332,max(0,x-166));y=min(H-278,max(0,y-139))
        cut=lambda x1:x1[y:y+278,x:x+332]
        display=cv2.cvtColor(cut(peak),cv2.COLOR_GRAY2BGRA)
        display[:,:,:3]=cv2.convertScaleAbs(display[:,:,:3],alpha=1.5)
        cv2.imwrite(str(D/f'proof/change-{f}.png'),np.hstack((cut(a),cut(b),display)))
    return result
def report():
    data=[]
    for f in CONTINUOUS:
        check()
        data.append(compare(f))
    (D/'proof/changes.json').write_text(json.dumps(data,indent=2)+'\n','utf8')
    return data
if __name__=='__main__':
    if len(sys.argv)>1:print(compare(int(sys.argv[1]),True))
    else:
        for record in report():print(record)
