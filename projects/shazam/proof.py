from journey import *
from rhythm import storm,glazed
import time,subprocess as sp,argparse
def encode(path,w,h,audio,crf=16):
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-filter_threads','2',
         '-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgb24','-r','60','-i','-', '-i',str(audio),
         '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','288k','-ar','48000','-ac','2',
         '-vf','vflip,scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1',
         '-c:v','libx264','-preset','veryfast','-threads:v','4','-crf',str(crf),'-fps_mode','passthrough',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-movflags','+faststart',str(path)]
    return sp.Popen(cmd,stdin=sp.PIPE)
def review(studio,start,n,file,take=pass_through,samples=3):
    from score import excerpt
    wav=file.with_suffix('.wav')
    excerpt(start,n,wav,take.__name__)
    proc=encode(file,studio.w,studio.h,wav)
    before=time.monotonic()
    try:
        for i in range(n):
            guard.budget(ROOT)
            b=start+i/(BEAT*FPS)
            camera=take
            t=samples+(2 if -2.37<b<-.91 else 0)
            studio.start()
            for j in range(t):
                shutter=.42
                shift=(j+.5)/t-.5
                q=b+shift*shutter/(BEAT*FPS)
                shot=camera(studio,q)
                studio.sub(shot,1./t,(shift,((j+1)*.618)%1.-.5))
            frame=studio.finish(i)
            proc.stdin.write(frame)
            if i%60==0:print(file.name,i,'/',n,round(time.monotonic()-before,2),flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encode')
    print(file,round(time.monotonic()-before,2),flush=True)
def board(path,start,n):
    movie=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
    w=320;h=w*9//16
    img=np.zeros((6*(h+20),4*w,3),'u1')
    pos=0
    for i,b in enumerate(np.linspace(start+.12,start+n/(BEAT*FPS)-.20,24)):
        f=round((b-start)*BEAT*FPS)
        while pos<f:movie.grab();pos+=1
        ok,frame=movie.read();pos+=1
        x=i%4*w;y=i//4*(h+20)
        img[y:y+h,x:x+w]=cv.resize(frame,(w,h),interpolation=cv.INTER_AREA)
        cv.putText(img,f'{f}    /   {b:+.2f}',(x+6,y+h+14),cv.FONT_HERSHEY_DUPLEX,.445,(148,200,249),1,cv.LINE_AA)
    cv.imwrite(str(F/f'{path.stem}.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=832,type=int)
    args.add_argument('-n',default=3,type=int)
    args.add_argument('--tag',default='turn1')
    args.add_argument('--take',default='pass_through')
    o=args.parse_args()
    file=C/f'{o.tag}.mp4'
    studio=Studio(o.w)
    n=round(16*BEAT*FPS)
    review(studio,-8.,n,file,globals()[o.take],o.n)
    board(file,-8.,n)

