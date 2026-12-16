from pathlib import Path
import sys,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paths import *
def decode(path,indices):
    cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    if not cap.isOpened():raise FileNotFoundError(path)
    first=min(indices)
    cap.set(cv.CAP_PROP_POS_FRAMES,first)
    pos=first
    for i in sorted(indices):
        while pos<i:cap.grab();pos+=1
        ok,img=cap.read()
        if not ok:raise ValueError((path,i))
        yield i,img
        pos+=1
    cap.release()
def board(paths,indices,width=448,crop=None):
    if crop is not None:left,top,w,h=crop;height=round(width*h/w)
    else:height=width*9//16
    result=np.full(((height+22)*len(indices),width*len(paths),3),14,'u1')
    for j,path in enumerate(paths):
        for i,(frame,img) in enumerate(decode(path,indices)):
            if crop is not None:img=img[top:top+h,left:left+w]
            if img.shape[1]!=width:img=cv.resize(img,(width,height),interpolation=cv.INTER_AREA if img.shape[1]>width else cv.INTER_LINEAR)
            x=j*width;y=i*(height+22)
            result[y:y+height,x:x+width]=img
            cv.putText(result,f'{path.stem}    /   {frame}',(x+4,y+height+14),cv.FONT_HERSHEY_DUPLEX,.436,(143,201,245),1,cv.LINE_AA)
    return result
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movies',nargs='+',default=['cache/turn2.mp4','cache/turn3.mp4'])
    args.add_argument('-f',nargs='+',type=int,default=[71,201,367,396,509])
    args.add_argument('-w',default=512,type=int)
    args.add_argument('--crop',type=int,nargs=4)
    args.add_argument('--tag',default='compareBC')
    a=args.parse_args()
    img=board([ROOT/f for f in a.movies],a.f,a.w,a.crop)
    cv.imwrite(str(F/f'{a.tag}.png'),img)

