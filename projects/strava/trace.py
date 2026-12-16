"""Numerical review of the Flyover path independent of the GPU.
Tests for terrain occlusions, projection scale and sudden camera impulses.
"""
from sequence import *
from prep import C
import argparse
def setup():
    e=Editorial.__new__(Editorial)
    e.phone_horizon=True
    path=C/'registration.npy'
    if not path.exists():path=C/'route.npy'
    e.makeRoute(np.load(path))
    return e
def sample(e,b):
    cam=e.camera(b)
    def eye():return np.array(cam.eye)
    d=np.clip(cam.distance,0.,24649.9999)
    i=int(d)
    pilot=e.route[i]*(i+1.-d)+e.route[i+1]*(d-i)
    pix=cam.project(pilot)
    return np.concatenate([[b,d],eye(),np.array(cam.target),pilot,pix])
def unblock(table):
    z=np.load(C/'height.npy',mmap_mode='r')
    def groundAt(a):
        u=((a[...,0]+4000.)/2.5-.5).astype('float32')
        v=((5040.-a[...,1])/2.5-.5).astype('float32')
        return cv.remap(z,u,v,cv.INTER_LINEAR).astype('float32')/16.+768.
    seek=np.arange(.008,.994,.003)[None,:,None]
    target=table[:,None,8:11].copy()
    orig=table[:,None,2:5]
    target[:,:,2]=target[:,:,2]*.34+groundAt(target)*.66+.29
    ray=target+(orig-target)*seek
    terrain=groundAt(ray)
    if (C/'roofs.npy').exists():
        from lodges import atlas
        roof=np.load(C/'roofs.npy',mmap_mode='r')
        xy=atlas(ray).astype('float32')
        urban=cv.remap(roof,xy,None,cv.INTER_NEAREST)
        terrain=np.maximum(terrain,urban)
    clear=ray[...,2]-terrain
    return clear.min(axis=1)
def analyze(e,begin,end,verbose):
    fs=BEAT*60
    times=np.arange(begin,end,1./fs)
    records=np.stack([sample(e,b) for b in times])
    clear=unblock(records)
    px=records[:,11:]
    flow=np.gradient(px,axis=0)
    speed=np.linalg.norm(flow,axis=1)
    accel=np.linalg.norm(np.gradient(flow,axis=0),axis=1)
    motion=np.linalg.norm(np.gradient(records[:,2:5],axis=0),axis=1)
    def txt(i):
        b,d,x,y,z,X,Y,Z,a,c,h,u,v=records[i]
        print(f'{b:5.2f} {d:5.0f} eye{x:5.0f} {y:5.0f} {z:4.0f} target{X:5.0f} {Y:5.0f} {Z:4.0f} marker{u:5.0f} {v:4.0f} occ{clear[i]:6.2f} vel{speed[i]:5.1f} acc{accel[i]:5.1f} camera{motion[i]:5.1f}')
    if verbose:
        for i in np.arange(0,len(times),fs*1.).astype(int):txt(i)
    print(f'{begin:5.1f} to {end:5.1f} max speed {speed.max():4.1f}px/frame, min LOS {clear.min():.2f}m, acc {accel.max():4.1f} px/frame^2, x{px[:,0].min():4.0f}-{px[:,0].max():4.0f}, y{px[:,1].min():4.0f}-{px[:,1].max():4.0f}')
    if clear.min()<.25:txt(clear.argmin())
    if accel.max()>8:txt(accel.argmax())
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--all',action='store_true')
    a=p.parse_args()
    e=setup()
    for b0,b1 in [(36.,50.),(50.,57.),(57.,62.),(62.,66.),(70.,90.)]:
        analyze(e,b0,b1,a.all or b0==70.)
