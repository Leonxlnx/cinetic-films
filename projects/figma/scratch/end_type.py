"""Compare the actual last presentation at native and phone widths."""
from pathlib import Path
import sys,subprocess as sp,json
from argparse import ArgumentParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common import *
from verify_frames import load_frame,save,compare
cv.setNumThreads(1)
def last(video):
    # The first frame at or after 44.980 s is the last 60 fps presentation.
    cmd=['ffmpeg','-v','error','-threads','1','-sseof','-0.020','-i',str(video),'-map','0:v:0','-an','-sn',
         '-filter_threads','1','-vf','scale=1920:1080:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24',
         '-frames:v','1','-threads','1','-f','rawvideo','pipe:1']
    raw=sp.check_output(cmd)
    if len(raw)!=1920*1080*3:raise IOError('Last frame decode failed')
    return np.frombuffer(raw,np.uint8).reshape((1080,1920,3))
def check(image):
    stats={}
    for width_px in [1920,1280,960,640,384]:
        reduced=cv.resize(image,(width_px,width_px*9//16),interpolation=cv.INTER_AREA)
        letters=reduced[round(width_px*250/1920):round(width_px*505/1920),:,1]
        counts=[]
        for level in (90,128,165):
            count,_,boxes,_=cv.connectedComponentsWithStats((letters<level).astype('uint8'),8)
            counts.append(int(sum(1 for row in boxes[1:] if row[4]>=3)))
        stats[width_px]=counts
    return stats

def view(img):
    panel=np.full((735,640,3),233,np.uint8)
    panel[:360]=cv.resize(img,(640,360),interpolation=cv.INTER_AREA)
    panel[368:600,:316]=img[257:489,635:951]
    panel[368:600,324:]=img[257:489,1341:1657]
    thumb=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
    panel[610:715,128:512]=thumb[24:129]
    return panel

def run(stems,out):
    info=[];tiles=[]
    out.mkdir(exist_ok=True,parents=True)
    for name in stems:
        guard.budget(ROOT)
        movie=S/(name+'.mp4')
        original=load_frame(S/name/'witness'/'2699.png')
        pic=last(movie)
        tiles.append(view(pic))
        residual,_,_=compare(original,pic)
        values={'source':name,'uncompressed':check(original),'decoded':check(pic),'difference':residual}
        info.append(values)
        print(values,flush=True)
    record={'method':'Count separate dark shapes in the final feature name, including the dot over i, at luma thresholds 90, 128 and 165. An intact setting has 13 shapes.',
            'image':'Top image at 640 pixels, two native letter details and a 384-pixel title below.',
            'results':info}
    (out/'type.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    gap=np.full((735,10,3),29,np.uint8)
    save(out/'type.png',np.concatenate([part for t in tiles for part in (gap,t)][1:],axis=1))
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stems',nargs='+')
    a.add_argument('--out',type=Path,required=True)
    args=a.parse_args()
    run(args.stems,args.out)
