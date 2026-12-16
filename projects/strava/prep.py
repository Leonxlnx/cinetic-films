"""Bake metre-space terrain and radiometric data from open government sources."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image
import numpy as np
import cv2 as cv
cv.setNumThreads(2)
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
A=ROOT/'assets'
C=ROOT/'cache'
O=np.array([612000.,5154000.])
def elev(X,Y,h):
    return cv.remap(h,((X-608000)/2.5-.5).astype('float32'),((5159040-Y)/2.5-.5).astype('float32'),cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
def geobake():
    h=np.array(Image.open(A/'terrain.tif'))
    outer=np.load(A/'horizon.npy')
    # Soften the join over 180 m where the province survey ends.
    edges=(h>0).astype('uint8')
    interior=cv.distanceTransform(edges,cv.DIST_L2,3)
    mix=np.clip(interior/72,0.,1.)
    del edges,interior
    x=np.arange(h.shape[1],dtype='float32')
    u=((608000+2.5*(x+.5)-582400.)/61440.)*2047.
    v=((5184640.-5159040.+2.5*(x+.5))/61440.)*2047.
    for y0 in range(0,len(h),256):
        sl=slice(y0,y0+256)
        xx,yy=np.meshgrid(u,v[sl])
        b=cv.remap(outer,xx,yy,cv.INTER_CUBIC)
        h[sl]=h[sl]*mix[sl]+b*(1.-mix[sl])
    del mix
    # Match the province boundary into a coarser 61 km ring.
    H=h.copy()
    H=np.clip((H-768)*16,0,65535).astype('uint16')
    np.save(C/'height.npy',H)
    del H
    print('H',h.min(),h.max(),np.mean(h),flush=True)
    # A short AO estimate from valley depth at six radii.
    ao=np.zeros_like(h)
    for r in (2,4,8,16,32,64):
        z=cv.resize(h,(4096//r,)*2,interpolation=cv.INTER_AREA)
        z=cv.GaussianBlur(z,(9,9),1.2)
        depth=cv.resize(z,(4096,)*2,interpolation=cv.INTER_LINEAR)-h
        ao+=np.clip(depth/float(r*2.5),-.13,.5)
    np.save(C/'ao.npy',np.clip(216.-100.*ao,0,255).astype('uint8'))
    del ao
    pts=np.load(A/'ss38.npy')[:24651].astype('float64')
    z0=elev(pts[:,0],pts[:,1],h).ravel()
    z=gaussian_filter1d(z0,6.)
    # Use a preview distance of 24.65 km. Long-range elevation via surrounding DEM.
    finish=np.argmin(pts[:,0]<618200)
    zz=cv.remap(outer,((pts[:,0]-582400.)*2047/61440).astype('float32'),((5184640.-pts[:,1])*2047/61440.).astype('float32'),cv.INTER_CUBIC).ravel()
    t=np.clip((pts[:,0]-617700)/450,0,1)
    z=z*(1-t)+zz*t
    xyz=np.column_stack([pts-O,z])[::-1].copy()
    np.save(C/'route.npy',xyz.astype('float32'))
    delta=np.gradient(gaussian_filter1d(pts,4.,axis=0),axis=0)
    turn=abs(np.gradient(np.unwrap(np.arctan2(delta[:,1],delta[:,0]))))
    peaks=find_peaks(gaussian_filter1d(turn,13),distance=50,prominence=.024)[0]
    print('Hairpins:',len(peaks),peaks)
    print('Elevations:',xyz[::1000,2].round())
    print('Near summit:',xyz[-6500::500,:].round())
def prevtile(label):
    files=sorted(A.glob(label+'-*.jpg'))
    if len(files)<4:return
    n=int(round(len(files)**.5))
    result=np.empty((n*256,n*256,3),'uint8')
    for j,f in enumerate(files):
        y,x=divmod(j,n)
        result[y*256:y*256+256,x*256:x*256+256]=cv.resize(cv.imread(str(f)),(256,256),interpolation=cv.INTER_AREA)
    cv.imwrite(str(ROOT/'review'/f'{label}.jpg'),result)
if __name__=='__main__':
    budget(ROOT)
    geobake()
    for n in ('pass','outer'):prevtile(n)
