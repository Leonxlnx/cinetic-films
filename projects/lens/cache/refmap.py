from pathlib import Path
import os
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import cv2 as cv,numpy as np
cv.setNumThreads(1)
src=sorted(Path(os.environ["CINETIC_REFERENCE_DIR"]).glob('*.mp4'))
src.append(D.parents[1]/'delivery/Codex-Persistent-1080p.mp4')
# Only trimmed scale and edit maps for the private study. No pixels in production.
cuts={11:[8.8,22.4],22:[1.9,8.7],23:[17.,22.9],24:[9.25,12.41],26:[32.,35.5],34:[27.5,30.6],35:[1.,3.42],40:[2.05,9.3,25.8]}
for i,times in cuts.items():
    p=src[i]
    v=cv.VideoCapture(str(p),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    rate=v.get(5)
    print(i,p.stem,v.get(7),rate,flush=True)
    rows=[]
    for stamp in times:
        guard.budget(D)
        row=[]
        a=max(0,round((stamp-.66)*rate));b=round((stamp+.73)*rate)
        v.set(1,a)
        wanted=np.round(np.linspace(a,b,8)).astype(int)
        for k in range(a,b+1):
            if k not in wanted:v.grab();continue
            ok,frame=v.read()
            if not ok:break
            w,h=frame.shape[1],frame.shape[0]
            thumb=cv.resize(frame,(168,round(168*h/w)),interpolation=cv.INTER_AREA)
            tile=np.zeros((120,170,3),np.uint8)
            tile[:min(99,thumb.shape[0]),:168]=thumb[:99]
            cv.putText(tile,'%.2f s    f%d'%(k/rate,k),(2,114),0,.41,(199,199,199),1,16)
            row.append(tile)
        if len(row)==8:rows.append(np.hstack(row))
    if rows:cv.imwrite(str(D/f'cache/detail{i}.jpg'),np.vstack(rows),[cv.IMWRITE_JPEG_QUALITY,92])
    v.release()

