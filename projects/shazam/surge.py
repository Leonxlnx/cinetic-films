from stage import *
from rhythm import storm,glazed
from journey import pass_through
def hold(studio,b):
    warm=b>=0.
    letters=[]
    size=1.48 if warm else 1.65
    for i,(layer,x,y,w,h,span) in enumerate(studio.layouts[int(warm)]):
        lift=.054*sin(2*b-i)
        pos=(x*size,(y+.478)*size+lift,.12*cos(i*1.6+b*.9))
        angle=(6.*sin(b-i*1.38),5.*sin(b*.74+i),3.*sin(2*b-i))
        letters.append(Glyph(layer,pos,angle,(size,size,size)))
    camera=(1.68*sin(b),1.08+.83*sin(1.7*b),4.4 if warm else 3.8)
    return Scene(b*BEAT,float(warm),camera,(0.,.70,0.),68.,letters,roll=3.*cos(b),splash=.74)
def test(studio,b,n=1,fn=hold):
    studio.start()
    for i in range(n):
        jitter=((i+.5)/n-.5,((i+.5)*.618)%1.-.5) if n>1 else (0.,0.)
        studio.sub(fn(studio,b),1./n,jitter)
    return studio.rgb(round(b*BEAT*FPS))
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('-w',default=768,type=int)
    parser.add_argument('-b',nargs='+',type=float,default=[-3.1,-2.,0.,1.4])
    parser.add_argument('-n',default=1,type=int)
    parser.add_argument('--tag',default='tide')
    parser.add_argument('--take',default='hold')
    args=parser.parse_args()
    t=time.monotonic()
    studio=Studio(args.w)
    print('Setup',time.monotonic()-t,flush=True)
    print(studio.layouts,flush=True)
    for b in args.b:
        guard.budget(ROOT)
        t=time.monotonic()
        rgb=test(studio,b,args.n,globals()[args.take])
        path=F/f'{args.tag}{b:g}.png'
        cv.imwrite(str(path),rgb[:,:,::-1])
        print(path,time.monotonic()-t,flush=True)

