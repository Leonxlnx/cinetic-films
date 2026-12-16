"""Public-domain Acadia footage. Cache short plates and time interpolation fields."""
from paths import *
import subprocess as sp
import json,hashlib
PLATES={'spray':('coast',119,169),'treeline':('coast',519,521),'cove':('coast',228,237),
        'rocks':('coast',283,289),'white':('coast',637,697),
        'sun':('coast',560,624),'surge':('coast',168,232),'wake':('coast',703,751),
        'beam':('coast',234,291),'glints':('coast',491,573)}
def load(name,first,last):
    source=A/f'{name}.mp4'
    fps=(24000 if name=='coast' else 30000)/1001.
    seconds=first/fps
    cmd=['ffmpeg','-loglevel','error','-threads','2','-ss',str(seconds),'-i',str(source),'-an','-filter_threads','1',
         '-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24',
         '-frames:v',str(last-first),'-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    pr=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i in range(first,last):
            data=pr.stdout.read(1920*1080*3)
            yield i,np.frombuffer(data,'u1').reshape(1080,1920,3)
    finally:
        pr.stdout.close()
        if pr.wait():raise ValueError((name,first,last))
def save(name):
    db=C/name
    db.mkdir(exist_ok=True)
    stats=[]
    previous=None
    for i,frame in load(*PLATES[name]):
        guard.budget(ROOT)
        cv.imwrite(str(db/f'{i}.jpg'),frame[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,98,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        current=cv.resize(frame,(240,135),interpolation=cv.INTER_AREA)
        if previous is not None:stats.append((round(np.mean(cv.absdiff(current,previous)),3),i))
        previous=current
    print(name,sorted(stats,reverse=True)[:6],flush=True)

def board(name):
    _,start,last=PLATES[name]
    rows=list(range(start+1,last,4))
    width,height=324,182
    image=np.zeros((((len(rows)+2)//3)*(height+22),3*width,3),'u1')
    for j,k in enumerate(rows):
        frame=cv.imread(str(C/name/f'{k}.jpg'))
        x=j%3*width;y=j//3*(height+22)
        image[y:y+height,x:x+width]=cv.resize(frame,(width,height),interpolation=cv.INTER_AREA)
        cv.putText(image,str(k),(x+6,y+height+15),cv.FONT_HERSHEY_DUPLEX,.46,(207,226,240),1,cv.LINE_AA)
    cv.imwrite(str(F/f'plate-{name}.jpg'),image)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='*')
    args=parser.parse_args()
    for name in (args.names or PLATES):
        save(name)
        if PLATES[name][2]-PLATES[name][1]>9:board(name)

