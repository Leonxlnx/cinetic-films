"""Dry fit of the right earbud in the CAD case by surface-normal constrained registration."""
from core import *
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
a=np.load(ASSETS/'airpods.npz')
def unique(i):
    f=a['part'+str(i)]
    return np.unique(f,axis=0)
ear=unique(1)
ear=ear[(ear[:,8]==1)|(ear[:,8]==7)|(ear[:,8]==5)]
pivot=np.array([1.867,1.19,-.107])
bud=ear[:,:3].astype('f8')-pivot
body=unique(2);lid=unique(3)
m=case(T(),0.)[3]
lid[:,:3]=lid[:,:3]@m[:3,:3].T+m[:3,3]
lid[:,3:6]=lid[:,3:6]@m[:3,:3].T
casewall=np.vstack([body,lid])
casewall=casewall[(casewall[:,8]==16)&(casewall[:,0]>-.02)&(casewall[:,0]<2.91)&(casewall[:,1]>-2.58)&(casewall[:,1]<1.1)&(abs(casewall[:,2])<.957)]
xyz=casewall[:,:3]
n=casewall[:,3:6]
tree=cKDTree(xyz)
def rot(rx,ry,rz):
    a,b,c=np.radians([rx,ry,rz])
    X=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
    Y=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
    Z=np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])
    return Z@X@Y
def fit(k,stride=17,log=False):
    x,y,z,rx,ry,rz=k
    p=bud[::stride]@rot(rx,ry,rz).T+[x,y,z]
    d,idx=tree.query(p)
    v=p-xyz[idx]
    dd=(v*n[idx]).sum(1)
    if log:
        print('Distance quartiles',np.quantile(dd,[0.,.01,.05,.1,.25,.5,.75,.9,1.]),'outside',sum(dd<-.01)/len(dd))
    return np.r_[np.minimum(.0,dd-.008),np.minimum(.0,p[:,0]-.115),.09*(x-2.),.29*(y+2.118),.22*(z-.5)]
k=np.array([2.037,-2.14,.47,-17.,-57.,-18.])
for stride in [23,5,1]:
    budget(HERE)
    o=least_squares(fit,k,args=(stride,),max_nfev=24,gtol=.00005,diff_step=.0001)
    k=o.x
    print(stride,k,o.cost,flush=True)
    fit(k,stride,True)
