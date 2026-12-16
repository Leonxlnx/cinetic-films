"""Inspect the high-speed editor pan without creating an OpenGL context."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import cut
from cut import *

class GateDetail:
    def __init__(self,width=960,crop=None):
        x,y,w,h=crop or (0,0,width,width*9//16)
        self.w=w;self.h=h
        self.ui_data=np.zeros((h,w,4),'u1')
        info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.ui_data,w*4)
        self.c=self.surface.getCanvas()
        self.c.translate(-x,-y)
        self.c.scale(width/1920,width/1920)
    def start(self):
        guard.budget(ROOT)
        self.c.clear(0)

def sample(studio,b,n=1,angle=.49):
    assert not threed(b)
    if angle==.49:
        return np.frombuffer(photo(studio,b*T,n),'u1').reshape(studio.h,studio.w,3)[:,:,::-1].copy()
    studio.start()
    acc=np.zeros_like(studio.ui_data,dtype='f')
    for j in range(n):
        temp=b+((j+.5)/n-.5)*angle/(60*T)
        studio.c.clear(0);studio.c.save()
        draw(studio,temp,1./n,(0,0))
        studio.c.restore()
        cv.accumulate(studio.ui_data,acc)
    return cv.convertScaleAbs(acc,alpha=1./n)[:,:,:3]

def strips(frame,crop,counts,angle=.49):
    b=frame/(60.*T)
    gate=GateDetail(1920,crop)
    start=time.monotonic()
    ref=sample(gate,b,counts[-1],angle)
    rows=[]
    for n in counts:
        img=sample(gate,b,n,angle)
        err=cv.absdiff(ref,img)
        high=np.percentile(err,99.)
        print(f'{frame:4} at beat {b:.3f} {n:2d} samples {err.mean():4.2f} mean, {high:4.1f} p99, {np.max(err):3d} max')
        note=np.full((img.shape[0],76,3),23,'u1')
        cv.putText(note,str(n),(9,45),cv.FONT_HERSHEY_DUPLEX,1.05,(238,238,238),1,cv.LINE_AA)
        rows.append(np.hstack((note,img)))
    board=np.vstack(rows)
    dest=F/f'move{frame}_{round(angle*100)}.png'
    cv.imwrite(str(dest),board)
    print(round(time.monotonic()-start,2),'seconds')

if __name__=='__main__':
    counts=[3,6,12,24,48]
    strips(1290,(358,857,940,140),counts)
    strips(1305,(920,475,940,140),counts)
    strips(475,(327,263,940,140),counts)
    strips(1305,(920,475,940,140),counts,.32)
