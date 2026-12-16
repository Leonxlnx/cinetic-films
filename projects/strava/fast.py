"""Editorial poses composited and integrated at native resolution on the GPU."""
from crest import Crest
from sequence import *
from titles import Type,Exposure
from matchcuts import window as lens_offset
from ridge import Ridge,RIDGE
class Fast(Crest):
    def __init__(self,width=768,quality=1,variant=0):
        super().__init__(width,quality)
        self.use(variant)
        self.rim_light=variant!=0
        self.shoe_offset=-1 if variant else None
        self.type=Type(self.alps)
        self.ridge=Ridge(self.alps) if variant else None
        self.shutter=Exposure(self.alps)
    def camera(self,b):
        cam=super().camera(b)
        if self.variation==0:return cam
        # A shot owns its tessellation. Keep mountain silhouettes still while
        # the camera moves instead of sliding an adaptive grid under the lens.
        if 50.<=b<66.:cam.frame_crop=lens_offset(b)
        if b<57.:cam.grid_anchor=(1330.,245.,1300.)
        elif b<62.:cam.grid_anchor=(480.,258.,970.)
        elif b<66.:cam.grid_anchor=(0.,0.,955.)
        else:cam.grid_anchor=(-402.,-113.,1060.)
        return cam
    def output(self,t):
        a=self.alps
        a.typeDepth=0.
        b=t/BEAT
        if b<4. or 8.<=b<12. or 66.<=b<70.:
            return self.body(b,t,defer=True)
        if b<16.:
            cam=planar(b)
            if self.variation!=0:
                cam.grid_anchor=(606.,0.,1800.) if b<8. else (250.,90.,1020.)
            if b<8. and self.ridge:return self.ridge.draw(cam,b,RIDGE)
            self.type.terrain(b)
            return a.draw(cam,t)
        if b<50.:
            pose,scene,touch,expand,open_,zoom,dot=deviceCut(b)
            cam=self.camera(b) if open_>.0 else None
            if cam is not None:
                cam.locator=13.35*max(.60,min(1.18,zoom/(.80*pose.zoom)))**.58
                cam.width*=.76+.24*smooth(open_,.15,.85)
            fbo=self.phone.render(pose,scene,t,touch,open_,cam,appZoom=zoom,expand=expand,badge=1.,dotMix=dot,
                                  pull=1.-smooth(b,22.5,23.98),mapTouch=amt(b,25.79,26.86))
            if 38.3<=b<=47.:self.type.flyover(fbo,b)
            return fbo
        if b<90.:
            cam=self.camera(b)
            cam.locator=13.35+3.45*smooth(b,63.,70.)+1.84*smooth(b,76.,81.9)
            if self.variation==0:cam.finish=smooth(b,81.97,82.64)
            else:
                cam.locator+=2.86*smooth(b,78.,81.42)-1.21*smooth(b,83.,85.2)
                cam.finish=smooth(b,81.93,82.48)
            fbo=a.draw(cam,t)
            enter=82.1 if self.variation==0 else 84.1
            if b>=enter-.1:self.type.finish(fbo,b,enter)
            return fbo
        self.type.endcard(a.output,b)
        return a.output
    def integrate(self,times):
        return self.shutter.integrate(self.output,times)
    def frame(self,t):
        fbo=self.output(t)
        return np.frombuffer(fbo.read(components=3,alignment=1),'uint8').reshape((self.h,self.w,3))[::-1].copy()

def compare(width):
    beats=(.34,4.27,5.7,13.8,20.23,39.,42.1,50.4,81.91,82.82,86.2,89.76,93.2)
    cv.setNumThreads(1)
    e=Fast(width)
    board=np.zeros((len(beats)*162,3*288,3),'uint8')
    for i,b in enumerate(beats):
        budget(ROOT)
        t=b*BEAT
        old=Editorial.frame(e,t)
        new=e.frame(t)
        exposed=e.integrate([t])
        diff=cv.absdiff(old,new)
        fdelta=cv.absdiff(new,exposed)
        print(f'{b:5.2f} direct {diff.mean():6.3f} {diff.max():3} shutter {fdelta.mean():6.3f} {fdelta.max():3}',e.alps.ctx.error,flush=True)
        for k,rgb in enumerate((old,exposed,cv.convertScaleAbs(diff,alpha=5))):
            small=cv.resize(rgb,(288,162),interpolation=cv.INTER_AREA)
            board[i*162:i*162+162,k*288:k*288+288]=small
    cv.imwrite(str(ROOT/'review'/'stamps.jpg'),cv.cvtColor(board,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--width',type=int,default=512)
    parser.add_argument('--beats',type=float,nargs='+')
    parser.add_argument('--lens',type=int,default=7)
    args=parser.parse_args()
    if args.beats:
        e=Fast(args.width,1 if args.width<1200 else 2,args.lens)
        for b in args.beats:
            budget(ROOT)
            name=f'look-{b:05.2f}.png'
            image=e.frame(b*BEAT)
            cv.imwrite(str(ROOT/'review'/name),cv.cvtColor(image,cv.COLOR_RGB2BGR))
            print(name,flush=True)
    else:compare(args.width)

