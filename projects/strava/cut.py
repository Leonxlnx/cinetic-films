"""Editorial score. Arguments are elapsed seconds unless they carry a b prefix."""
from device import Pose,Handset,Alps,Camera,budget,gl
from art import *
import subprocess as sp
from scipy.interpolate import CubicSpline, PchipInterpolator
from time import perf_counter as clock
FPS=60
BPM=132.
BEAT=60./BPM
COUNT=98
FRAMES=round(COUNT*BEAT*FPS)
def over(c,text,x,y,z,fill=W,k='Drive',ls=-.01):
    txt(c,text,x+1,y+2,z,0x211817,k,ls,o=.14)
    txt(c,text,x,y,z,fill,k,ls)
def amt(t,a,b):return g.step(t,a,b)
def smooth(t,a,b):return g.ramp(t,a,b)
def blend(a,b,t):
    return tuple(np.asarray(a)*(1.-t)+np.asarray(b)*t)
def blendPose(a,b,k):
    return Pose(blend(a.focus,b.focus,k),blend(a.anchor,b.anchor,k),g.zoom(a.zoom,b.zoom,k),
        mix(a.pitch,b.pitch,k),mix(a.yaw,b.yaw,k),mix(a.roll,b.roll,k),mix(a.focal,b.focal,k))
def keyPose(poses,t):
    for (a,A),(b,P) in zip(poses[:-1],poses[1:]):
        if t<=b:return blendPose(A,P,ease(t,a,b,1.66))
    return poses[-1][-1]
def blendCam(a,b,t):
    return Camera(blend(a.eye,b.eye,t),blend(a.target,b.target,t),mix(a.vfov,b.vfov,t),mix(a.bank,b.bank,t),
                mix(a.relief,b.relief,t),mix(a.stone,b.stone,t),mix(a.width,b.width,t),
                mix(a.distance,b.distance,t),mix(a.weather,b.weather,t),mix(a.light,b.light,t))
def slide(camA,camB,t,offset):
    k=amt(t,*offset)
    return blendCam(camA,camB,k)
def focusAt(eye,target,d,angle=0.,lens=38.,w=12.):
    return Camera(eye,target,lens,angle,width=w,distance=d)
def letterform(c,text,at,finish,b,x,y,w,colour=W,face='Drive',offset=.085):
    m0=width(text,1.,face,-.022)
    size=w/m0
    edge=x-w*.5
    for i,letter in enumerate(text):
        t=b-at-i*offset
        p=arrival(t,0.,1.16,3.8)
        out=smooth(b,finish-.68+i*.028,finish+i*.028)
        if p>0. and out<1.:
            c.save()
            box(c,-80,y-size*.4,2150,size*.83)
            txt(c,letter,edge+(1.-p-out)*size*-.12,y+(.94*(1.-p)-.91*out)*size,size,colour,face,-.022,0.)
            c.restore()
        edge+=width(letter,size,face,0.)-.022*size
def plate(w,h):
    return sk.Surface(w,h)
def canvasLayer(a):
    s=plate(a.w,a.h)
    c=s.getCanvas()
    c.clear(0)
    c.scale(a.w/1920.,a.h/1080.)
    return s,c
def mount(base,s):
    pix=rgba(s).astype('float32')
    return np.clip(base+(pix[:,:,:3]-base)*(pix[:,:,3:]*.003921569),0,255).astype('uint8')
def appCamera(d,scale=1.):
    return Camera((-622.,-358.,3060.),(205.,172.,2505.),42.*scale,-5.,width=10.4,distance=d)
def aerialArc(b):
    # The ridge reverses direction after the pass. Lock each crossing to the line.
    if b<8.:
        return slide(Camera((-890.,-658.,3480.),(955.,175.,2870.),33.,-7.,width=8.),
                    Camera((-538.,-534.,3260.),(1070.,234.,2738.),35.,-4.,width=10.),b,(0.,8.))
    if b<16.:
        return slide(Camera((710.,-650.,2890.),(204.,234.,2428.),44.,18.,width=8.),
                    Camera((-226.,-311.,2970.),(257.,183.,2468.),46.,-7.,width=10.),b,(8.,16.))
    if b<48.:
        return appCamera(21300.+315.*amt(b,38.,48.))
    if b<56.:
        p=amt(b,48.,56.)
        return blendCam(Camera((-90.,-475.,2830.),(1114.,385.,2290.),38.,-8.,width=10.,distance=17500.),
                        Camera((715.,-230.,2530.),(1380.,298.,2258.),36.,5.,width=14.,distance=19130.),p)
    if b<63.:
        return slide(Camera((965.,-143.,2570.),(1200.,327.,2320.),27.,5.,width=12.,distance=19130.),
                     Camera((436.,-80.,2575.),(858.,298.,2345.),36.,-1.,width=11.,distance=20244.),b,(56.,63.))
    if b<69.:
        return slide(Camera((541.,-690.,3010.),(115.,144.,2480.),28.,25.,width=11.,distance=20244.),
                     Camera((266.,-405.,2850.),(138.,151.,2480.),36.,14.,width=11.,distance=21850.),b,(63.,69.))
    if b<76.:
        return slide(Camera((183.,-353.,2740.),(-43.,145.,2557.),38.,4.,width=9.,distance=21850.),
                     Camera((-300.,-216.,2802.),(-255.,147.,2656.),41.,-4.,width=8.,distance=23684.),b,(69.,76.))
    return slide(Camera((-575.,-125.,2846.),(690.,218.,2430.),35.,1.,width=10.5,distance=23684.),
                 Camera((-1150.,-487.,3250.),(438.,254.,2677.),37.,-5.,width=13.,distance=24651.),b,(76.,83.))
