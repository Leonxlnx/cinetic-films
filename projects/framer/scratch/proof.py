"""A panel of representative images and continuous strips from the scored study."""
from pathlib import Path
import sys,subprocess as sp,json
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project))
from art import *
def decode(file,size):
    w=size;h=w*9//16
    vf=f'scale={w}:{h}:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos,format=rgb24'
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(file),'-an','-sn','-filter_threads','1',
         '-vf',vf,'-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    p=sp.Popen(cmd,stdout=sp.PIPE)
    seq=[]
    try:
        while True:
            if len(seq)%40==0:guard.budget(project)
            data=p.stdout.read(w*h*3)
            if not data:break
            if len(data)!=w*h*3:raise IOError('short frame')
            seq.append(np.frombuffer(data,np.uint8).reshape((h,w,3)))
    finally:
        p.stdout.close()
        if p.wait():raise IOError('decode')
    return seq
def board(seq,indices,num_cols,width):
    w=width;h=w*9//16
    cols=num_cols;rows=(len(indices)+cols-1)//cols
    out=np.full((rows*(h+24),cols*(w+4),3),21,np.uint8)
    for k,i in enumerate(indices):
        if i>=len(seq):continue
        x=k%cols*(w+4);y=k//cols*(h+24)
        out[y:y+h,x:x+w]=cv.resize(seq[i],(w,h),interpolation=cv.INTER_AREA)
        cv.putText(out,f'{i:04}    {i/60:5.2f}s',(x+5,y+h+17),0,.46,(230,226,217),1,16)
    return out
def run(file):
    seq=decode(file,448)
    print(len(seq),'frames')
    if len(seq)!=504:raise ValueError(len(seq))
    path=file.with_suffix('')
    path.mkdir(exist_ok=True)
    mask=np.s_[4:-4,4:-4]
    delta=[float(np.mean(cv.absdiff(a[mask],b[mask]))) for a,b in zip(seq,seq[1:])]
    dark=[round(float(np.mean(a.max(axis=2)<19)),6) for a in seq]
    record={'change':delta,'dark':dark,'strongest':[int(i+1) for i in np.argsort(delta)[-8:]],'darkest':[int(i) for i in np.argsort(dark)[-8:]]}
    print(record['strongest'],record['darkest'],max(dark),flush=True)
    (path/'motion.json').write_text(json.dumps(record),encoding='utf-8')
    moments=[0,46,74,103,127,144,177,221,267,302,325,338,350,373,414,457]
    encode(path/'board.jpg',board(seq,moments,4,384))
    for block,start,end,step in [('open',84,168,3),('dolly',258,346,3),('slip',316,352,1),('page',342,450,3)]:
        encode(path/(block+'.jpg'),board(seq,range(start,end,step),6,240))
if __name__=='__main__':run(Path(sys.argv[1]))
