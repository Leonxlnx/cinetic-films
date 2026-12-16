"""Alternative finish cameras for the editorial round.
The current finish sits at (-568.402, -186.458, 2757.54). These are measured metres.
"""
from sequence import *
from flight import Crane
from trace import analyze
from prep import C
import argparse
NEAR=[
 [70.,34.,-156.,2917.,-138.,153.,2586.,36.,-11.,10.3],
 [72.1,-66.,-236.,2997.,-242.,76.,2612.,34.,-7.,10.],
 [74.,-467.,-347.,3070.,-305.,50.,2660.,37.,-2.,10.],
 [76.4,-684.,-335.,3016.,-320.,82.,2700.,38.,3.,10.],
 [78.6,-746.,-307.,2974.,-394.,70.,2738.,37.5,7.,10.],
 [80.1,-737.,-301.,2919.,-452.,-70.,2744.,38.,1.,10.],
 [81.35,-715.,-274.,2892.,-544.,-153.,2758.,40.,-5.,10.],
 [82.,-734.,-286.,2905.,-535.,-150.,2762.,42.,-5.,10.],
 [82.5,-803.,-325.,2978.,-507.,-135.,2764.,46.,-4.,10.],
 [83.1,-976.,-410.,3132.,-429.,-55.,2774.,47.,-3.,10.6],
 [83.8,-1169.,-516.,3302.,-284.,118.,2793.,41.,-4.,11.5],
 [85.,-1330.,-639.,3372.,-224.,243.,2822.,38.,-5.,12.],
 [90.,-1546.,-626.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
CREST=[
 [70.,34.,-156.,2917.,-138.,153.,2586.,36.,-11.,10.3],
 [72.1,-66.,-236.,2997.,-242.,76.,2612.,34.,-7.,10.],
 [74.,-292.,-426.,3004.,-316.,33.,2670.,37.,3.,10.],
 [76.7,-591.,-359.,2984.,-379.,61.,2701.,35.,10.,10.],
 [78.4,-699.,-281.,2921.,-404.,45.,2733.,36.,5.,10.],
 [79.7,-718.,-253.,2863.,-443.,-30.,2758.,34.5,-2.,10.],
 [81.1,-718.,-251.,2812.,-510.,-119.,2772.,33.,-5.8,10.],
 [81.9,-742.,-267.,2814.,-533.,-169.,2784.,34.,-6.,10.],
 [82.4,-787.,-289.,2884.,-526.,-156.,2793.,37.5,-3.,10.],
 [83.2,-1030.,-380.,3158.,-425.,-22.,2794.,44.,-1.,10.6],
 [84.2,-1250.,-508.,3320.,-258.,171.,2800.,41.,-3.,11.6],
 [85.6,-1398.,-599.,3372.,-195.,273.,2838.,37.,-5.,12.],
 [90.,-1518.,-637.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
class Study(Editorial):
    def use(self,variant):
        self.variant=variant
        self.lens=[None,Crane(NEAR),Crane(CREST)][variant]
    def camera(self,b):
        base=super().camera(b)
        if b<70. or self.variant==0:return base
        new=self.lens.at(b,base.distance)
        k=smooth(b,72.3,74.8)
        return blendCam(base,new,k)
def test(looks=False):
    if looks:
        cv.setNumThreads(1)
        e=Study(512,quality=1)
    else:
        e=Study.__new__(Study)
        e.makeRoute(np.load(C/'registration.npy'))
        e.phone_horizon=True
    beats=(74.2,76.8,78.68,79.7,80.8,81.79,82.47,83.5,85.)
    out=np.zeros((len(beats)*216,3*384,3),'uint8')
    for v in range(3):
        e.use(v)
        print('Version',v,flush=True)
        analyze(e,70.,82.3,False)
        if looks:
            for i,b in enumerate(beats):
                budget(ROOT)
                cam=e.camera(b)
                cam.locator=17.6
                cam.finish=smooth(b,81.97,82.64)
                image=e.alps.frame(cam,b*BEAT)
                out[i*216:(i+1)*216,v*384:(v+1)*384]=cv.resize(image,(384,216),interpolation=cv.INTER_AREA)
    if looks:cv.imwrite(str(ROOT/'review'/'summit-a.jpg'),cv.cvtColor(out,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--look',action='store_true')
    test(p.parse_args().look)
