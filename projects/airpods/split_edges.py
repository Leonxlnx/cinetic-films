"""Verify shared edge midpoints on Apple's subdivided model.

Cubic tangents are independent at a split normal. Unify only edge positions
when the two original ends are identical. UVs, hard edges, face count and
authored normals remain independent on either side of the joint.
"""
from core import *

SMOOTH=(0,1,2,3,5,6,7,10,12,15,16)
def edge_data(a):
    keep=np.isin(a[:,8],SMOOTH)
    idx=np.flatnonzero(keep).reshape(-1,12)
    assert np.array_equal(a[idx[:,1]],a[idx[:,5]])
    assert np.array_equal(a[idx[:,4]],a[idx[:,8]])
    assert np.array_equal(a[idx[:,2]],a[idx[:,7]])
    # Once per directed half-edge. The unsubdivided edges mark places
    # where a straight line is necessary to preserve a closed surface.
    side=np.vstack((idx[:,[0,3,1,5,9]],idx[:,[3,6,4,8,10]],idx[:,[6,0,2,7,11]]))
    coarse=np.flatnonzero(~keep).reshape(-1,3)
    free=np.vstack([coarse[:,[i,(i+1)%3]] for i in [0,1,2]])
    edges=np.vstack((side[:,:2],free))
    q=a[edges,:3]
    assert np.max(abs(q))<4.99
    quant=np.rint(q*100000.).astype(np.int64)
    ids=(quant[:,:,0]+500000)*1000000000000+(quant[:,:,1]+500000)*1000000+quant[:,:,2]+500000
    token=np.ascontiguousarray(np.sort(ids,axis=1)).view('V16').ravel()
    sort=np.argsort(token)
    first=np.r_[True,token[sort[1:]]!=token[sort[:-1]]]
    group=np.empty(len(sort),np.int32)
    group[sort]=np.cumsum(first)-1
    return side,free,group

def paired(a,debug=False):
    side,coarse,key=edge_data(a)
    k=key[:len(side)];m=key[len(side):]
    counts=np.bincount(key)
    coarse_mask=np.bincount(m,minlength=len(counts))>0
    p=a[side[:,2],:3]
    center=np.empty((len(counts),3),'f4')
    for axis in range(3):
        center[:,axis]=np.bincount(k,weights=p[:,axis],minlength=len(counts))/counts
    if len(m):
        center[m]=(a[coarse[:,0],:3]+a[coarse[:,1],:3])*.5
    movement=np.linalg.norm(p-center[k],axis=1)
    mismatch=movement>5.e-6
    if debug:
        print('Half edges',len(side),'adjustments',int(mismatch.sum()),'straight',int(coarse_mask[k][mismatch].sum()),
              'peak micron',round(float(movement.max())*1e4,4))
    indices=side[mismatch,2:].ravel().astype('i4')
    return indices,np.ascontiguousarray(np.repeat(center[k[mismatch]],3,axis=0),dtype='f4')

def joined(a):
    indices,coordinates=paired(a)
    a[indices,:3]=coordinates
    return a

if __name__=='__main__':
    with np.load(ASSETS/'airpods.npz') as data:
        for i in range(4):
            budget(HERE)
            a=data[f'part{i}']
            print('Part',i,flush=True)
            indices,coordinates=paired(a,True)
            print('Moved points',len(indices),flush=True)
