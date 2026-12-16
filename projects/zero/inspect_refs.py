"""Private, local interface study from first-party changelog files."""
from pathlib import Path
import sys
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
for n in (3,12,14):
    guard.budget(Z,10)
    r=Z/'refs'
    v=cv.VideoCapture(str(r/f'changelog-{n}.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    N=int(v.get(cv.CAP_PROP_FRAME_COUNT))
    if not N:continue
    print(n,N,v.get(cv.CAP_PROP_FPS),flush=True)
    rows=[]
    for i in np.linspace(0,N-2,12).astype(int):
        v.set(cv.CAP_PROP_POS_FRAMES,int(i))
        ok,fr=v.read()
        if not ok:continue
        h,w=fr.shape[:2]
        fr=cv.resize(fr,(528,round(h*528/w)),interpolation=cv.INTER_AREA)
        cv.putText(fr,str(i),(6,fr.shape[0]-8),cv.FONT_HERSHEY_DUPLEX,.45,(7,72,200),1,cv.LINE_AA)
        rows.append(fr)
    columns=[np.concatenate(rows[k:k+3],axis=1) for k in range(0,len(rows)-2,3)]
    cv.imwrite(str(r/f'board-{n}.jpg'),np.concatenate(columns))
    v.release()

from garden import proofs
proofs('a',1440,2)
