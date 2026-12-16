"""Compare shutter integration under the same exposure and camera."""
from render import draw
from sequence import *
def compare(width=768):
    cv.setNumThreads(1)
    e=Editorial(width)
    crops=[]
    for n,shutter in ((1,152.),(2,152.),(4,152.),(1,270.)):
        budget(ROOT)
        im=draw(e,None,94,n,shutter,FPS)
        crops.append(im[:139,104:-104].copy())
    out=np.concatenate(crops,axis=0)
    cv.imwrite(str(ROOT/'review'/'spokes-b.png'),cv.cvtColor(out,cv.COLOR_RGB2BGR))
    z=np.load(ROOT/'cache'/'cycle2.npz')
    vertices,idx=z['v0'],z['f0']
    pt=vertices[idx]
    rad=np.linalg.norm(pt[:,:,:2],axis=2).mean(axis=1)
    k=(pt[:,0,7]==1.)&(rad>210.)&(rad<263.)
    print('Materials near the nipples',np.unique(pt[k,0,6],return_counts=True),flush=True)
if __name__=='__main__':compare()
