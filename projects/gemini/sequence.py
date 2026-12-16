"""One index places every part of the lineup, down to the show times."""
from instrument import *
import acts,interface,threads,sheet as grid,farewell
from timing import TRANSIT,ARRIVAL,REPRISE
FPS=60
def show(s,t,jitter):
    if t<TRANSIT:interface.expose(s,t,jitter)
    elif t<ARRIVAL:threads.expose(s,t,jitter)
    elif t<REPRISE:grid.expose(s,t,jitter)
    else:farewell.expose(s,t,jitter)
@cache
def pattern(n):
    if n==1:return ((.0,.0),)
    if n in (16,24):return pattern(8)*(n//8)
    if n==2:return ((.24,-.22),(-.24,.22))
    if n==3:return ((.309,-.055),(-.216,-.28),(-.093,.335))
    if n==4:return ((-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375))
    if n==5:return ((-.138,-.398),(.398,-.138),(.0,.0),(-.398,.138),(.138,.398))
    if n==6:return ((-.4167,.0833),(.25,-.25),(-.0833,.4167),(.4167,-.0833),(-.25,.25),(.0833,-.4167))
    if n==8:return ((.0625,-.1875),(-.0625,.1875),(.3125,.0625),(-.1875,-.3125),
                          (-.3125,.3125),(-.4375,-.0625),(.1875,.4375),(.4375,-.4375))
    raise ValueError(f'No sample pattern for {n}')
def frame(s,index,exposures):
    s.frame()
    s.temporal=.421/(exposures*FPS)
    for j,k in enumerate(pattern(exposures)):
        delta=((j+.5)/exposures-.5)*.421
        t=max(0.,(index+delta)/FPS)
        show(s,t,k)
        s.resolve(1./exposures)
    return s.read()
def video_cmd(width,crf,filename):
    return ['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{width}x{width*9//16}','-r','60','-i','-','-an','-vf',
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic,format=yuv420p,setsar=1,setparams=field_mode=prog:range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-c:v','libx264','-preset','fast','-threads','4','-g','120','-crf',str(crf),'-movflags','+faststart',str(filename)]
def render(filename,width=736,start=0,end=360,shutter=2,crf=15,fine=False):
    first=time.monotonic()
    stage=Stage(width,fine)
    print(filename,end-start,'pictures',width,shutter,flush=True)
    job=sp.Popen(video_cmd(width,crf,filename),stdin=sp.PIPE)
    try:
        for i,k in enumerate(range(start,end)):
            guard.budget(D)
            x=frame(stage,k,shutter)
            job.stdin.write(x)
            if (i%120==0 or k==end-1):
                print(k,round(time.monotonic()-first,2),guard.report(D),flush=True)
    finally:
        job.stdin.close()
        if job.wait():raise RuntimeError('Encoder failed')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='beat')
    parser.add_argument('--shutter',type=int,default=1)
    args=parser.parse_args()
    base=time.monotonic();s=Stage(args.width)
    for t in args.times or [1.73]:
        guard.budget(D);x=frame(s,t*60.,args.shutter)
        Image.fromarray(x).save(D/'prev'/f'{args.label}-{t:g}.png')
    print(len(args.times),round(time.monotonic()-base,2),flush=True)
