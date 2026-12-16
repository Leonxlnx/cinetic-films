"""Tiny diagnostic for deciding sample quality on CPU. Run through queue."""
import time
from optics import *
import optics,dawn,handset,cinema
from reel import board_frames
import search
FAST=sk.Canvas.kFast_SrcRectConstraint
STRICT=sk.Canvas.kStrict_SrcRectConstraint
CLOSE=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kNearest)
def run():
    print(guard.report(ROOT),flush=True)
    t0=time.perf_counter()
    p=Camera(1920)
    im=original(105)
    print('load',time.perf_counter()-t0,flush=True)
    src=R(30,8,4577,2574.5625)
    dst=R(0,0,1920,1080)
    def test(name,fn,n=3):
        t=time.perf_counter()
        for i in range(n):fn()
        print(f'{name} {(time.perf_counter()-t)*1000/n:.3f}ms',flush=True)
    for name,q,constraint in [
        ('strict mm',SMOOTH,STRICT),
        ('strict bi',LINEAR,STRICT),
        ('fast mm',SMOOTH,FAST),
        ('fast close',CLOSE,FAST),
        ('fast bi',LINEAR,FAST)]:
        test(name,lambda:p.c.drawImageRect(im,src,dst,q,None,constraint))
    test('toarray',p.rgb)
    pose=handset.Pose(.65,968,528,-4,-6,1)
    test('hardware',lambda:handset.metal(p,pose),1)
    cam=dawn.motion(.86)
    for name,sampling in [('mipmap',SMOOTH),('bilinear',LINEAR)]:
        dawn.SMOOTH=sampling
        test(name+' far',lambda:dawn.mesh(p,dawn.horizon(),cam,im),1)
        test(name+' near',lambda:dawn.mesh(p,dawn.canopy(),cam,im,False,True),1)
        test(name+' compact',lambda:dawn.mesh(p,dawn.canopy(19),cam,im,False,True),1)
        with pose.plane(p):
            test(name+' perspective',lambda:dawn.mesh(p,dawn.canopy(19),cam,im,False,True),1)
    print('timing complete',time.perf_counter()-t0,flush=True)
if __name__=='__main__':
    board_frames(search,[0,8,24,44,55,64,69,76,88,107,117,127,136,157,191,223,240,251,259,272,298,321,353,368],'search',416,3,True)
    run()

