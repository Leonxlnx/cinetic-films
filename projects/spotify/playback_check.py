"""Decoded 60 Hz picture checks, at 384 × 216. No frame interpolation."""
from common import *
import subprocess as sp
from itertools import groupby
import datetime
W=384
HH=216
PICKS=[
 [0,26,38,57,84,114,170,215,225,249,258,276,293,294,317,341,377,422,441,478,505,521,543,581,600,619,640,675,701,735,747,762,776,780,810,844],
 [867,881,900,928,955,956,984,1012,1041,1069,1089,1106,1125,1153,1182,1209,1232,1256,1294,1319,1350,1380,1434,1462,1507,1549,1575,1627,1631,1661,1690,1723,1755,1784,1810,1838],
 [1855,1856,1865,1882,1907,1913,1938,1975,2014,2024,2025,2056,2067,2081,2110,2128,2149,2180,2194,2221,2237,2250,2274,2296,2304,2314,2373,2422,2474,2491,2517,2541,2555,2568,2591,2699]
]
FORMATS=['-hide_banner','-v','error','-xerror','-threads','1','-filter_threads','1']
def small_frames(path):
    command=['ffmpeg',*FORMATS,'-i',str(path),'-map','0:v:0','-an','-sn','-vf',
      f'scale={W}:{HH}:in_range=tv:out_range=pc:in_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24',
      '-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    p=sp.Popen(command,stdout=sp.PIPE)
    try:
        for i in range(2700):
            f=p.stdout.read(W*HH*3)
            if len(f)!=W*HH*3:raise IOError(f'Unexpected frame boundary at {i}')
            yield i,np.frombuffer(f,'uint8').reshape(HH,W,3)
        if p.stdout.read(1):raise IOError('Extra frame')
    finally:
        p.stdout.close()
        if p.wait():raise IOError('Decode error')
def deck(path,frames,cache,cols=4):
    width=cols*(W+4)+4
    h=(len(frames)+cols-1)//cols*(HH+23)+4
    bg=np.full((h,width,3),45,'uint8')
    for i,f in enumerate(frames):
        x=4+(i%cols)*(W+4)
        y=4+(i//cols)*(HH+23)
        bg[y:y+HH,x:x+W]=cache[f]
        cv.putText(bg,str(f),(x+8,y+HH+14),cv.FONT_HERSHEY_SIMPLEX,.45,(210,210,210),1,cv.LINE_AA)
    write(path,bg,96)
def analyze(path,prefix):
    guard.budget(H,11)
    listing=[]
    cache={}
    observe=set(f for frames in PICKS for f in frames)
    marks=sorted(observe)
    previous=None
    for i,rgb in small_frames(path):
        gray=cv.cvtColor(rgb,cv.COLOR_RGB2GRAY)
        if previous is not None:
            move=cv.absdiff(gray,previous)
            frac=float(np.mean(move>12))
            mean=float(np.mean(move))
            strong=float(np.mean(move>72))
        else:
            frac=mean=strong=0.
        row=(i,round(float(gray.mean()),4),round(float(gray.std()),4),round(mean,4),round(frac,6),round(strong,6))
        listing.append(row)
        previous=gray
        if i in observe:cache[i]=rgb.copy()
    (H/'review'/f'{prefix}-differences.csv').write_text('frame,gray,std,delta,frac12,frac72\n'+'\n'.join(','.join(str(v) for v in m) for m in listing)+'\n')
    for page,frames in enumerate(PICKS,1):
        deck(H/'review'/f'{prefix}-decoded-{page}.jpg',frames,cache)
    sort=sorted(listing,key=lambda m:-m[3])
    stops=[]
    for moving,g in groupby(listing,key=lambda m:m[3]>.005):
        if moving:continue
        group=list(g)
        if len(group)>=8:stops.append([group[0][0],group[-1][0]])
    stepped=[m[0] for m in listing if m[5]>.2]
    summary=dict(frames=len(listing),resolution=[W,HH],near_still_intervals=stops,over_20_percent_changed_by_72=stepped,
                 largest_changes=[[v[0],v[3]] for v in sort[:26]])
    print('DECODED',summary,flush=True)
    (H/'review'/f'{prefix}-motion.json').write_text(json.dumps(summary,indent=2))
    return summary
if __name__=='__main__':analyze(H/sys.argv[1],Path(sys.argv[1]).stem)
