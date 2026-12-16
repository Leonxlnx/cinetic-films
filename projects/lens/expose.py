"""One indexed shot, retaining the same absolute camera and lighting at any resolution."""
from light import *
import subprocess as sp,time,argparse
import neon,dining,streetstart,lantern,device,broth,glass

def travel(s,t,jitter):
    if t<3.8:streetstart.expose(s,t,jitter)
    elif t<8.64:lantern.expose(s,t,jitter)
    elif t<20.:device.expose(s,t,jitter)
    elif t<1826/60:dining.run(s,t-20.,jitter)
    elif t<2325/60:broth.expose(s,t,jitter)
    else:glass.expose(s,t,jitter)

# A centered rotated sampling pattern avoids a diagonal lattice along
# handwritten strokes. A full exposure covers .49 frame at 60 fps.
@cache
def pattern(shutter):
    if shutter==1:return ((.0,.0),)
    if shutter==2:return ((.24,-.22),(-.24,.22))
    if shutter==3:return ((.309,-.055),(-.216,-.28),(-.093,.335))
    if shutter==4:return ((-.125,-.375),(.375,-.125),(-.375,.125),(.125,.375))
    if shutter==5:return ((-.138,-.398),(.398,-.138),(.0,.0),(-.398,.138),(.138,.398))
    if shutter==6:return ((-.4167,.0833),(.25,-.25),(-.0833,.4167),(.4167,-.0833),(-.25,.25),(.0833,-.4167))
    if shutter==8:return ((.0625,-.1875),(-.0625,.1875),(.3125,.0625),(-.1875,-.3125),
                          (-.3125,.3125),(-.4375,-.0625),(.1875,.4375),(.4375,-.4375))
    raise ValueError(f'No sample pattern for {shutter}')
def frame(s,shot,index,shutter,variant):
    s.frame()
    s.temporal=.49/(shutter*60.) if shutter>1 else .0
    for j in range(shutter):
        delta=((j+.5)/shutter-.5)*.49
        jitter=pattern(shutter)[j]
        t=max(0.,(index+delta)/60.)
        if shot=='neon':neon.expose(s,min(t,6.),variant,jitter)
        elif shot=='dining':dining.run(s,t,jitter)
        elif shot=='drop':streetstart.expose(s,t,jitter,variant)
        elif shot=='asakusa':
            if t<3.8:streetstart.expose(s,t,jitter,1.)
            else:lantern.expose(s,t,jitter)
        elif shot=='travel':
            # Cut on a frame line. Temporal taps never straddle these cuts.
            if index in (1200,1826,2325):t=max(t,index/60.)
            travel(s,t,jitter)
        else:raise ValueError(shot)
        s.resolve(1./shutter)
    return s.read()
def video_cmd(width,crf,filename):
    return ['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
        '-s',f'{width}x{width*9//16}','-r','60','-i','-','-an','-vf',
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic,format=yuv420p,setsar=1,setparams=field_mode=prog:range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-c:v','libx264','-preset','fast','-threads','4','-g','120','-crf',str(crf),'-movflags','+faststart',str(filename)]
def render(shot,filename,width=736,start=0,end=360,shutter=2,variant=0,crf=15,fine=False):
    first=time.monotonic()
    stage=Stage(width,fine)
    print(filename,end-start,'pictures',width,shutter,variant,flush=True)
    job=sp.Popen(video_cmd(width,crf,filename),stdin=sp.PIPE)
    try:
        for i,k in enumerate(range(start,end)):
            guard.budget(D)
            x=frame(stage,shot,k,shutter,variant)
            job.stdin.write(x)
            if (i%120==0 or k==end-1):
                print(k,round(time.monotonic()-first,2),guard.report(D),flush=True)
    finally:
        job.stdin.close()
        if job.wait():raise RuntimeError('Encoder failed')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--fine',action='store_true')
    p.add_argument('--shutter',type=int,default=2)
    p.add_argument('--variant',type=int,default=0)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=360)
    p.add_argument('--shot',default='neon')
    p.add_argument('--crf',type=int,default=15)
    p.add_argument('--out',required=True)
    args=vars(p.parse_args())
    args['filename']=D/args.pop('out')
    render(**args)

