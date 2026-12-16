"""Shoot toward the light at the top and open out over the whole road."""
from sequence import *
from flight import Crane
from prep import C
from trace import analyze,sample,unblock
from summit import NEAR
PIVOT=[
 [70.,34.,-156.,2917.,-138.,153.,2586.,36.,-11.,10.3],
 [72.1,-66.,-236.,2997.,-242.,76.,2612.,34.,-7.,10.],
 [74.,-292.,-426.,3058.,-316.,33.,2670.,37.,3.,10.],
 [76.7,-544.,-487.,3082.,-379.,61.,2701.,36.,8.,10.],
 [78.4,-594.,-440.,3036.,-404.,45.,2733.,36.,5.,10.],
 [79.7,-596.,-364.,2940.,-453.,-55.,2751.,39.,-3.,10.],
 [80.5,-633.,-350.,2895.,-490.,-120.,2760.,42.,-6.,10.],
 [81.2,-685.,-307.,2857.,-520.,-162.,2772.,44.,-5.,10.],
 [82.,-795.,-291.,2840.,-539.,-161.,2800.,46.,-1.,10.],
 [82.42,-840.,-299.,2879.,-533.,-132.,2806.,47.,.0,10.],
 [83.23,-1053.,-384.,3158.,-425.,-22.,2794.,44.,-1.,10.6],
 [84.2,-1250.,-504.,3320.,-258.,171.,2800.,41.,-3.,11.6],
 [85.6,-1398.,-599.,3372.,-195.,273.,2838.,37.,-5.,12.],
 [90.,-1518.,-637.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
LOOP=[
 [70.,34.,-156.,2917.,-138.,153.,2586.,36.,-11.,10.3],
 [72.1,-66.,-236.,2997.,-242.,76.,2612.,34.,-7.,10.],
 [74.,-451.,-389.,3127.,-305.,50.,2660.,37.,-2.,10.],
 [76.4,-703.,-359.,3092.,-320.,82.,2700.,38.,3.,10.],
 [78.6,-796.,-345.,3033.,-394.,70.,2738.,37.5,7.,10.],
 [79.9,-815.,-308.,2998.,-452.,-62.,2745.,38.,4.,10.],
 [80.6,-795.,-277.,2924.,-489.,-126.,2765.,39.,-1.,10.],
 [81.35,-803.,-266.,2852.,-534.,-151.,2785.,42.,-3.,10.],
 [82.,-840.,-296.,2830.,-539.,-158.,2792.,44.,-4.,10.],
 [82.45,-877.,-312.,2863.,-522.,-127.,2799.,46.,-4.,10.],
 [83.23,-1053.,-384.,3158.,-425.,-22.,2794.,44.,-3.,10.6],
 [84.2,-1250.,-504.,3320.,-258.,171.,2800.,41.,-3.,11.6],
 [85.6,-1398.,-599.,3372.,-195.,273.,2838.,37.,-5.,12.],
 [90.,-1518.,-637.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
class Arrival(Editorial):
    def use(self,version):
        self.variation=version
        self.lens=[None,Crane(PIVOT),Crane(LOOP)][version]
    def camera(self,b):
        base=super().camera(b)
        if b<70. or self.variation==0:return base
        new=self.lens.at(b,base.distance)
        k=smooth(b,72.3,74.8)
        return blendCam(base,new,k)
def test(looks=False):
    if looks:
        cv.setNumThreads(1)
        e=Arrival(512,quality=1)
    else:
        e=Arrival.__new__(Arrival)
        e.makeRoute(np.load(C/'registration.npy'))
        e.phone_horizon=True
    beats=(76.8,78.68,79.7,80.8,81.79,82.08,82.61,83.5,85.)
    out=np.zeros((len(beats)*216,3*384,3),'uint8')
    for v in range(3):
        e.use(v)
        print('Version',v,flush=True)
        analyze(e,70.,82.3,False)
        if looks:
            for i,b in enumerate(beats):
                budget(ROOT)
                cam=e.camera(b)
                cam.locator=18.6
                cam.finish=smooth(b,81.97,82.64)
                image=e.alps.frame(cam,b*BEAT)
                out[i*216:(i+1)*216,v*384:(v+1)*384]=cv.resize(image,(384,216),interpolation=cv.INTER_AREA)
    if looks:cv.imwrite(str(ROOT/'review'/'summit-b.jpg'),cv.cvtColor(out,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--look',action='store_true')
    test(p.parse_args().look)
