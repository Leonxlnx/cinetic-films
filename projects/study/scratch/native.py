"""Evaluate absolute-time exposures on the final 1920 × 1080 gate.

The third column is a two-times-denser temporal reference. The per-channel
error is taken before video conversion and compression. A five-pixel band
around the moving areas keeps large white backgrounds out of the denominator.
"""
from pathlib import Path
import sys,time,json,hashlib
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
sys.path.insert(0,str(BASE.parent))
import guard
guard.gentle()
from film import Movie,sample_count,FPS,FRAME_COUNT
from paper import S,encode,np,cv
from poster import print_cover
from argparse import ArgumentParser

# Each of the storyboard, UI, card ruling, three turns, slats, recovery,
# answer and signature are represented. Put the live changes up front.
A=[498,535,537,2449,786,792,797,1870,1873,1878,1884,2188,2223,2269,2289,2398,
   15,33,170,179,187,209,221,312,328,365,393,488,495,507,516,527,543,701,
   731,736,802,812,841,873,924,933,941,982,998,1011,1089,1112,1159,1169,1174,
   1178,1211,1283,1333,1401,1413,1434,1507,1626,1702,1727,1783,1880,1952,
   1994,2005,2056,2067,2069,2079,2098,2187,2199,2209,2282,2304,2442,2482,2687]
PAIRS={498,535,537,2449,786,792,797,1873,1878,2223,2289,2398,15,170,179,221,
       312,328,365,507,543,736,802,924,933,998,1089,1169,1174,1211,1283,1434,
       1702,1783,2005,2067,2069,2187,2199,2209,2282,2442,2482}
LEAD=[274,1449,330,182,2070,1281,325,1431,535,498,537,2449,786,1873,2188,2067,
      732,2233,363,1220,2209,1413,2442,2482]
PAIRS=PAIRS|set(LEAD)|{1091,1095,1110,1117,1126,397,403,420,1198,2303,2304}
A=LEAD+[f for f in A if f not in LEAD]
OLD={498:64,535:68,537:68,2449:13,507:29,274:6,1449:14,330:11,182:30,
     2070:32,1281:25,325:20,1431:29,2067:32,732:28,2233:8,363:19,
     1220:16,2209:25,2482:18}
def stats(current,denser):
    diff=cv.absdiff(current,denser).max(axis=2)
    height,width=diff.shape
    signal=np.maximum(cv.absdiff(current[:,:-1],current[:,1:]).max(axis=2)[:height-1],
                      cv.absdiff(current[:-1,:],current[1:,:]).max(axis=2)[:,:width-1])
    useful=cv.dilate(np.pad(signal,((0,1),(0,1))),np.ones((11,11),np.uint8))>=2
    data=diff[useful]
    n=len(data)
    if n==0:data=diff.ravel()
    hist=np.bincount(data,minlength=256)
    mode=int(np.searchsorted(np.cumsum(hist),.99*len(data)))
    rmax,ymax,xmax=None,None,None
    grouped=cv.boxFilter(diff,cv.CV_32F,(104,88),normalize=True)
    lo,hi,p0,(x,y)=cv.minMaxLoc(grouped)
    high=int(diff.max())
    return dict(raw_peak=high,motion_pixels=n,p99=mode,mean=round(float(data.mean()),4),
                exceed_4=int((diff>4).sum()),exceed_8=int((diff>8).sum()),
                focus=(x,y),block_mean=round(hi,4))
def signature():
    files=list(BASE.glob('*.py'))+list(BASE.glob('*.frag'))+list(BASE.glob('*.vert'))
    return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)
            if p.name not in {'verify.py','match_audio.py','master.py','score.py','tones.py','poster.py'}}
def joins(stage,folder):
    joins=[3.4,8.8,11.681,12.562,12.881,13.018,13.68,14.321,15.089,16.,16.064,
           17.2,17.411,17.979,18.272,18.575,19.16,
           19.908,23.252,23.806,23.84,24.088,25.327,30.48,30.869,30.9,31.624,
           36.404,36.462,36.626,36.671,37.348,39.615,39.919,40.04,40.742,41.529]
    tests={}
    for t in joins:
        guard.budget(BASE)
        p=stage.still(t-1.e-7,1)
        q=stage.still(t+1.e-7,1)
        e=cv.absdiff(p,q).max(axis=2)
        mean=round(float(e.mean()),6)
        peak=int(e.max())
        r=dict(mean=mean,peak=peak,above_12=int((e>12).sum()),above_48=int((e>48).sum()))
        tests[str(t)]=r
        if peak>=32 or mean>.016:
            print('Edge',t,r,flush=True)
            encode(folder/f'edge-{t}-pre.png',p)
            encode(folder/f'edge-{t}-post.png',q)
    (folder/'joins.json').write_text(json.dumps(tests,indent=2),encoding='utf-8')
def run(stem,seconds,frames):
    begin=time.monotonic()
    if not (BASE/'poster.jpg').exists():print_cover(BASE/'poster.jpg')
    folder=S/stem
    folder.mkdir(exist_ok=True)
    dest=folder/'native.json'
    if dest.exists():
        trace=json.loads(dest.read_text(encoding='utf-8'))
        if trace['source']!=signature():raise RuntimeError('Use a new name after picture changes.')
    else:trace={'source':signature(),'frames':{}}
    stage=Movie(1920,2)
    try:
        if not (folder/'joins.json').exists():joins(stage,folder)
        for i in frames:
            if str(i) in trace['frames']:continue
            if i>=FRAME_COUNT or i<0:raise ValueError(i)
            start=time.monotonic()
            t=i/FPS
            n=sample_count(t)
            raw=stage.still(t,n)
            elapsed=time.monotonic()-start
            encode(folder/f'{i}.png',raw)
            row={'n':n,'exposure_s':round(elapsed,4)}
            if i in PAIRS:
                denser=stage.still(t,2*n)
                row['error']=stats(raw,denser)
                if i in OLD:
                    old=stage.still(t,OLD[i])
                    row['error_prior']=stats(old,denser)
                    encode(folder/f'{i}-old.png',old)
                if row['error']['exceed_4']>0 or i in OLD:
                    encode(folder/f'{i}-dense.png',denser)
            row['duration_s']=round(time.monotonic()-start,3)
            trace['frames'][str(i)]=row
            dest.write_text(json.dumps(trace,indent=2),encoding='utf-8')
            print(i,json.dumps(row),flush=True)
            now=time.monotonic()
            if now-begin>seconds:break
            time.sleep(min(.022,(now-start)*.04))
    finally:stage.close()
    print('Elapsed',round(time.monotonic()-begin,3),'count',len(trace['frames']),'located in',folder,flush=True)
if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('stem')
    parser.add_argument('--cap',type=float,default=201.)
    parser.add_argument('--frames',type=int,nargs='*')
    args=parser.parse_args()
    if not args.stem.replace('-','').isalnum():raise ValueError('Choose simple name.')
    run(args.stem,args.cap,args.frames or A)
