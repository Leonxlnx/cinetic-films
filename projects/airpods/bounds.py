"""Project the moving geometry and flag inadvertent framing and height issues.

Uses the same model-space points and transforms as the camera. Preview mode
samples the dense buffers. --full uses every mesh vertex and triangle corner.
"""
from cut import *
from scorestage import glide,avenue,PARK
import argparse

def bounds(full=False):
    with np.load(ASSETS/'airpods.npz') as data:
        return [np.ascontiguousarray(data[f'part{i}'][::1 if full else 111,:3]) for i in range(4)]

def measured(points,poses,h,d,view=None):
    if view is None:view=T(0,0,-d)
    xys=[];ymin=[];tops=[]
    for i,m in poses.items():
        local=points[i]@m[:3,:3].T+m[:3,3]
        ymin.append(np.min(local[:,1]))
        eye=local@view[:3,:3].T+view[:3,3]
        pro=eye[:,:2]*(d/np.maximum(.05,-eye[:,2]))[:,None]
        xys.append(pro)
        tops.append(np.max(pro[:,1]))
    xy=np.concatenate(xys)
    x0,y0=np.min(xy,axis=0)
    x1,y1=np.max(xy,axis=0)
    return (50.-100.*x1*9/16/h,50.-100.*abs(x0)*9/16/h,
            50.-100.*y1/h,50.+100.*y0/h,min(ymin),.5*(y0+y1),(y1-y0)/.84,
            np.argmin(tops),np.argmax(tops))

def run(args):
    points=bounds(args.full)
    for name in ['reservoir','duet','case']:
        print(name)
        print('beat   right   left    top    bot minY offset    h*   actual')
        start,stop={'reservoir':(48.,56.),'duet':(56.,62.),'case':(72.,81.5)}[name]
        for b in np.arange(start,stop,args.step):
            budget(HERE)
            if name=='case':
                h,d,m,*_=closing(b)
                view=None
            elif name=='reservoir':
                h,d,v=avenue(b)
                view=v@T(*PARK)
                m=glide(b)
            else:
                h=zoom(5.18,4.82,s(b,56.09,59.56))*zoom(1.,5.72/4.82,ease(b,61.1,66.11))
                d=16.
                view=None
                m=duet(b)
            r,l,t,k,y,offset,needed,low,high=measured(points,m,h,d,view)
            if name=='case' or min(r,l,t,k)<7.5 or y<.31 and name=='reservoir':
                print(f'{b:5.2f} {r:6.1f} {l:6.1f} {t:6.1f} {k:6.1f} {y:5.2f} {offset:6.2f} {needed:6.2f} {h:6.2f}')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--step',type=float,default=.25)
    p.add_argument('--full',action='store_true')
    run(p.parse_args())
