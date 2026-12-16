from liquid import *
from proof import encode,board
def accent(score):
    from score import db,window,dial,read,band,shore
    local=score.t+32.
    def strike(action,source,b,vol,pan=0.,speed=1.,**opts):
        score.place(action,source,b-32.,vol,pan=pan,speed=speed,**opts)
    # Start when the guitar and snare meet. The groove stays out in front.
    fog=dial(local,11.43,14.18,19.24)
    shade=band(score.x,142.,1930.)
    score.x=score.x*(1.-fog[:,None]*.791)+shade*(fog[:,None]*.616)
    score.x*=db(-4.11*fog[:,None])
    surf=shore(33.15,score.num)
    water=band(surf,515.,9110.)
    water/=max(np.sqrt(np.mean(water[:round(13.84*BEAT*RATE)]**2)),1.e-6)
    spray=.82*dial(local,-.23,.36,1.8)+.39*dial(local,1.73,2.13,2.45)+.47*dial(local,3.83,4.14,4.48)
    spray+=.27*dial(local,4.82,5.25,5.71)+.99*dial(local,6.43,7.15,8.52)
    spray+=.72*dial(local,10.22,10.67,11.33)+.45*dial(local,13.07,13.64,14.32)
    score.x+=water*(db(-31.5)*spray)[:,None]
    for k in range(7):
        strike('Glass locks','tick_001',.139+.072*k,-26.2,-.63+.21*k,.77+k*.064)
    strike('Last pane','glass_002',.62,-25.,.48,1.017)
    for k in range(13):
        u=(k-6)/6.
        strike('Print turns','switch_00'+str(1+k%3),2.073+.285*u,-30.,.74*u,.849+.051*k,room=.082)
        strike('Face catches','tick_002',2.24+.285*u,-27.,.67*u,.66+.059*k,room=.077)
        strike('Hinge','toggle_00'+str(1+k%3),4.068+.18*u*u,-30.8,.74*u,.73+.049*k,room=.079)
        strike('Amber light','glass_003',4.263+.18*u*u,-35.,.61*u,.56+.064*k)
        strike('Window opens','scroll_003',7.044-.18*u,-33.,.53*u,.74+.032*k)
    strike('Catch','pluck_001',2.34,-21.,.19,.783)
    strike('Turn','bong_001',4.,-23.,0.,.49)
    strike('Sunrise','glass_002',5.175,-22.,.375,1.17)
    strike('Wave','scratch_004',6.73,-25.,-.32,.38)
    strike('First bead','drop_002',7.17,-22.,.09,.61)
    strike('Surface slides','drop_004',8.731,-19.,.18,.66)
    strike('Surface slides','pluck_002',8.749,-23.,-.27,.82)
    strike('Change of colour','drop_002',10.58,-21.,.3,.51)
    strike('Question mark','drop_003',10.914,-18.,.51,.91)
    strike('Question mark','glass_002',11.,-24.,.54,1.311)
    strike('Dot separates','bong_001',13.111,-23.,.29,.336)
    strike('Dot separates','drop_004',13.183,-20.,.21,.57)
    for j,(b,x) in enumerate([(7.44,-.64),(7.96,-.227),(8.83,-.57),(9.16,.091),(9.63,-.34),(11.31,.259),(11.82,.142)]):
        strike('Runoff','drop_00'+str([3,1,1,2,1,3,1][j]),b+.326,-25.5,x,1.22+.19*(j%3))
def sound(n,file):
    from score import Score,db
    music=Score(n,-32.)
    music.bed();accent(music)
    music.x*=db(3.2)
    music.finish(file)
class Window:
    def __init__(self,s):
        self.s=s
        self.print=Sheet(self.s)
        self.wet=Wet(self.s,self.print.strip)
    def sample(self,b,jitter,weight):
        if b<7.64:
            self.print.sample(b,jitter,weight,curtain,concert,self.wet if b>6.322 else None)
        else:
            self.wet.sample(b,jitter,weight)
    def frame(self,f,n=3):
        s=self.s
        s.start()
        b=f/(FPS*BEAT)
        for j in range(n):
            shift=(j+.5)/n-.5
            m=b+shift*.473/(FPS*BEAT)
            self.sample(m,(shift,(.618*(j+1))%1.-.5),1./n)
        return s.finish(f)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=864,type=int)
    args.add_argument('-n',default=3,type=int)
    args.add_argument('-b',nargs='*',type=float)
    args.add_argument('--tag',default='print1')
    args.add_argument('--end',default=13.834,type=float)
    a=args.parse_args()
    path=C/f'{a.tag}.mp4'
    wav=path.with_suffix('.wav')
    s=Studio(a.w);window=Window(s)
    if a.b:
        for b in a.b:
            guard.budget(ROOT)
            f=round(b*BEAT*FPS)
            buf=window.frame(f,a.n)
            frame=np.frombuffer(buf,'u1').reshape(s.h,s.w,3)[::-1,::,::-1]
            cv.imwrite(str(F/f'{a.tag}{b:g}.png'),frame)
    else:
        n=round(a.end*BEAT*FPS)
        sound(n,wav)
        proc=encode(path,s.w,s.h,wav)
        t=time.monotonic()
        try:
            for i in range(n):
                guard.budget(ROOT)
                proc.stdin.write(window.frame(i,a.n))
                if i%60==0:print(path.name,i,'/',n,round(time.monotonic()-t,2),flush=True)
        finally:
            proc.stdin.close()
            if proc.wait():raise RuntimeError('encode')
        print(path.name,round(time.monotonic()-t,2),flush=True)
        board(path,0.,n)

