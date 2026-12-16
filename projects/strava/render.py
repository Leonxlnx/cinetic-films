"""Write the film in deterministic frame order with a fixed exposure interval.
From the root use .venv/Scripts/python.exe projects/queue_run.py strava -- .venv/Scripts/python.exe projects/strava/render.py
"""
from sequence import *
from guard import report
import argparse
import sys
def clock_time(k,fps=FPS):
    # Every shot starts on the integer frame nearest its cue. Distribute the
    # sub-frame phase across the shot instead of sampling another shot's tail.
    cuts=np.asarray(CUTS)*BEAT
    frames=np.rint(cuts*fps).astype('int32')
    shot=max(0,min(len(cuts)-2,int(np.searchsorted(frames,k,side='right'))-1))
    start=cuts[shot]+1.e-8
    stride=(cuts[shot+1]-cuts[shot])/float(frames[shot+1]-frames[shot])
    t=start+(k-frames[shot])*stride
    return t,start

def draw(alps,phone,k,n=1,angle=152.,fps=FPS):
    t,start=clock_time(k,fps)
    alps.exposure=angle/(360.*fps)
    alps.shutter_center=t
    if hasattr(alps,"integrate"):
        return alps.integrate([max(t+((j+.5)/n-.5)*angle/(360.*fps),start) for j in range(n)])
    if n==1:return alps.frame(t)
    accum=np.zeros((alps.h,alps.w,3),dtype='float32')
    for j in range(n):
        dt=((j+.5)/n-.5)*angle/(360.*fps)
        accum+=alps.frame(max(t+dt,start))
    return np.clip(accum/n+.5,0,255).astype('uint8')
def encode(o):
    budget(ROOT)
    if hasattr(o,"instance"):a=o.instance
    elif getattr(o,"legacy",False):a=Editorial(o.width,quality=1 if o.width<1200 else 2)
    else:
        from fast import Fast
        a=Fast(o.width,quality=1 if o.width<1200 else 2,variant=getattr(o,"variant",7))
    d=None
    out=ROOT/o.out
    start,stop=o.first,o.last or round(COUNT*BEAT*o.fps)
    if stop<=start:raise ValueError((start,stop))
    sequence=list(range(start,stop)) if not getattr(o,"segments",None) else [i for a0,b0 in o.segments for i in range(a0,b0)]
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24',
        '-s:v',f'{a.w}x{a.h}','-r',str(o.fps),'-i','-','-filter_threads','2','-vf',
        'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,setsar=1,format=yuv420p,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
        '-c:v','libx264','-preset','fast','-threads','4','-crf',str(o.crf),'-g',str(2*o.fps),
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    print('write',out,start,stop,report(ROOT),flush=True)
    t0=clock()
    with sp.Popen(cmd,stdin=sp.PIPE,cwd=ROOT) as p:
        try:
            for ordinal,k in enumerate(sequence):
                budget(ROOT)
                b=k/o.fps/BEAT
                moving= b<24.4 or 25.8<=b<39. or 46.<b<86. or 88.85<b<91.8
                n=o.samples if moving else max(1,o.samples//2)
                before=clock()
                im=draw(a,d,k,n,o.shutter,o.fps)
                p.stdin.write(im.tobytes())
                if hasattr(o,"timings"):o.timings.append((k,n,clock()-before))
                if ordinal%90==0 or ordinal+1==len(sequence):
                    n=ordinal+1
                    elapsed=clock()-t0
                    print(f'{n:4d}/{len(sequence)} f{k} {n/max(.001,elapsed):5.2f} fps {report(ROOT)}',flush=True)
        finally:p.stdin.close()
        if p.wait()!=0:raise RuntimeError('ffmpeg failed')
    print('Encoded',out,out.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--last',type=int,default=None)
    p.add_argument('--samples',type=int,default=3)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--crf',type=int,default=15)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--out',default='cache/picture.mp4')
    encode(p.parse_args())
