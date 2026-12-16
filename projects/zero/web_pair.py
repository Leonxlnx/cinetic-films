"""Compare WebGL screenshots to film optics on the same local poses."""
from pathlib import Path
import math,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from pack import Garden,pose_for

def compare(label):
    output=P/'review'
    keys=[('bud',0),('start',21),('opened',100)]
    width,height=1344,756
    guard.budget(P,10)
    r=Garden(width,height,3,cached=True)
    stats=[]
    boards=[]
    try:
        for i,k in keys:
            # The browser test fixes motion preference, azimuth and time.
            p=pose_for(k/100.)
            p.dusk=1.
            web=cv.imread(str(output/f'{label}-{i}.jpg'))
            assert web.shape==(height,width,3)
            native=r.render(p)
            area=(slice(100,618),slice(265,1079))
            a,b=web[area],native[area]
            error=cv.absdiff(a,b)
            def silhouette(img):
                # Bright lotus foreground against muted green pond.
                blue,green,red=cv.split(img)
                solid=((red>117)&(red.astype(np.int16)+3>=green)).astype(np.uint8)
                return cv.morphologyEx(solid,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
            A,B=map(silhouette,(a,b))
            iou=float(np.count_nonzero(A&B)/max(1,np.count_nonzero(A|B)))
            data=dict(value=k,roi=[265,100,814,518],
                browser=list(cv.boundingRect(A)),offline_renderer=list(cv.boundingRect(B)),
                bright_intersection_over_union=round(iou,5),
                mean_channel_difference=round(float(error.mean()),3),
                large_channel_difference=round(float(np.mean(error>20)),7))
            print('optical parity',data,flush=True)
            stats.append(data)
            # Present both actual stills next to the magnified absolute error.
            error_image=cv.convertScaleAbs(error,alpha=4.)
            tile=[]
            for img,which in ((a,'Browser'),(b,'Film'),(error_image,'Difference x 4')):
                y=cv.resize(img,(426,271),interpolation=cv.INTER_AREA)
                y=cv.copyMakeBorder(y,3,26,3,3,cv.BORDER_CONSTANT,value=(29,29,30))
                cv.putText(y,f'{k}%   {which}',(10,291),cv.FONT_HERSHEY_SIMPLEX,.43,(212,215,215),1,cv.LINE_AA)
                tile.append(y)
            boards.append(np.hstack(tile))
    finally:r.close()
    if not cv.imwrite(str(output/f'{label}-art.jpg'),np.vstack(boards),[cv.IMWRITE_JPEG_QUALITY,96]):
        raise IOError(label)
    (output/f'{label}-art.json').write_text(json.dumps(stats,indent=2))
    if any(v['bright_intersection_over_union']<.91 for v in stats):
        raise ValueError('Inspect projection or shader differences')
    return stats

if __name__=='__main__':compare(sys.argv[1])
