"""Does the rider stay visible through the pass with the sun above the ridge?"""
from arrival import Arrival,PIVOT,Crane,BEAT,ROOT,C,cv,np,smooth,blendCam,analyze,sample,unblock,budget
from alps import norm
from dataclasses import replace
START=PIVOT[:5]
SUN=norm([.86,.40,.22])
LIFT=START+[
 [79.7,-605.,-365.,2988.,-443.,-52.,2753.,39.,-3.,10.],
 [80.4,-667.,-344.,2935.,-500.,-112.,2783.,44.,-6.,10.8],
 [81.1,-784.,-322.,2911.,-555.,-158.,2842.,48.,-4.,11.1],
 [81.64,-865.,-319.,2899.,-565.,-159.,2864.,50.,-1.,11.1],
 [82.42,-936.,-339.,2890.,-549.,-134.,2861.,50.,1.,11.4],
 [82.9,-983.,-361.,2928.,-521.,-130.,2860.,48.,1.,11.5],
 [83.7,-1129.,-443.,3159.,-431.,-28.,2800.,44.,-2.,11.7],
 [84.73,-1328.,-550.,3343.,-243.,203.,2828.,39.5,-4.,11.9],
 [86.32,-1436.,-623.,3384.,-195.,273.,2838.,37.,-5.,12.],
 [90.,-1518.,-637.,3348.,-180.,333.,2839.,37.,-5.,12.3]
]
ARC=START+[
 [79.7,-605.,-395.,2989.,-443.,-52.,2753.,39.,-3.,10.],
 [80.4,-667.,-433.,2935.,-500.,-112.,2783.,44.,-5.,10.8],
 [81.1,-744.,-422.,2911.,-555.,-211.,2854.,48.,-3.,11.1],
 [81.64,-822.,-391.,2899.,-565.,-189.,2871.,50.,0.,11.1],
 [82.42,-910.,-342.,2906.,-549.,-134.,2861.,50.,2.,11.4],
 [82.9,-983.,-361.,2928.,-521.,-130.,2860.,48.,1.,11.5],
 *LIFT[-4:]
]
TOP=START+[
 [79.7,-600.,-381.,2989.,-443.,-52.,2753.,39.,-3.,10.],
 [80.4,-699.,-404.,2956.,-500.,-112.,2783.,46.,-6.,11.1],
 [81.1,-845.,-398.,2950.,-542.,-189.,2879.,50.,-4.,11.7],
 [81.64,-917.,-389.,2940.,-565.,-184.,2891.,52.,-2.,11.9],
 [82.42,-992.,-374.,2936.,-549.,-154.,2887.,52.,0.,12.],
 [82.9,-1043.,-386.,2973.,-521.,-124.,2860.,50.,0.,12.],
 [83.7,-1194.,-443.,3173.,-431.,-28.,2800.,44.,-2.,12.],
 *LIFT[-3:]
]
HIGH=START+[
 [79.7,-605.,-365.,2988.,-443.,-52.,2753.,39.,-3.,10.],
 [80.4,-667.,-344.,2935.,-500.,-112.,2783.,44.,-6.,10.8],
 [81.1,-784.,-322.,2918.,-555.,-158.,2848.,49.,-4.,11.1],
 [81.64,-865.,-319.,2920.,-565.,-159.,2870.,53.,-1.,11.1],
 [82.42,-936.,-339.,2940.,-549.,-134.,2891.,54.,1.,11.4],
 [82.9,-983.,-361.,2967.,-521.,-130.,2885.,51.,1.,11.5],
 *LIFT[-4:]
]
GLIDE=START+[
 [79.7,-605.,-359.,2988.,-443.,-52.,2753.,39.,-3.,10.],
 [80.4,-666.,-331.,2935.,-500.,-112.,2783.,44.,-6.,10.8],
 [81.1,-768.,-306.,2910.,-555.,-154.,2844.,49.,-4.,11.1],
 [81.64,-823.,-304.,2898.,-565.,-155.,2854.,53.,-1.,11.1],
 [82.42,-899.,-319.,2918.,-560.,-153.,2879.,54.,1.,11.4],
 [82.9,-965.,-351.,2959.,-533.,-132.,2889.,51.,1.,11.5],
 *LIFT[-4:]
]
class Crest(Arrival):
    def use(self,version):
        if version<3:return super().use(version)
        self.variation=version
        self.lens=Crane([LIFT,ARC,TOP,HIGH,GLIDE][version-3])
    def camera(self,b):
        new=super().camera(b)
        if b<70. or self.variation<3:return new
        return replace(new,weather=.990-.355*smooth(b,79.7,81.43)*(1.-smooth(b,82.65,84.8)))
def dry():
    e=Crest.__new__(Crest)
    e.makeRoute(np.load(C/'registration.npy'))
    e.phone_horizon=True
    return e
def evaluate(e,version):
    e.use(version)
    print('Lens',version,flush=True)
    analyze(e,70.,82.97,False)
    rows=[]
    for b in np.arange(80.25,83.5,.25):
        cam=e.camera(b)
        sample0=sample(e,b)
        di=np.arange(0.,262.,6.)
        d=sample0[1]-di
        trail=e.route[np.rint(d).astype('int32')]
        uv=cam.project(trail)
        px=cam.project(np.array(cam.eye)+1000.*SUN)
        records=np.tile(sample0[None,:],(len(di),1))
        records[:,8:11]=trail
        clear=unblock(records)
        pts=np.nonzero(clear<0.)[0]
        last=int(pts[0]) if len(pts) else len(di)-1
        length=np.linalg.norm(np.diff(uv[:last],axis=0),axis=-1).sum()
        margin=min(1080.-uv[0,1],px[1])
        rows.append([b,uv[0,0],uv[0,1],px[0],px[1],margin,di[last],length])
    print(" beat    marker     sun     edge   trail_m  trail_px")
    for b,x,y,u,v,m,r,t in rows:
        print(f'{b:5.2f} {x:4.0f},{y:4.0f} {u:4.0f},{v:4.0f} {m:6.1f} {r:6.0f}m {t:7.1f}px')
def gallery(versions):
    e=Crest(640,quality=1)
    beats=(79.64,80.34,81.12,81.47,81.90,82.43,82.91,83.53,84.39)
    out=np.zeros((len(beats)*216,len(versions)*384,3),'uint8')
    for v,version in enumerate(versions):
        e.use(version)
        for i,b in enumerate(beats):
            budget(ROOT)
            cam=e.camera(b)
            cam.locator=20.8
            cam.finish=smooth(b,81.97,82.64)
            image=e.alps.frame(cam,b*BEAT)
            out[i*216:(i+1)*216,v*384:(v+1)*384]=cv.resize(image,(384,216),interpolation=cv.INTER_AREA)
    cv.imwrite(str(ROOT/'review'/'summit-c.jpg'),cv.cvtColor(out,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--versions',type=int,nargs='+',default=[3,4,5])
    p.add_argument('--look',action='store_true')
    o=p.parse_args()
    e=dry()
    for v in o.versions:evaluate(e,v)
    if o.look:gallery(o.versions)

