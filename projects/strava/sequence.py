"""ONE CLIMB, TWICE. The 132 BPM picture edit."""
from cut import *
import ride
from scipy.ndimage import gaussian_filter1d
from pathlib import Path
from dataclasses import replace
from guard import report
from flight import RoadTime,Crane
# Preserve the actual camera surfaces between the mini-map, full map and flyover.
CUTS=(0.,2.,4.,8.,10.5,12.,16.,57.,62.,66.,68.4,70.,90.,98.)
def lerp_bike(a,d,k):
    return ride.Camera(blend(a.eye,d.eye,k),blend(a.target,d.target,k),mix(a.fov,d.fov,k),mix(a.bank,d.bank,k),
                       mix(a.aperture,d.aperture,k),mix(a.shift,d.shift,k),mix(a.grade,d.grade,k))
def headroom(b):
    B=ride.Camera
    if b<2.:
        p=amt(b,0.,2.)
        a=B((-121.,85.,166.),(-27.,35.,54.),27.6,-7.2,5.6,-9.6,.89)
        d=B((-89.,61.,136.),(-16.,37.,51.),27.4,-12.,6.5,-1.7,1.055)
        return lerp_bike(a,d,.42*p+.58*(1.-(1.-p)**2)),.036*b+.041*max(0.,b-.72)**2
    if b<4.:
        p=amt(b,2.,4.)
        return lerp_bike(B((292.,-237.,115.),(65.,-301.,7.),26.,-8.,3.,1.,.96),
                         B((182.,-269.,164.),(26.,-294.,7.),26.,-3.,3.4,3.,1.16),.37*p+.63*(1.-(1.-p)**1.89)),.18+.37*(b-2.)
    if b<10.5:
        p=amt(b,8.,10.5)
        return lerp_bike(B((86.,105.,119.),(61.,43.,51.),24.7,2.,7.,-4.1,.86),
                         B((141.,143.,125.),(99.,43.,51.),24.7,13.,6.1,-.9,1.06),p),.7+.058*(b-8.)+.014*(b-8.)**2
    if b<12.:
        p=amt(b,10.5,12.)
        return lerp_bike(B((265.,196.,230.),(344.,-11.,48.),27.,4.,3.9,-4.,.97),
                         B((191.,156.,189.),(342.,-27.,48.),28.,16.,3.,-9.,1.16),p),.107+.29*(b-10.5)
    if b<68.4:
        p=amt(b,66.,68.4)
        return lerp_bike(B((-151.,-180.,267.),(-74.,-243.,12.),34.,-11.,3.,1.,.93),
                         B((-83.,-231.,211.),(-54.,-280.,15.),33.,-4.,3.9,1.,1.15),p),.25+.263*(b-66.)-.029*(b-66.)**2
    p=amt(b,68.4,70.)
    return lerp_bike(B((-229.,102.,218.),(-162.,223.,3.),30.,6.,2.8,-14.,1.01),
                     B((-196.,69.,189.),(-150.,236.,5.),30.,-2.,3.,-3.,1.36),p),.53+.196*(b-68.4)
def trace_title(c,text,x,y,w,k='Race',colour=W,ls=-.026):
    size=w/width(text,1.,k,ls)
    txt(c,text,x,y,size,colour,k,ls)
def overSurface(base):
    h,w=base.shape[:2]
    frame=cv.cvtColor(base,cv.COLOR_RGB2RGBA)
    info=sk.ImageInfo.Make(w,h,sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,frame,frame.strides[0])
    canvas=surface.getCanvas()
    canvas.scale(w/1920.,w/1920.)
    return frame,surface,canvas
def release(surface,frame):
    surface.flushAndSubmit()
    return cv.cvtColor(frame,cv.COLOR_RGBA2RGB)
def dome(cam,f=0.):
    return Camera(tuple(cam.eye),tuple(cam.target),cam.vfov,cam.bank,cam.relief,cam.stone,cam.width,cam.distance,cam.weather,cam.light,f)
def planar(b):
    if b<8.:
        p=amt(b,4.,8.)
        return blendCam(Camera((-794.,-617.,3401.),(992.,214.,2928.),33.,-5.,width=0.),
                        Camera((-586.,-536.,3268.),(1240.,256.,2768.),35.,-1.,width=0.),.57*p+.43*p*p)
    p=amt(b,12.,16.)
    return blendCam(Camera((683.,-637.,2910.),(131.,170.,2490.),42.,11.,width=0.),
                    Camera((232.,-571.,2870.),(69.,148.,2495.),43.,-4.,width=0.),p)
