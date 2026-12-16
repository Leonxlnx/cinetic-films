"""Short motion studies of private supplied material. No reference images enter the renderer."""
from pathlib import Path
import os
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image,ImageFont,ImageDraw
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
V=ROOT/'review'
items=sorted(Path(os.environ["CINETIC_REFERENCE_DIR"]).glob('*.mp4'),key=lambda f:f.name.lower())
jobs=[(20,0.,4.97),(23,1.9,5.3),(23,19.5,23.2),(28,0.,5.),(28,66.5,71.3),(38,7.9,11.9),(38,21.5,25.5),(39,0.,4.55),(11,0.,4.8),(-1,4.85,9.52)]
font=ImageFont.truetype(str(ROOT.parent/'assets/Semibold.ttf'),12)
for i,start,end in jobs:
    budget(ROOT)
    path=items[i] if i>=0 else ROOT.parent.parent/'delivery/Codex-Persistent-1080p.mp4'
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    if not cap.isOpened():raise IOError(path)
    rate=cap.get(cv.CAP_PROP_FPS)
    frames=[int(round(t*rate))for t in np.linspace(start,end,24)]
    cap.set(cv.CAP_PROP_POS_FRAMES,frames[0])
    board=Image.new('RGB',(960,936),(7,8,11));pen=ImageDraw.Draw(board)
    for k in range(frames[0],frames[-1]+1):
        budget(ROOT)
        if not cap.grab():break
        if k not in frames:continue
        ok,im=cap.retrieve()
        if not ok:break
        j=frames.index(k)
        x=240*(j%4);y=156*(j//4)
        scale=min(240/im.shape[1],135/im.shape[0])
        small=cv.resize(im,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)[:,:,::-1]
        board.paste(Image.fromarray(small),(x+(240-small.shape[1])//2,y))
        pen.text((x+4,y+136),f'{i:02}   {k/rate:5.2f}s   /   {k:04}',fill=(210,212,218),font=font)
    cap.release()
    print(i,path.name,start,flush=True)
    board.save(V/f'study-{i:02}-{int(start):02}.jpg',quality=90,subsampling=0)

