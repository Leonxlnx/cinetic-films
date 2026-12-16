"""A scored 60 fps proof and selected small comparisons in one guarded ticket."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from film import *
from duo import takes
import argparse

FOLD=(16.64,16.79,16.95,17.09,17.25,17.41,17.63,17.79,17.94,18.112,18.238,18.402,
      18.59,18.725,18.891,19.01,19.15,19.33)
TRIAD=(27.436,27.56,27.76,27.89,28.06,28.19,28.34,28.49,28.69,28.81,28.92,29.03,
       29.16,29.29,29.47,29.65,29.82,30.01,30.15,30.28,30.39,30.48,30.63,30.87)
DRAW=(32.61,33.41,33.77,33.79,34.07,34.24,34.46,34.77,35.28,37.18,37.84,38.17,
      38.53,38.81,39.11,40.5,41.67,41.83,41.99,42.15,42.32,42.53,42.84,43.23)
FLIP=(43.491,43.501,43.92,44.175,44.284,44.365,44.51,44.64,44.86,45.051,45.26,45.52,
      45.69,45.88,46.122,46.289,46.48,46.64,46.66,47.13,47.47,47.76,47.89,48.03)
GOLD=(48.18,48.32,48.55,48.71,48.99,49.42,49.83,50.219,50.63,51.35,51.69,51.99,
      52.13,52.46,52.72,53.42,54.19,54.21)
PRINT=(54.3,54.59,54.72,54.862,55.01,55.19,55.34,55.63,55.79,55.93,56.081,56.22,56.434,
       56.56,56.736,56.95,57.16,57.39,57.562,57.804,58.03,58.26,58.42,58.61,58.779,
       58.942,59.135,59.32,59.53,59.75,60.155,61.74,63.314)
HARD=(9.499,9.501,21.989,21.991,33.779,33.781,43.499,43.501,46.649,46.651,54.199,54.201)
def still(s,b,n=2):
    k=frame(b)
    plan=[(b+u*.44/(FPS*BEAT),(x,y),1./n) for u,x,y in lattice(n)]
    return s.still(plan,k)
def sheet(s,beats,name,cols=4,w=352,samples=2):
    imgs=[]
    for b in beats:
        pic=still(s,b,samples)
        imgs.append(cv.resize(pic,(w,w*9//16),interpolation=cv.INTER_AREA))
    while len(imgs)%cols:imgs.append(imgs[-1]*0)
    board=np.vstack([np.hstack(imgs[i:i+cols]) for i in range(0,len(imgs),cols)])
    cv.imwrite(str(F/(name+'.png')),board,[cv.IMWRITE_PNG_COMPRESSION,1])
    print(name,len(beats),flush=True)
def prepare(s,tag,mode):
    for b in (3.4,17.42,28.61,34.75,44.378,48.3,56.85):
        p=still(s,b,1)
        if p.std()<1.:print('Uniform gate?',b,p.mean(),flush=True)
    sheet(s,HARD,tag+'joins',2,384,1)
    if mode=='all':
        for modeA in (1.,2.,3.):
            s.optics=modeA
            sheet(s,tuple(beat(k) for k in (129,134,137,140,143,146,149,152,155,158,161,164,170,181,212,267,278,289)),tag+'lens'+str(int(modeA)),3,384,5)
        s.optics=2.
        for alt in (0.,1.,2.):
            s.negative=alt
            sheet(s,FOLD,tag+'fold'+str(int(alt)),3)
        s.negative=1.
        for logo in (0.,1.):
            s.titleLight=logo
            sheet(s,(20.75,21.08,21.26,21.38,21.51,21.67,21.85,21.984,22.01,22.17,22.26,22.39,22.57,22.76,22.87,22.99,23.21,23.414),tag+'carrier'+str(int(logo)),3,384,4)
        sheet(s,TRIAD,tag+'silk')
        sheet(s,DRAW,tag+'chat')
        for variant in (0.,1.):
            s.extinction=variant
            sheet(s,(41.464,41.594,41.689,41.754,41.834,41.975,42.093,42.192,
                     42.294,42.453,42.583,42.741),tag+'exit'+str(int(variant)),3,384,4)
        s.extinction=1.
        sheet(s,FLIP,tag+'flip')
        sheet(s,GOLD,tag+'gold',3)
        sheet(s,PRINT,tag+'print',4)
        s.lockup=1.
        sheet(s,(58.52,58.883,59.155,59.74,60.24,63.4),tag+'alt',2,512)
        s.lockup=0.
def samples(b,n):
    if b<.6 or 2.56<b<4.64:return n+2
    if 7.97<b<9.5 or 11.63<b<12.83:return max(1,n-3)
    if 10.1<b<11.38 or 17.1<b<18.77 or 27.5<b<29.35:return n+2
    if 34.865<b<37.51 or 39.051<b<41.39:return max(1,n-2)
    if 41.756<b<42.86 or 44.162<b<46.144 or 47.15<b<48.197:return n+2
    if 48.231<b<52.6:return max(2,n-1)
    if 54.786<b<55.186 or 56.23<b<58.385:return n+2
    if b>60.3:return max(2,n-2)
    return n
def join(pic,track,out,first=0,last=END_FRAME):
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','2','-i',str(pic),
         '-ss',str(first/60.),'-t',str((last-first)/60.),'-i',str(track),
         '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','240k','-ar','48000',
         '-movflags','+faststart+write_colr','-video_track_timescale','60000',str(out)]
    sp.run(cmd,check=True)
    print(out,out.stat().st_size,flush=True)
def loud(out):
    proc=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-filter_threads','1',
                 '-i',str(out),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],
                capture_output=True,text=True,check=True)
    print(proc.stderr.split('Summary:')[-1][:460],flush=True)
def render(opts):
    s=Film(opts.width)
    start=time.monotonic()
    prepare(s,opts.tag,opts.test)
    print('preflight',round(time.monotonic()-start,1),flush=True)
    if opts.test=='only':return
    if opts.score:takes(opts.score)
    s.optics=opts.optics
    s.negative=opts.fold
    s.titleLight=opts.title
    s.lockup=opts.lockup
    first=opts.first;last=opts.last
    target=C/(opts.tag+'-film.mp4')
    enc=encode(target,s.w,s.h,crf=opts.crf,preset='veryfast')
    try:
        for i in range(first,last):
            n=samples(beat(i),opts.n)
            enc.stdin.write(s.frame(i,n))
            if i%90==0:
                guard.budget(C,10)
                print('frame',i,n,'takes',round(time.monotonic()-start,1),flush=True)
    finally:
        enc.stdin.close()
        if enc.wait():raise OSError('stream write')
    for edit in opts.edit:
        dest=C/(opts.tag+'-'+edit+'.mp4')
        join(target,C/('score'+edit+'.wav'),dest,first,last)
        loud(dest)
    print('finished',round(time.monotonic()-start,2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='prism')
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--n',type=int,default=4)
    p.add_argument('--crf',type=float,default=15.4)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--last',type=int,default=END_FRAME)
    p.add_argument('--test',default='all')
    p.add_argument('--score',default='CD')
    p.add_argument('--edit',default='CD')
    p.add_argument('--fold',type=float,default=1.)
    p.add_argument('--title',type=float,default=1.)
    p.add_argument('--optics',type=float,default=2.)
    p.add_argument('--lockup',type=float,default=0.)
    render(p.parse_args())

