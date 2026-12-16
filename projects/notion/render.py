"""Render deterministic keyframes or pipe a film through the shared queue."""
from cut import *
import argparse,subprocess,time
import os

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=800)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--high',action='store_true')
    p.add_argument('--direct',action='store_true',help='Use the direct Day to page editorial alternative.')
    p.add_argument('--samples',type=int,default=1,choices=[0,1,2,3,4,5,6,8],help='Use 0 to select a shot-specific shutter.')
    p.add_argument('--still',type=float,nargs='*',help='beat numbers')
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--end',type=float,default=LENGTH)
    p.add_argument('--out',default='prev/animatic.mp4')
    p.add_argument('--prefix',default='b')
    p.add_argument('--crf',type=int,default=16)
    p.add_argument('--score')
    a=p.parse_args()
    if a.direct:calendar_ui.MODE='direct'
    if a.width<=0 or (not a.still and a.width%32):p.error('Choose an even 16 by 9 gate for video.')
    if a.fps<=0 or not 0<=a.start<a.end<=LENGTH:p.error('Invalid range or frame rate.')
    guard.budget(HERE)
    s=Press(a.width,a.high)
    print(f'{s.w} x {s.h} | {a.fps} fps | High {a.high} | {a.samples or "adaptive"} exposures',flush=True)
    if a.still:
        for i in a.still:
            guard.budget(HERE)
            img=exposure(s,sec(i),a.fps,a.samples)
            path=HERE/'prev'/f'{a.prefix}{i:g}.png'
            cv.imwrite(str(path),img[:,:,::-1])
            print(path.name,flush=True)
        s.release()
        return
    path=HERE/a.out
    path.parent.mkdir(parents=True,exist_ok=True)
    head=round(a.start*a.fps);end=round(a.end*a.fps)
    if end<=head:p.error('The selection is shorter than one full frame.')
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24',
          '-s',f'{s.w}x{s.h}','-r',str(a.fps),'-i','pipe:0']
    if a.score:args+=['-ss',str(head/a.fps),'-t',str((end-head)/a.fps),'-i',str(HERE/a.score),'-c:a','aac','-b:a','256k','-ar','48000']
    args+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1/1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
        '-c:v','libx264','-preset','fast','-crf',str(a.crf),'-threads','4','-movflags','+faststart',str(path)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    now=time.monotonic()
    try:
        for j in range(head,end):
            guard.budget(HERE)
            frame=exposure(s,j/a.fps,a.fps,a.samples)
            proc.stdin.write(np.ascontiguousarray(frame))
            n=j-head+1
            if n==1 or n%120==0 or j+1==end:
                print(f'{n}/{end-head} | {n/(time.monotonic()-now):.1f} fps | {guard.report(HERE)}',flush=True)
    finally:
        proc.stdin.close()
        proc.wait()
        s.release()
    if proc.returncode:raise SystemExit(proc.returncode)
if __name__=='__main__':main()

