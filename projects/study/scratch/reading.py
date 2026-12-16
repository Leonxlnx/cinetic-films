"""Projection of the shortest and tallest complete dialogue lines on a phone."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import layout_check
from PIL import Image,ImageDraw,ImageFont
import json
S=P/'scratch'
def sample(edition):
    layout_check.main()
    rows=json.loads((S/'registration.json').read_text())['dialogue']['complete_lines']
    path=S/(edition+'.mp4')
    clips=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    if not clips.isOpened():raise IOError(path)
    frames=sorted({v[k] for k in ('minimum_at','maximum_at') for v in rows}|{311,312,331,421,488,493,524,553,691,1237,1393,1728,1904,2104,2181,2372,2536})
    tests=sorted(set(frames))
    loaded={}
    previous=-2000
    for f in tests:
        guard.budget(P)
        if f-previous>95:
            clips.set(cv.CAP_PROP_POS_FRAMES,f)
        else:
            for j in range(previous+1,f):clips.grab()
        ok,x=clips.read()
        if not ok or round(clips.get(cv.CAP_PROP_POS_FRAMES))!=f+1:raise IOError(f)
        loaded[f]=Image.fromarray(cv.resize(x,(390,219),interpolation=cv.INTER_AREA)[:,:,::-1])
        previous=f
    clips.release()
    group=[(r['minimum_at'],r['maximum_at']) for r in rows]
    group.extend([(311,312),(331,421),(488,493),(524,553),(691,1237),
                  (1393,1728),(1904,2104),(2181,2372),(2536,2536)])
    path=S/'projection';path.mkdir(exist_ok=True)
    label=ImageFont.truetype(str(P.parent/'assets/Text.ttf'),12)
    for k in range(0,len(group),4):
        pairs=group[k:k+4]
        obj=Image.new('RGB',(792,242*len(pairs)),(36,37,39))
        draw=ImageDraw.Draw(obj)
        for i,row in enumerate(pairs):
            for j,f in enumerate(row):
                x=j*396+3;y=i*242+3
                obj.paste(loaded[f],(x,y))
                draw.text((x+4,y+221),f'{f:04}   {f/60:5.2f} s',font=label,fill=(245,245,245))
        obj.save(path/(edition+'-'+str(k//4)+'.png'))
    print('Type board ready',edition,flush=True)
if __name__=='__main__':sample(sys.argv[1])
