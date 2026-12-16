from concert import *
import argparse,time
def frame(book,b,samples,plan=layout,schedule=state):
    s=book.s;s.start()
    for j in range(samples):
        shift=(j+.5)/samples-.5
        jitter=(shift,(.618*(j+1))%1.-.5) if samples>1 else (0.,0.)
        book.sample(b+shift*.36/(FPS*BEAT),jitter,1./samples,plan,schedule)
    return s.rgb(round(b*FPS*BEAT))
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=768,type=int)
    args.add_argument('-b',nargs='+',type=float,default=[0.,.24,.55,1.0,1.65,1.91,2.18,2.47,2.82,3.,3.5,4.,4.44,4.68,5.25,5.75,6.2,6.7,7.2,7.56])
    args.add_argument('-n',default=2,type=int)
    args.add_argument('--tag',default='slice')
    args.add_argument('--plan',default='layout')
    args.add_argument('--schedule',default='state')
    a=args.parse_args()
    t=time.monotonic()
    studio=Studio(a.w);book=Sheet(studio)
    print('Setup',time.monotonic()-t,flush=True)
    for b in a.b:
        guard.budget(ROOT)
        t=time.monotonic()
        rgb=frame(book,b,a.n,globals()[a.plan],globals()[a.schedule])
        name=F/f'{a.tag}{b:g}.png'
        cv.imwrite(str(name),rgb[:,:,::-1])
        print(name.name,time.monotonic()-t,flush=True)
