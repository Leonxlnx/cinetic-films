"""Produce a contact sheet, a single frame, a shot probe, or the full 60 fps film."""
from cut import *
import subprocess as sp
import argparse,time
from PIL import ImageDraw

def contact(film,beatsby,name):
    w=400;h=225;n=4
    board=Image.new('RGB',(n*(w+8)+8,math.ceil(len(beatsby)/n)*(h+28)+8),(15,15,16))
    pen=ImageDraw.Draw(board)
    for i,b in enumerate(beatsby):
        budget(HERE)
        f=film.frame(b*BEAT)
        image=Image.fromarray(np.ascontiguousarray(f))
        x=(i%n)*(w+8)+8;y=(i//n)*(h+28)+8
        board.paste(image.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x,y+h+4),f'{b:04.1f}            {b*BEAT:05.2f}s            f{round(b*BEAT*FPS):04d}',fill=(208,208,208))
    board.save(HERE/name,quality=95)
def render(film,args):
    w,h=film.lens.size
    start=args.first;stop=args.stop or LENGTH
    out=HERE/args.out
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',f'{FPS}/{args.stride}','-i','pipe:0']
    if args.sound:cmd+=['-ss',str(start/FPS),'-i',str(HERE/args.sound),'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k','-ar','48000','-t',str((stop-start)/FPS)]
    cmd+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1','-codec:v','libx264','-preset','fast','-threads','5','-crf',str(args.crf),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
    proc=sp.Popen(cmd,stdin=sp.PIPE)
    timer=time.monotonic()
    until=getattr(args,'until',0.)
    samples=getattr(args,'temporal',1)
    last=start
    try:
        for i in range(start,stop,args.stride):
            budget(HERE)
            f=film.frame(i/FPS) if samples==1 else film.frame(i/FPS,samples)
            proc.stdin.write(np.ascontiguousarray(f))
            last=min(stop,i+args.stride)
            if (i-start)%180==0:
                dt=time.monotonic()-timer
                print(f'f{i} / {stop}  {(i+args.stride-start)/args.stride/max(.001,dt):.1f} fps {report(HERE)}',flush=True)
            if until and time.monotonic()>=until:break
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg encode failed')
    return last
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--temporal',type=int,default=1)
    p.add_argument('--board')
    p.add_argument('--beats',type=float,nargs='+')
    p.add_argument('--first',type=int,default=0)
    p.add_argument('--stop',type=int)
    p.add_argument('--stride',type=int,default=1)
    p.add_argument('--out',default='picture.mp4')
    p.add_argument('--sound')
    p.add_argument('--crf',type=int,default=15)
    a=p.parse_args()
    f=Film(a.width,a.samples)
    if a.board:
        contact(f,a.beats or [0.,1.9,3.9,4.1,5.4,7.8,8.35,10.8,12.7,13.95,14.2,16.3,18.8,20.,20.7,21.7,21.99,22.,23.4,25.9,28.1,30.5,31.99,32.01,33.6,35.6,38.,39.96,40.,43.,46.,47.91,48.1,50.,51.92,52.1,54.,55.99,56.,59.,62.,63.9,64.,67.1,69.8,71.8,72.,74.6,76.5,77.8,78.5,79.7,79.99,80.,81.2,85.9],a.board)
    elif a.beats:
        for t in a.beats:
            budget(HERE)
            Image.fromarray(np.ascontiguousarray(f.frame(t*BEAT))).save(CHECK/f'beat{t:g}.png')
    else:render(f,a)
