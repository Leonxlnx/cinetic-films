"""Read the interface in private source material. None of this artwork is rendered."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
from PIL import Image,ImageDraw

def study(name,frames,width,cols):
    guard.budget(D,10)
    path=D/'refs'/name
    c=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    assert c.isOpened()
    H=round(c.get(cv.CAP_PROP_FRAME_HEIGHT)*width/c.get(cv.CAP_PROP_FRAME_WIDTH))
    out=Image.new('RGB',(width*cols,(H+14)*((len(frames)+cols-1)//cols)),(31,26,37))
    board=ImageDraw.Draw(out)
    n=0
    for i,fr in enumerate(frames):
        while n<=fr:
            if not c.grab():raise RuntimeError('frame',fr)
            n+=1
        status,crop=c.retrieve()
        assert status
        bgr=cv.resize(crop,(width,H),interpolation=cv.INTER_AREA)
        x,y=i%cols*width,i//cols*(H+14)
        out.paste(Image.fromarray(bgr[:,:,::-1]),(x,y))
        board.text((x+4,y+H),str(fr),fill='white')
    c.release()
    out.save(D/'cache'/f'look-{path.stem}.jpg',quality=93,subsampling=0)
    print(path.stem,len(frames),flush=True)

if __name__=='__main__':
    study('help2',[18,52,93,124,153,187],352,3)
    study('huddles22.mp4',[9,38,77,112,148,185,225,262,296,331,369,402,439,476,513,546],344,4)
    study('huddles17.mp4',[6,54,94,130,166,200,248,283,317],320,3)
