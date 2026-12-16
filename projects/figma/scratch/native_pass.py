"""Native 60 fps handoff and a diagnostic sampler of the most demanding exposures."""
from pathlib import Path
import sys, subprocess as sp, json, time, argparse
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from common import *
from edit import frame,shutter
from render import Stage
from board import frames
parser=argparse.ArgumentParser()
parser.add_argument('folder')
parser.add_argument('--cap',type=float,default=462.)
parser.add_argument('--start',type=int,default=1170)
parser.add_argument('--end',type=int,default=1584)
a=parser.parse_args()
out=S/a.folder
out.mkdir(exist_ok=True)
t=time.monotonic()
def remaining():return a.cap-time.monotonic()+t
def count(path):
    if not path.exists():return 0
    return int(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(path)]))

samples=[*range(209,220),*range(279,289),*range(700,709),*range(726,734),*range(749,756),
         *range(818,824),*range(1028,1036),*range(1629,1637),
         *range(2093,2107),*range(2418,2514)]
class OnClock(Stage):
    alternate=False
    def photo(self,fn,b,n=1,spread=None):
        if self.alternate:
            b=samples[round(b*FPS*B)]/(FPS*B);n=shutter(b,self.q)
        return super().photo(fn,b,n,spread)
def make(stage,name,first,last,sound):
    stage.alternate=not sound
    final=out/(name+'.mp4')
    if count(final)==last-first:return True
    parts=sorted(out.glob(name+'-*.mp4'))
    i=first+sum(count(p) for p in parts)
    if i<last:
        if remaining()<24.:return False
        stage.bench={k:0. for k in stage.bench}
        file=out/('%s-%04d.mp4'%(name,i))
        stage.film(frame,shutter,str(file),FPS,i,last,13,0,remaining())
        i+=count(file)
        parts.append(file)
    if i!=last:
        print('resume',name,i,flush=True)
        return False
    listing=out/(name+'.ffconcat')
    listing.write_text('ffconcat version 1.0\n'+''.join("file '%s'\nduration %.9f\n"%(part.name,count(part)/FPS) for part in parts),encoding='utf-8')
    args=['ffmpeg','-loglevel','error','-n','-f','concat','-safe','1','-i',str(listing)]
    if sound:args+=['-ss',str(first/FPS),'-t',str((last-first)/FPS),'-i',str(S/'master.wav'),
                   '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','320k']
    sp.run([*args,'-c:v','copy','-movflags','+faststart',str(final)],check=True)
    assert count(final)==last-first
    return True

def atlas(video,tiles,fname,width,ncol,step=5):
    h=width*9//16
    img=np.full((int(ceil(len(tiles)/ncol))*(h+step)-step,ncol*(width+step)-step,3),42,np.uint8)
    for f,im in frames(video,tiles,width):
        i=tiles.index(f)
        x=(i%ncol)*(width+step);y=(i//ncol)*(h+step)
        img[y:y+h,x:x+width]=im
    fmt=[cv.IMWRITE_JPEG_QUALITY,96] if fname.endswith('.jpg') else [cv.IMWRITE_PNG_COMPRESSION,1]
    if not cv.imwrite(str(out/fname),img[:,:,::-1],fmt):raise IOError(fname)

def proof():
    stage=OnClock(1920,2,'gl')
    try:
        if not make(stage,'handoff',a.start,a.end,True):return
        if not make(stage,'bursts',0,len(samples),False):return
    finally:stage.close()
    print('both samples complete',flush=True)
    (out/'bursts.json').write_text(json.dumps(samples))
    atlas(out/'handoff.mp4',[f-a.start for f in (1179,1194,1211,1240,1278,1313,1329,1342,1347,1349,1351,1355,1371,1409,1418,1428,1476,1480,1494,1520,1536,1572,1575,1581)],'handoff.jpg',368,4)
    atlas(out/'handoff.mp4',[f-a.start for f in range(1344,1356)],'seam.png',352,4)
    atlas(out/'bursts.mp4',[samples.index(f) for f in [2421,2428,2434,2437,2440,2443,2444,2445,2448,2454,2462,2467,2472,2478,2491,2512]],'signature.png',352,4)
    if 700 in samples:
        atlas(out/'bursts.mp4',[samples.index(f) for f in [700,708,726,730,733,749,755,821]],'trigger.png',368,4)
    print('sheets complete',flush=True)
    if remaining()>68. and a.start==1170 and a.end==1584:
        sp.run([sys.executable,str(S/'native_qc.py'),a.folder],check=True)
if __name__=='__main__':proof()
