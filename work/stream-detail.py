"""Show the most difficult encoded regions at 1:1, above and below their originals."""
import cv2,numpy as np,sys,json,hashlib
from pathlib import Path
sys.path.insert(0,"projects")
import guard;guard.gentle()
cv2.setNumThreads(1)
root=Path(__file__).parent
slug=sys.argv[1]
compact=sys.argv[2].startswith('q')
budget=sys.argv[2] if compact else int(sys.argv[2])
ready,=root.glob(('compact' if compact else 'mobile-renders')+f'/{slug}-*-{budget}/ready.json')
data=json.loads(ready.read_bytes())
mean=data['stats']['mean']
def video(p):return cv2.VideoCapture(str(p),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1])
native=Path(sys.argv[3]) if len(sys.argv)>3 else Path("projects")/slug/'final.mp4'
paths=[native,Path(data['file'])]
if compact:
    matches=[]
    for parent in [root/'public-films',*(root/'mobile-masters'/('v'+str(vol)) for vol in [5,4,2])]:
        test=parent/data['file']
        if test.is_file():
            with test.open('rb') as f:
                if hashlib.file_digest(f,'sha256').hexdigest()==data['source']:matches.append(test)
    assert matches,(data['file'],data['source'])
    source=matches[0]
    paths=[source,ready.parent/data['file']]
for path,key in zip(paths,['source','sha']):
    with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==data[key]
players=[video(path) for path in paths]
tile=np.zeros((3*197,930,3),np.uint8)
frames=[]
for idx,val in data['stats']['check_frames']:
    if frames and min(abs(f-idx) for f,v in frames)<19:continue
    frames.append((idx,val))
for idx in (600,1290,1984):
    if len(frames)>=3:break
    frames.append((idx,-1))
for k,(idx,val) in enumerate(frames[:3]):
    rgb=[]
    for p in players:
        p.set(cv2.CAP_PROP_POS_FRAMES,idx)
        ok,a=p.read()
        assert ok and round(p.get(cv2.CAP_PROP_POS_FRAMES))==idx+1
        rgb.append(a)
    err=cv2.cvtColor(cv2.absdiff(*rgb),cv2.COLOR_BGR2GRAY)
    window=cv2.boxFilter(err,cv2.CV_32F,(272,158),normalize=True,borderType=cv2.BORDER_CONSTANT)
    y,x=np.unravel_index(window.argmax(),window.shape)
    x0=max(0,min(1600,x-160));y0=max(0,min(900,y-90))
    band=197*k
    X,Y=int(x0*280/1920),int(y0*158/1080)
    frame=cv2.resize(rgb[0],(280,158),interpolation=cv2.INTER_AREA)
    cv2.rectangle(frame,(X,Y),(X+46,Y+26),(70,210,255),1)
    tile[band:band+158,:280]=frame
    for i,im in enumerate(rgb):
        pos=285+i*323
        tile[band:band+180,pos:pos+320]=im[y0:y0+180,x0:x0+320]
        cv2.putText(tile,['MASTER','WEB'][i],(pos+1,band+193),0,.41,(217,217,217),1,cv2.LINE_AA)
    v=f'{val:.1f}' if val>0 else 'ref'
    cv2.putText(tile,f'{slug}  f{idx}   {v}   {window[y,x]:.1f}/255',(3,band+176),0,.48,(225,225,225),1,cv2.LINE_AA)
cv2.imwrite(str(ready.parent/'comparison.png'),tile)
for p in players:p.release()
print(ready.parent/'comparison.png',mean)