def terrainTitle(a,b,cam):
    s,c=canvasLayer(a)
    if b<8.:
        enter=arrival(b,4.,5.46,3.8)
        out=smooth(b,7.53,8.)
        drift=amt(b,4.,8.)
        trace_title(c,'STELVIO',980.-30.*drift,433.+392.*(1.-enter)-38.*drift-380.*out,1478.+44.*drift,'Race',W,-.023)
        depth=1530.
    else:
        p=amt(b,12.,16.)
        pin=arrival(b,12.,13.02,2.9)
        off=smooth(b,15.57,16.)
        trace_title(c,'48',416.+45.*p,372.-43.*p+595.*(1.-pin)-840.*off,496.,'Race',O,-.017)
        trace_title(c,'HAIRPINS',1098.-12.*p,768.-53.*p+531.*(1.-arrival(b,12.42,13.43,3.3))-709.*off,1268.,'Drive',W,-.018)
        depth=4.
    pixels=rgba(s)
    a.tex['titlePlate'].write(pixels.tobytes())
    a.typeDepth=depth
def deviceCut(b):
    if b<26.28:
        pose=keyPose([
          (16.,Pose((861,565),(92.,529.,0.),5.76,16.,12.5,-7.2)),
          (17.46,Pose((963,611),(74.,530.,0.),10.77,10.5,8.,-3.1)),
          (19.09,Pose((949,589),(75.,529.,0.),11.25,8.,6.8,-2.5)),
          (20.28,Pose((955,587),(248.,529.,0.),10.92,7.3,-7.2,3.1)),
          (21.81,Pose((965,601),(249.,529.,0.),11.31,7.5,-7.8,3.5)),
          (24.12,Pose((985,528),(196,397,0),2.106,3.,-7.5,2.)),
          (26.28,Pose((950,528),(200,398,0),2.17,2.,-7.,2.))],b)
        return pose,'ride',amt(b,25.79,26.86),1.,0.,1.,1.
    if b<38.:
        pose=keyPose([
          (26.28,Pose((950,528),(200,398,0),2.17,2.,-7.,2.)),
          (29.35,Pose((940,516),(200,410,0),1.26,4.,-12.,3.)),
          (30.4,Pose((933,504),(201,445,0),1.33,4.,-13.,2.)),
          (33.4,Pose((955,541),(319,718,0),4.3,14.,-23.,-6.)),
          (35.8,Pose((1030,550),(363,758,0),5.14,16.,-22.,-7.)),
          (36.35,Pose((1030,550),(363,758,0),5.12,17.,-21.,-7.)),
          (38.,Pose((1120,540),(238,545,0),1.63,9.,-21.,2.))],b)
        expand=smooth(b,26.28,27.74)
        return pose,'map',amt(b,35.86,36.69),expand,smooth(b,36.1,37.83),1.,1.
    pose=keyPose([
          (38.,Pose((1120,540),(238,545,0),1.63,9.,-21.,2.)),
          (40.,Pose((1380,547),(200,432,0),1.05,4.,-11.,5.)),
          (46.,Pose((1375,544),(200,432,0),1.07,-2.,-8.,4.)),
          (50.,Pose((960,540),(200,432,0),5.12,0.,0.,0.))],b)
    appZoom=min(1.+3.096*ease(b,47.33,50.,1.78),pose.fill_limit())
    dot=1.-smooth(b,49.29,49.985)
    return pose,'map',1.,1.,1.,appZoom,dot
