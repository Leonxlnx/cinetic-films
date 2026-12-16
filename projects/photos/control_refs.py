from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
v=cv.VideoCapture(str(ROOT/'refs/vm.mp4'),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
for t,x,y,w,h in [(4.18,775,810,800,575),(31.3,445,0,1460,1190),(32,440,460,1490,650),(35.5,470,180,1580,1010),(37.7,580,315,1200,850),(41.9,371,145,1635,1150),(43.5,829,555,692,820)]:
    v.set(cv.CAP_PROP_POS_FRAMES,round(t*30))
    im=v.read()[1]
    cv.imwrite(str(ROOT/'refs'/f'ctrl{int(t)}.png'),im[y:y+h,x:x+w])
v.release()