def deviceArc(b):
    pose=None
    scene='map'
    touch=0.
    cam=None
    cover=0.
    if b<27.:
        scene='ride'
        pose=keyPose([
          (16.,Pose((1045,693),(204,553,0),3.7,23.,-21.,-7.)),
          (19.,Pose((942,600),(193,437,0),2.02,5.,-12.,4.)),
          (24.4,Pose((1000,510),(192,359,0),2.12,3.,-8.,3.)),
          (27.,Pose((950,524),(200,351,0),2.44,2.,-7.,2.))],b)
        touch=amt(b,25.89,26.99)
    elif b<38.:
        pose=keyPose([
          (27.,Pose((950,524),(200,370,0),2.28,2.,-7.,2.)),
          (29.35,Pose((940,516),(200,410,0),1.26,4.,-12.,3.)),
          (30.4,Pose((933,504),(201,445,0),1.33,4.,-13.,2.)),
          (33.4,Pose((955,541),(319,718,0),4.3,14.,-23.,-6.)),
          (35.8,Pose((1030,550),(363,758,0),5.14,16.,-22.,-7.)),
          (36.35,Pose((1030,550),(363,758,0),5.12,17.,-21.,-7.)),
          (38.,Pose((1120,540),(238,545,0),1.63,9.,-21.,2.))],b)
        touch=amt(b,35.86,36.69)
        if b>36.1:
            cover=smooth(b,36.1,37.83)
            cam=appCamera(20800+245*(b-36.1))
    else:
        pose=keyPose([
          (38.,Pose((1120,540),(238,545,0),1.63,9.,-21.,2.)),
          (40.,Pose((1380,547),(200,432,0),1.03,4.,-11.,5.)),
          (44.8,Pose((1375,544),(200,432,0),1.07,-2.,-8.,4.)),
          (48.,Pose((960,540),(200,432,0),5.12,0.,0.,0.))],b)
        cover=1.
        cam=aerialArc(b)
    return pose,scene,touch,cover,cam
def finish(c,b):
    if b<90:
        letterform(c,'RIDE IT',83.,89.8,b,955,358,945,W,'Drive',.078)
        letterform(c,'AGAIN.',83.4,89.94,b,943,706,1050,O,'Drive',.075)
    else:
        p=arrival(b,90.,91.82)
        rr(c,0,0,1920,1080,0,O)
        logo(c,960.,540.,mix(606.,878.,p),W)
def sceneFilm(alps,d,t):
    b=t/BEAT
    s,c=canvasLayer(alps)
    if 16<=b<48:
        pose,scene,touch,cover,cam=deviceArc(b)
        a=d.frame(pose,scene,t, touch,cover,cam)
        if 38.3<=b<46.5:
            letterform(c,'FLYOVER',38.36,45.46,b,596,506,885,W,'Drive',.076)
            v=smooth(b,39.6,40.8)*(1.-smooth(b,44.34,45.64))
            txt(c,'For Strava subscribers',579,678,49.,W,'Semibold',-.028,o=v)
        return mount(a,s)
    if b<90:
        cam=aerialArc(b)
        a=alps.frame(cam,t)
    else:
        a=np.zeros((alps.h,alps.w,3),'uint8')
    if b<8.:
        letterform(c,'STELVIO',-.44,7.36,b,950,424,1510,W,'Race')
    elif b<16.:
        letterform(c,'48 HAIRPINS',7.9,15.46,b,963,488,1620,W,'Drive')
    elif b>=83.:
        if b<90:rr(c,0,0,1920,1080,0,0x080e13,.38*smooth(b,82.,83.45))
        finish(c,b)
    return mount(a,s)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--beats',type=float,nargs='+',default=[4.,12.,22.,29.,35.,36.1,38.2,41.,52.,58.,66.,72.,80.,86.,94.])
    args=parser.parse_args()
    budget(ROOT)
    start=clock()
    a=Alps(args.width)
    print('Terrain',clock()-start,flush=True)
    d=Handset(a)
    for b in args.beats:
        budget(ROOT)
        im=sceneFilm(a,d,b*BEAT)
        key=f'b{round(b*10):03}'
        cv.imwrite(str(ROOT/'review'/f'{key}.png'),cv.cvtColor(im,cv.COLOR_RGB2BGR))
        print(key,clock()-start,flush=True)
