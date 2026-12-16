"""Render the Live 13 film or inspect frames by musical position."""
from cut import *
import subprocess as sp
import shutil,time,argparse

def timed(sec):return f'{sec:.8f}'
def film(S,out,start,end,fps,crf,samples,video_only=False,preset='fast'):
    sound=C/'score.wav'
    if not video_only and not sound.is_file():
        from mix import Mix
        Mix().finish()
    out.parent.mkdir(exist_ok=True,parents=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','2',
         '-f','rawvideo','-pix_fmt','rgb24','-s',f'{S.w}x{S.h}','-r',str(fps),'-i','pipe:0']
    if not video_only:cmd+=['-ss',timed(start/fps),'-t',timed((end-start)/fps),'-i',str(sound)]
    cmd+=['-map','0:v:0']
    if not video_only:cmd+=['-map','1:a:0']
    cmd+=['-vf',('scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,'
                  'setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'),
          '-c:v','libx264','-preset',preset,'-threads','5','-crf',str(crf),'-color_primaries','bt709','-color_trc','bt709',
          '-colorspace','bt709','-video_track_timescale','60000']
    if not video_only:cmd+=['-c:a','aac','-b:a','320k','-ac','2','-ar','48000']
    else:cmd+=['-an']
    cmd+=['-movflags','+faststart',str(out)]
    print(' '.join(cmd),flush=True)
    process=sp.Popen(cmd,stdin=sp.PIPE)
    st=time.monotonic()
    try:
        for i in range(start,end):
            beg=time.perf_counter()
            process.stdin.write(photo(S,i/fps,samples))
            time.sleep(min(.048,(time.perf_counter()-beg)*.14))
            if i==start or (i-start)%60==0:
                print(f'{i}/{end} {(i-start+1)/(time.monotonic()-st):.2f} fps   '+guard.report(ROOT),flush=True)
    finally:
        process.stdin.close()
        if process.wait():raise RuntimeError('FFmpeg encoding error.')
    print('Wrote',out)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',type=int,default=960)
    args.add_argument('-q',type=int,default=0)
    args.add_argument('-b',type=float,nargs='+')
    args.add_argument('-n',type=int,default=0,help='0 for adaptive, positive for fixed, negative for capped preview')
    args.add_argument('-o',default='cache/rough.mp4')
    args.add_argument('--prefix',default='b')
    args.add_argument('--fps',type=int,default=FPS)
    args.add_argument('--crf',type=int,default=15)
    args.add_argument('--video-only',action='store_true',help='Encode a silent picture segment for later assembly')
    args.add_argument('--preset',choices=['fast','medium'],default='fast')
    args.add_argument('--start',type=int,default=0)
    args.add_argument('--end',type=int,default=0)
    a=args.parse_args()
    if a.w<128 or a.w%16:args.error('The width must be at least 128 and divisible by 16.')
    if not a.b and a.w%32:args.error('A YUV 4:2:0 movie width must be divisible by 32.')
    if a.fps<=0 or a.fps>120:args.error('Unsupported frame rate')
    count=round(DURATION*a.fps)
    if not 0<=a.start<(a.end or count)<=count:args.error('Bad frame interval')
    S=Studio(a.w,a.q)
    prepare_stage(S)
    prepare_resonator(S)
    if a.b:
        for b in a.b:
            data=photo(S,b*T,a.n or 1)
            S.still(data,F/f'{a.prefix}{b:g}.png')
            print(b,guard.report(ROOT),flush=True)
    else:
        film(S,ROOT/a.o,a.start,a.end or count,a.fps,a.crf,a.n,a.video_only,a.preset)

