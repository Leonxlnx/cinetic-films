"""Trace separated letters and review native cues after the 4:2:0 transform.

The optical spacing check uses contours on the decoded picture. A connected
color pair is treated as one glyph. A count other than six is ambiguous so
an inspector can check the corresponding still. Distances are center-to-center
distances of lit pixels, with an intentionally conservative brightness cutoff.
Run tests/recovery.py separately if only the receipt check is needed.
"""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
import retina,recovery,anchors,gate,tracking,pitch
from scipy.spatial import cKDTree

FRONT=99
CHECKS=(0,4,8,12,25,47,54,76,82,92)
INSPECT=(137,144,148,153,158,163,168,173,
         459,730,942,1179,1265,1271,1277,1409,
         1463,1465,1466,1467,1468,1469,1470,1472,
         1769,1771,1774,1776,1781,1789,1793,1797,
         1799,1800,1802,1804,1806,1808,1810,1813,
         1893,1989,2043,2092,2224,2314,2324,2327,
         2329,2332,2335,2338,2341,2345,2531,2728)
def contour_distances(pic):
    ink=np.uint8(np.maximum(pic[:,:,1],pic[:,:,2])>98)
    outlines=cv.findContours(ink,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)[0]
    outlines=sorted([p.reshape(-1,2) for p in outlines if cv.contourArea(p)>.001*ink.size],key=lambda p:p[:,0].min())
    if len(outlines)!=6:
        return dict(count=len(outlines))
    gaps=[]
    for a,b in zip(outlines,outlines[1:]):
        x_lim=a[:,0].max()
        a=a[a[:,0]>=b[:,0].min()-.02*pic.shape[1]]
        b=b[b[:,0]<=x_lim+.02*pic.shape[1]]
        if not len(a) or not len(b):gaps.append(None);continue
        d=cKDTree(a).query(b,workers=1)[0].min()
        gaps.append(round(float(d),3))
    return dict(count=len(outlines),gaps=gaps)
def evaluate(path):
    rows=[];stills={}
    for f,pic in retina.frames(path,0,FRONT,native=True):
        b=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
        if f in CHECKS:stills[f]=b
        small=cv.resize(pic,(360,203),interpolation=cv.INTER_AREA)
        rows.append(dict(frame=f,decoded=contour_distances(pic),pocket=contour_distances(b),
                         narrow=contour_distances(small)))
    return rows,stills
def summary(rows,key):
    failures=[r['frame'] for r in rows if r[key]['count']!=6]
    groups={}
    for i,k in enumerate(('ye','el','ll','lo','ow')):
        measured=[(r[key]['gaps'][i],r['frame']) for r in rows if r[key]['count']==6 and r[key]['gaps'][i] is not None]
        if measured:groups[k]=min(measured)
    return dict(minimum=groups,inspect=failures)
def proof(stage,folder):
    path=folder/'first.mp4'
    pipe=encode(path,**AVC)
    try:
        for i,f in enumerate((*range(FRONT),*INSPECT,*range(*pitch.RETURN))):
            if not i%12:guard.budget(folder,10)
            pipe.stdin.write(stage.frame(f))
    finally:
        pipe.stdin.close()
        if pipe.wait():raise OSError('Native proof failed')
    master.check(path,FRONT+len(INSPECT)+len(range(*pitch.RETURN)))
    return path
def review(folder):
    folder.mkdir(exist_ok=True,parents=True)
    master.checked_audio(C/'master')
    files=dict(recovery=recovery.replay(),maps=recovery.review(),inputs=source_recipe())
    print('Receipts',files['recovery'],files['maps'],flush=True)
    anchors.examine();gate.examine()
    tracking.replace(source('scan.frag'),'initial')
    stage=Native()
    plan={}
    for i in master.PANELS:
        l,r=master.bounds(i)
        plan[i]=sum(exposure(f)[0] for f in range(l,r))
    files['taps']=plan
    print('New camera',plan,'total',sum(plan.values()),flush=True)
    path=proof(stage,folder)
    boards=[]
    for label,file in (('review',C/'preview.mp4'),('native',path)):
        if not file.exists():continue
        rows,pics=evaluate(file)
        boards.append(pics)
        groups={key:summary(rows,key) for key in ('decoded','pocket','narrow')}
        files[label]=dict(rows=rows,summary=groups)
        print(label,groups,flush=True)
    board(F/'fit-start.png',[p[f] for f in CHECKS for p in boards],len(boards))
    shots={}
    for i,pic in retina.frames(path,FRONT,FRONT+len(INSPECT),native=True):
        f=INSPECT[i-FRONT]
        shots[f]=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
        if f in (1467,1799,2332):cv.imwrite(str(folder/f'{f}.png'),pic)
    for i,key in enumerate(('shutter','map','prompt','red','green','fill','close')):
        group=INSPECT[8*i:8*(i+1)]
        board(F/f'fit-{key}.png',[shots[f] for f in group],2)
    files['pitch']=pitch.compare(path,C/'master',fit=True)
    master.write(folder/'fit.json',files)
if __name__=='__main__':
    start=time.monotonic()
    review(C/'fit')
    print('Check completed in',round(time.monotonic()-start,2),'seconds',flush=True)

