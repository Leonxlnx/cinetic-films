from bench import *
from views import *
def studies(width):
    supports()
    c=gl.create_standalone_context(require=330)
    b=Kingfisher(c);r=Rig(c);a=Contact(c,b,study=True)
    b.release()
    r.archive=a
    dst=Target(c,width,samples=4)
    for i,(pose,act,machine,stock) in enumerate([
        (Pose(s=16.09,yaw=22.,pitch=7.,roll=4.,lamp=.44),Active(bg=2.,cardOffset=(0.,0.,0.)),False,True),
        (Pose(s=16.63,yaw=-19.2,pitch=2.,roll=-4.,lamp=.07),Active(bg=2.,cardOffset=(0.,0.,0.)),False,True),
        (Pose(s=22.94,yaw=2.,pitch=11.,roll=-3.,lamp=-.21),Active(bg=1.,cardOffset=(0.,0.,0.)),False,True),
        (Pose(a=(.0,20.,.0),s=7.74,yaw=-14.,pitch=20.,roll=-6.,lamp=.29),Active(bg=.68,feed=45.,contact=1.),True,True),
        (Pose(xy=(944.,544.),s=11.26,yaw=-20.,pitch=16.,roll=-5.,lamp=-.46),Active(bg=0.),True,False),
        (Pose(a=(15.4,11.38,.0),s=87.,yaw=-17.,pitch=33.,roll=13.,focal=8400.,lamp=.16),Active(bg=2.,cardOffset=(0.,0.,0.)),False,True)
    ]):
        r.draw(dst,pose,act,machine=machine,stock=stock)
        rgb=dst.read();write_jpg(rgb,f'optics-{i}.jpg',98)
    print(guard.report(D))
    dst.release();r.release();a.release();c.release()
if __name__=='__main__':studies(int(sys.argv[1]) if len(sys.argv)>1 else 1920)
