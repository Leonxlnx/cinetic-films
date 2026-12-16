"""Dry motion fit for case entry. Distances are local model centimeters."""
from core import *
import argparse

PIVOT=vec(1.867,1.19,-.107)
def opening(r,slide,angle):
    return T(1.9081*r,-2.1106+slide,.4151)@Rz(r*(-17.208+angle))@Rx(-21.245+angle*.5)@Ry(r*(-46.69+angle*2.35))@T(-1.867*r,-1.19,.107)

def placement(m,variant):
    dx,dz=.78,.21
    if variant==0:
        k=m
    elif variant==1:
        k=s(m,.41,1.)
    elif variant==2:
        return T(1.456*m,0,-1.908*m)@opening(1,4.7*m,0.)
    elif variant==3:
        f=min(.213,m)
        return T(1.456*f,0,-1.908*f)@opening(1,4.7*m,0.)
    elif variant==5:
        from cut import approach
        return approach(1,m)
    else:
        f=min(.142,m)
        return T(1.456*f,0,-1.908*f)@opening(1,4.7*m,0.)
    return T(dx*k,0.,dz*k)@opening(1,4.7*m,23.*k)

def helmet():
    with np.load(ASSETS/'airpods.npz') as data:
        a=data['part1']
        a=a[(a[:,8]<8)]
        for y in np.arange(1.14,2.93,.19):
            v=a[(a[:,8]==7)&(abs(a[:,1]-y)<.036)]
            if not len(v):continue
            center=(v[:,:3].max(0)+v[:,:3].min(0))*.5
            w=(opening(1,0,0)@vec(*center,1.))[:3]
            print(round(y,2),len(v),center.round(3),w.round(3))
        return np.ascontiguousarray(a[::31,:3])

def occupied(q,data,i=2):
    extent=data['extent'][i];center=data['center'][i];v=data['grid'][i-2]
    grid=np.array(v.shape[::-1],dtype='f4')
    uv=((q-center)/extent+.5)*grid
    inside=((uv>=0.)&(uv<grid)).all(1)
    x,y,z=uv[inside].astype(int).T
    cover=v[z,y,x]
    count=int((cover>=254).sum())
    return count,q[inside][cover>=254]

def main():
    a=helmet()
    with np.load(HERE/'presence-b.npz') as z:
        data=dict(extent=z['extent'],center=z['center'],grid=[z['part2'][:,:,:,3],z['part3'][:,:,:,3]])
    print('motion existing body/lid    delayed body/lid   axis body/lid   cap21 body/lid   cap14 body/lid')
    for m in np.arange(.75,-.0001,-.05):
        budget(HERE)
        values=[]
        for i in [0,1,2,3,4,5]:
            pose=placement(m,i)
            q=a@pose[:3,:3].T+pose[:3,3]
            solid,pts=occupied(q,data)
            roof,top=occupied(q,data,3)
            values.extend((solid,roof))
        print(f'{m:4.2f}',*values)
    for r in np.arange(.0,1.01,.10):
        pose=np.linalg.inv(case(T(),1.-r)[3])@placement(0.,0)
        q=a@pose[:3,:3].T+pose[:3,3]
        count,_=occupied(q,data,3)
        print(f'{r:.1f} roof',count)
if __name__=='__main__':main()
