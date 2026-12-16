from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import subprocess
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
def board(key,fps=1,cols=6,tw=220,crop=None):
    v=cv.VideoCapture(str(ROOT/'refs'/f'{key}.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    rate=v.get(cv.CAP_PROP_FPS)
    fw,fh=int(v.get(cv.CAP_PROP_FRAME_WIDTH)),int(v.get(cv.CAP_PROP_FRAME_HEIGHT))
    fc=int(v.get(cv.CAP_PROP_FRAME_COUNT))
    if crop is None:crop=(0,0,fw,fh)
    x,y,w,h=crop
    th=round(h/w*tw)
    runs=list(range(int(rate*.23),fc,round(rate/fps)))
    board=np.zeros(((th+19)*((len(runs)+cols-1)//cols),tw*cols,3),np.uint8)
    print(key,rate,fw,fh,fc,len(runs))
    for f in range(fc):
        if not v.grab():break
        if f not in runs: continue
        j=runs.index(f)
        im=v.retrieve()[1]
        rect=im[y:y+h,x:x+w]
        a=j%cols*tw; b=(j//cols)*(th+19)
        board[b:b+th,a:a+tw]=cv.resize(rect,(tw,th),interpolation=cv.INTER_AREA)
        cv.putText(board,f'{f/rate:.2f} s',(a+3,b+th+13),cv.FONT_HERSHEY_SIMPLEX,.38,(205,205,205),1,cv.LINE_AA)
        if j%12==0:guard.budget(ROOT)
    v.release()
    cv.imwrite(str(ROOT/'refs'/f'{key}-sheet.jpg'),board,[cv.IMWRITE_JPEG_QUALITY,92])
if __name__=='__main__':
    for s in sys.argv[1:]:
        args=s.split(':')
        crop=tuple(map(int,args[1].split(','))) if len(args)>1 else None
        board(args[0],*(map(int,args[2:]) if len(args)>2 else []),crop=crop)
