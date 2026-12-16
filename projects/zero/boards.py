"""Small still boards for editorial decisions. No clip or animation output."""
from pathlib import Path
import math,sys,time,json
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from stage import Stage
import opening

def scene(s):
    f=s.frame
    if f<opening.CUT:return opening.first(s)
    if f>=2587:return opening.final_plate(s.c)
    if f<713:
        import construction
        return construction.pigment(s)
    if f<1884:
        import studio
        return studio.workshop(s)
    import experience
    return experience.edition(s)

def gallery(tag,frames,width=1440,quality=2,variant='A',cached=False):
    if not 1<=len(frames)<=16:
        raise ValueError("Choose up to 16 independent storyboard positions")
    guard.budget(D,10)
    r=Stage(width,quality,variant,cached=cached)
    out=D/'review'
    tiles=[]
    cols=2 if len(frames)<=10 else 3
    tw=524 if cols==2 else 432
    try:
        for i in frames:
            if len(tiles)%6==0:guard.budget(D,10)
            then=time.monotonic()
            r.begin(i);scene(r)
            picture=r.photograph()
            img=out/f'{tag}-{i}.jpg'
            if not cv.imwrite(str(img),picture,[cv.IMWRITE_JPEG_QUALITY,97]):raise OSError(img)
            tile=cv.resize(picture,(tw,round(tw*9/16)),interpolation=cv.INTER_AREA)
            tile=cv.copyMakeBorder(tile,3,22,3,3,cv.BORDER_CONSTANT,value=(34,33,35))
            cv.putText(tile,f'{i}    {i/60:.2f} s',(7,len(tile)-6),cv.FONT_HERSHEY_SIMPLEX,.46,(220,217,218),1,cv.LINE_AA)
            tiles.append(tile)
            print(img.name,round(time.monotonic()-then,4),flush=True)
    finally:r.close()
    while len(tiles)%cols:tiles.append(np.full_like(tiles[0],34))
    board=np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
    cv.imwrite(str(out/(tag+'-sheet.jpg')),board,[cv.IMWRITE_JPEG_QUALITY,96])
    print("reads",r.vram_reads,guard.report(D),flush=True)
if __name__=="__main__":
    tag=sys.argv[1]
    frames=[int(i) for i in sys.argv[2].split(',')]
    gallery(tag,frames,*[int(j) for j in sys.argv[3:5]],variant=sys.argv[5] if len(sys.argv)>5 else 'A')
