from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from director import *
import argparse
def score(samples):
    from reedy import firstcut,save
    return save(C/'teaser.wav',firstcut(samples))
def render(options):
    s=Journey(options.width)
    end=frame(options.end)
    score(end*800)
    for k in options.looks:
        s.look=float(k)
        label=options.tag+'_'+str(k)
        out=C/(label+'.mp4')
        stream=encode(C/'clip.mp4',s.w,s.h,crf=15.3,preset='veryfast')
        print(label,flush=True)
        start=time.monotonic()
        try:
            for f in range(end):
                b=beat(f)
                n=options.n
                if b<.6 or b>2.65 and b<4.:n+=2
                if 7.93<b<9.5 or 11.63<b<12.83:n=1
                if 10.1<b<11.38 or 17.1<b<18.77 or 27.5<b<29.35:n+=2
                stream.stdin.write(s.frame(f,n))
                if f%72==0:
                    guard.budget(C,10)
                    print(f,round(time.monotonic()-start,1),flush=True)
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError('video encoder')
        sp.run(['ffmpeg','-loglevel','error','-y','-threads','2','-i',str(C/'clip.mp4'),'-i',str(C/'teaser.wav'),'-c:v','copy','-c:a','aac','-b:a','216k','-movflags','+faststart+write_colr',str(out)],check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',default='scan')
    p.add_argument('--looks',default='1')
    p.add_argument('--width',type=int,default=960)
    p.add_argument('--end',type=float,default=33.74)
    p.add_argument('--n',type=int,default=4)
    render(p.parse_args())
