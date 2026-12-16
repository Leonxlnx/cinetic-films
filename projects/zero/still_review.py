"""Inspect a small set of nonsequential title, optical and contact stills."""
from pathlib import Path
import math,sys,time,json
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from exposure import Camera,tally,capture

def take(tag,frames,width=1920,quality=3,level='native',variant='A'):
    if not 1<=len(frames)<=16:raise ValueError('Limit to one storyboard')
    guard.budget(Z,10)
    r=Camera(width,quality,level,variant)
    out=Z/'review'
    tiles=[]
    timing={}
    try:
        cols=2 if len(frames)<=9 else 3
        tw=508 if cols==2 else 414
        for num,k in enumerate(frames):
            if num%5==0:guard.budget(Z,10)
            before=r.stage.vram_reads
            t0=time.monotonic()
            data=r.draw(k)
            duration=time.monotonic()-t0
            ready=r.stage.vram_reads-before
            samples,hold,gamma=capture(k,level)
            picture=r.stage.photograph()
            img=out/f'{tag}-{k}.jpg'
            if not cv.imwrite(str(img),picture,[cv.IMWRITE_JPEG_QUALITY,97]):raise OSError(img)
            tile=cv.resize(picture,(tw,round(tw*9/16)),interpolation=cv.INTER_AREA)
            tile=cv.copyMakeBorder(tile,3,23,3,3,cv.BORDER_CONSTANT,value=(33,32,34))
            cv.putText(tile,f'{k}    {len(samples)} samples, {ready} surface passes',(7,len(tile)-6),cv.FONT_HERSHEY_SIMPLEX,.45,(213,209,211),1,cv.LINE_AA)
            tiles.append(tile)
            timing[k]={'seconds':duration,'colors':len(samples),'shader':ready,'power':gamma}
            if k>=2584:
                primary=np.min(picture,axis=2)<254
                primary[round(464*width/1920):round(616*width/1920),round(813*width/1920):round(1107*width/1920)]=False
                row,col=np.where(primary)
                print('residue',k,len(row),None if len(row)==0 else (int(col.max()),int(row.max())),flush=True)
            print(k,round(duration,3),ready,'readbacks',flush=True)
    finally:r.close()
    while len(tiles)%cols:tiles.append(np.full_like(tiles[0],33))
    sheet=np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)])
    cv.imwrite(str(out/(tag+'-sheet.jpg')),sheet,[cv.IMWRITE_JPEG_QUALITY,96])
    (out/(tag+'-timing.json')).write_text(json.dumps(timing,indent=2))
    print(guard.report(Z),flush=True)

if __name__=='__main__':
    tally()
    tag=sys.argv[1]
    frames=[int(t) for t in sys.argv[2].split(',')]
    take(tag,frames,*[int(j) for j in sys.argv[3:5]],*sys.argv[5:7])
