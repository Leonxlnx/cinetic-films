"""Frame-absolute camera and music assembly."""
from record import master,TOTAL
from canal import Canals,current,APP
from rhythm import glazed
from premiere import Window
from proof import encode,board
from paths import *
from stage import Studio
from jacket import Jacket,HOME
from last import Closing,finish,AXIS
import argparse,time
class Sequence:
    def __init__(self,width=864):
        self.s=Studio(width)
        self.window=Window(self.s)
        self.phone=Canals(self.s,self.window.print.strip)
        self.result=Jacket(self.s)
        self.history=Closing(self.s,self.result.cover,self.window.print.strip)
    def sample(self,b,jitter,w):
        s=self.s
        if b<APP:
            self.window.sample(b,jitter,w)
        elif b<24.:
            self.phone.sample(b,jitter,w,current)
        elif b<39.:
            s.sub(glazed(s,b-32.),w,jitter)
        elif b<HOME:
            self.result.sample(b,jitter,w)
        else:
            self.history.sample(b,jitter,w,finish)
    def camera(self,f,samples):
        b=f/(BEAT*FPS)
        shutter=.455 if b<APP else .416
        n=samples
        if 29.63<b<31.09:n+=2
        if 13.95<b<14.42:n+=3
        if 39.25<b<41.36:n+=3
        if 48.16<b<51.746:n+=3
        if 53.698<b<54.444:n+=2
        if 56.283<b<57.05 or 58.86<b<59.667 or 60.751<b<61.794:n+=4
        if 65.135<b<65.435 or 68.232<b<69.21 or 75.21<b<76.337:n+=2
        self.s.start()
        for j in range(n):
            x=(j+.5)/n-.5
            m=b+x*shutter/(FPS*BEAT)
            self.sample(m,(x,(.61803398875*(j+1))%1.-.5),1./n)
        return self.s.finish(f)
def proxy(seq,name,first,last,samples):
    path=C/f'{name}.mp4'
    wav=path.with_suffix('.wav')
    s=seq.s
    master(wav,last)
    if first>0:
        import soundfile as sf
        x,r=sf.read(wav)
        sf.write(wav,x[first*800:],r,subtype='PCM_24')
    proc=encode(path,s.w,s.h,wav)
    begin=time.monotonic()
    try:
        for i in range(first,last):
            guard.budget(ROOT)
            proc.stdin.write(seq.camera(i,samples))
            if i%90==0:print(path.name,i,'/',last,round(time.monotonic()-begin,3),flush=True)
    finally:
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encode')
    print(path,round(time.monotonic()-begin,3),flush=True)
    board(path,first/(FPS*BEAT),last-first)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=864,type=int)
    args.add_argument('-n',default=3,type=int)
    args.add_argument('-b',nargs='*',type=float)
    args.add_argument('--tag',default='act1')
    args.add_argument('--start',default=.0,type=float)
    args.add_argument('--end',default=84.,type=float)
    a=args.parse_args()
    seq=Sequence(a.w);s=seq.s
    if a.b:
        for b in a.b:
            guard.budget(ROOT)
            f=round(b*BEAT*FPS)
            buf=seq.camera(f,a.n)
            frame=np.frombuffer(buf,'u1').reshape(s.h,s.w,3)[::-1,::,::-1]
            cv.imwrite(str(F/f'{a.tag}{b:g}.png'),frame)
    else:
        proxy(seq,a.tag,round(a.start*BEAT*FPS),round(a.end*BEAT*FPS),a.n)