class Editorial:
    def __init__(self,width=768,quality=1):
        self.w=width
        self.h=width*9//16
        self.quality=quality
        self.exposure=152./(360.*FPS)
        self.shutter_center=None
        self.phone_horizon=True
        budget(ROOT)
        self.alps=a=Alps(width,n=488 if quality<=1 else 820,samples=0 if quality<=1 else 4)
        print('Alps',clock()-a.start,flush=True)
        self.phone=Handset(a)
        self.bicycle=ride.Bicycle(width,ctx=a.ctx,bgtex=self.phone.bgtex,samples=2 if quality<=1 else 4)
        self.makeRoute(a.track)
    def makeRoute(self,track):
        self.route=track
        self.axes={s:gaussian_filter1d(track,s,axis=0) for s in (38,73,137)}
        self.dcurve=PchipInterpolator([36.,40.,45.,50.,53.,57.,62.,66.,70.,74.,78.,81.4,82.,90.],
                                     [17400.,17848.,18377.,18835.,19318.,20011.,21108.,21980.,22640.,23392.,24213.,24631.,24650.,24650.])
        self.dcurve=RoadTime(track,self.dcurve)
        self.crane=Crane()
    def at(self,d,s=38):
        route=self.axes[s]
        k=int(np.clip(d,0.,24649.))
        return np.array(blend(route[k],route[k+1],np.clip(d-k,0.,1.)))
    def camera(self,b):
        d=float(self.dcurve(min(90.,max(36.,b))))
        # This is the actual phone camera carried through the display.
        if b<57.:
            orbit=amt(b,36.,57.)
            out=smooth(b,49.,57.)
            subject=self.at(d,38)*(1.-out)+self.at(d,137)*out
            angle=radians(196.+22.*orbit+32.*out)
            distance=900.-208.*orbit-340.*out
            elev=427.+67.*orbit-223.*out
            eye=subject+np.array((cos(angle)*distance,sin(angle)*distance,elev))
            aim=subject+[33.*out,8.*out,23.*out]
            # Keep the summit visible above the trace on the vertical screen.
            # The opening horizon falls behind the camera as we lean into the road.
            lift=(1.-smooth(b,44.9,49.83)) if self.phone_horizon else 0.
            eye[2]+=113.*lift
            aim[2]+=259.*lift
            return Camera(tuple(eye),tuple(aim),36.-6.*out+19.7*lift,-3.+4.*orbit+8.*out,width=10.+.8*out+3.85*lift,
                    distance=d,weather=.56,app=1.-smooth(b,48.46,49.96))
        if b<62.:
            p=amt(b,57.,62.)
            subject=self.at(d,73)
            eye=subject+np.array((175.-194.*p,-166.-17.*p,194.-58.*p))
            aim=subject*.36+self.at(d,38)*.64+[-8.*(1.-p),4.*p,7.]
            return Camera(tuple(eye),tuple(aim),39.+5.*p,-14.+25.*p,width=10.4,distance=d)
        if b<66.:
            p=amt(b,62.,66.)
            subject=self.at(d,137)
            eye=subject+np.array((77.-207.*p,-657.+288.*p,509.-185.*p))
            aim=subject+[-48.*p,24.*p,10.]
            return Camera(tuple(eye),tuple(aim),31.+8.*p,13.-21.*p,width=10.5,distance=d)
        # Lift the last switchbacks into a single, widening hero shot.
        if self.crane is not None:
            cam=self.crane.at(b,d)
            follow=.44*(1.-smooth(b,73.6,78.))
            aim=blend(cam.target,self.at(d,38),follow)
            lift=101.*smooth(b,71.,75.)*(1.-smooth(b,78.,81.7))
            eye=tuple(np.array(cam.eye)+[0.,0.,lift])
            return replace(cam,target=aim,eye=eye,vfov=cam.vfov+6.6*follow)
        # Original reveal retained for moving comparisons.
        if b<76.:
            p=amt(b,70.,76.)
            subject=self.at(d,137)
            eye=subject+np.array([-180.-265.*p,-253.-175.*p,251.+251.*p])
            aim=subject+[67.+117.*p,48.*p,37.+42.*p]
            return Camera(tuple(eye),tuple(aim),37.+3.*p,-9.+7.*p,width=10.3,distance=d)
        if b<90.:
            s=self.at(float(self.dcurve(76.)),137)
            start=Camera(tuple(s+[-445.,-428.,502.]),tuple(s+[184.,48.,79.]),40.,-2.,width=10.3,distance=d)
            end=Camera((-1416.,-678.,3310.),(-214.,282.,2814.),37.,-5.,width=12.3,distance=d)
            p=amt(b,76.,90.)
            k=.73*(1.-(1.-p)**3.6)+.27*p
            return blendCam(start,end,k)
        return planar(5.)
    def body(self,b,t,defer=False):
        cam,angle=headroom(b)
        frequencyA=2.*pi*1.1*t
        roll=.46*sin(frequencyA)
        x=.55*sin(frequencyA*2.7+.3)+.19*sin(frequencyA*7.9)
        y=.51*sin(frequencyA*2.5+.72)+.22*sin(frequencyA*6.45)
        cam=replace(cam,bank=cam.bank+roll,target=tuple(np.array(cam.target)+[x,y,0.]))
        spin=0.
        if 2.<=b<4.:spin=.37
        if 66.<=b<68.4:spin=.263-.058*(b-66.)
        solar=(0.,0.,0.,0.)
        if 68.4<=b<70.:
            spin=.196
            if getattr(self,'rim_light',False):
                # The last visible disc and the next shot's pilot agree at
                # (969,572). The 36 mm tilt frees the sun behind the wheel.
                cam=replace(cam,target=tuple(np.array(cam.target)+[0.,-36.*amt(b,68.4,70.),0.]))
                solar=(.208014196,.551670567,-.807706431,.97)
        # Integrate the fine spoke mesh over the whole shutter before tonemapping.
        # Each lens pose sees the same centre of rotation throughout its motion.
        offset=0. if self.shutter_center is None else (self.shutter_center-t)*spin/BEAT
        shod=10.5<=b<12. and getattr(self,'shoe_offset',None) is not None
        if shod:angle+=self.shoe_offset/36.
        render=self.bicycle.draw if defer else self.bicycle.frame
        # The fast traverse at f55–108 needs a wider spoke exposure than
        # the near-stationary release into the sun. Keep the rim sharp.
        spoke_range=286./152. if 2.<=b<4. else 1.28
        return render(cam,t,angle=angle,exposure=spoke_range*self.exposure*spin/BEAT,offset=offset,solar=solar,shod=shod)
    def frame(self,t):
        a=self.alps
        a.typeDepth=0.
        b=t/BEAT
        if b<4. or 8.<=b<12. or 66.<=b<70.:
            return self.body(b,t)
        if b<16.:
            cam=planar(b)
            terrainTitle(a,b,cam)
            return a.frame(cam,t)
        if b<50.:
            pose,scene,touch,expand,open_,zoom,dot=deviceCut(b)
            cam=self.camera(b) if open_>.0 else None
            if cam is not None:cam.locator=13.35*max(.60,min(1.18,zoom/(.80*pose.zoom)))**.58
            pix=self.phone.frame(pose,scene,t,touch,open_,cam,appZoom=zoom,expand=expand,badge=1.,dotMix=dot,pull=1.-smooth(b,22.5,23.98))
            if b<38.3 or b>47.:return pix
            frame,s,c=overSurface(pix)
            letterform(c,'FLYOVER',38.36,46.36,b,595,502,870,W,'Drive',.071)
            v=smooth(b,39.6,40.8)*(1.-smooth(b,45.34,46.7))
            txt(c,'For Strava subscribers',579,673,47.,W,'Semibold',-.028,o=v)
            return release(s,frame)
        if b<90.:
            cam=self.camera(b)
            cam.locator=13.35+3.45*smooth(b,63.,70.)+1.84*smooth(b,76.,81.9)
            cam.finish=smooth(b,81.97,82.64)
            pix=a.frame(cam,t)
            if b<82.:return pix
            frame,s,c=overSurface(pix)
            k=smooth(b,82.,83.3)
            shade=sk.GradientShader.MakeLinear([(175.,710.),(1575.,450.)],
                [g.color(0x080e13,.43*k),g.color(0x080e13,.34*k),g.color(0x080e13,.058*k)],[0.,.40,1.])
            shadow=sk.Paint()
            shadow.setShader(shade)
            c.drawRect(sk.Rect.MakeWH(1920.,1080.),shadow)
            letterform(c,'RIDE IT',82.10,89.41,b,557.,383.,790.,W,'Drive',.072)
            letterform(c,'AGAIN.',82.61,89.7,b,520.,678.,836.,O,'Drive',.069)
            # Let the route orange flood the full gate on the last kick.
            if b>88.93:
                u=amt(b,88.93,90.)
                xx=2450.-2920.*u**2.
                path(c,[(xx,-30.),(2200.,-30.),(2200.,1120.),(xx-550.,1120.)],0,O,1.,True)
            return release(s,frame)
        s,c=paper(1920,1080,a.w/1920.,O)
        p=arrival(b,90.,91.86,3.8)
        animation=1.+.014*amt(b,91.74,98.)
        logo(c,960.,540.,mix(621.,872.,p)*animation,W)
        return rgba(s)[:,:,:3].copy()
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=768)
    parser.add_argument('--beats',type=float,nargs='+',default=[.4,5.7,14.,26.5,41.,49.9,75.,82.,86.])
    args=parser.parse_args()
    start=clock()
    e=Editorial(args.width)
    for b in args.beats:
        budget(ROOT)
        im=e.frame(b*BEAT)
        key=f'r{round(b*10):03}'
        cv.imwrite(str(ROOT/'review'/f'{key}.png'),cv.cvtColor(im,cv.COLOR_RGB2BGR))
        print(key,clock()-start,flush=True)

