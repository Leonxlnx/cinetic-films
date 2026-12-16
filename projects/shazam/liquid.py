"""Wet lettering embossed on the inside of a moving window."""
from concert import *
import argparse,time
TEXT=[('before it','Heavy',.81,.51,1),('slips','Shrikhand',.773,.708,0),('away?','Anton',.79,.663,0)]
def distance(im):
    x=im>127
    pos=cv.distanceTransform(x.astype('u1'),cv.DIST_L2,cv.DIST_MASK_PRECISE)
    neg=cv.distanceTransform((~x).astype('u1'),cv.DIST_L2,cv.DIST_MASK_PRECISE)
    d=pos-neg
    d-=np.sign(d)*.5
    near=np.abs(d)<1.
    d[near]=im[near].astype('f')/255.-.5
    d=cv.GaussianBlur(d,(39,39),7.2)
    return np.ascontiguousarray(d/im.shape[0],dtype='f2')
def typefields(g):
    shapes=[]
    for spec in TEXT:
        x=face_mask(*spec)
        if spec[0]=='away?':
            x[786:934,1740:1917]=0 # Last mark's dot is an independent blob.
        im=cv.resize(x,(1728,972),interpolation=cv.INTER_AREA)
        shapes.append(distance(im))
    images=np.stack(shapes)
    d,h,w=images.shape
    tex=g.texture_array((w,h,d),1,images,dtype='f2')
    tex.repeat_x=False;tex.repeat_y=False
    return tex
@dataclass
class Glass:
    b:float
    camera:tuple
    aim:tuple
    lens:float
    roll:float
    photo:tuple
    bit:tuple
    slip:tuple
    away:tuple
    slide:tuple
    weight:tuple
    hue:float
    dissolve:float=0.
def sugar(b):
    arrive=ease(b,6.713,7.218)
    whip=gauss(b,6.83,.342)
    swing=gauss(b,8.739,.252)
    fall=gauss(b,10.66,.362)
    drop=ease(b,12.41,13.89)
    pos=( .68*whip-.56*swing+.46*fall,.63*whip+.41*swing-.51*fall,2.638-.71*whip-.22*swing-.16*fall-.898*drop)
    aim=(-.19*whip+.74*drop,.16*whip-.12*fall-.267*drop,0.)
    # Positives are camera roll to the left.
    camera=pos,aim,63.,-21.*whip+5.9*swing-6.2*fall-.61*sin(b*3.13)
    # Position is in film heights from the center. Rotation in radians.
    bit=(-.02+.12*(1.-arrive),.007+.57*ease(b,8.379,9.015),.79+.052*ease(b,7.2,8.28),.018)
    slip=(.018,-.63+.624*ease(b,8.359,9.052)-1.21*ease(b,10.084,11.169),.837+.135*ease(b,8.4,10.28),.121+.023*sin(b*3.1))
    away=(.053-.03*ease(b,10.32,12.39),.72-.681*ease(b,10.16,11.14)-.773*drop,.798+.067*ease(b,10.3,12.21),-.057+.04*ease(b,10.38,11.27))
    slide=(.17*whip+.327*swing,.232*swing+.557*ease(b,9.79,11.015),.084*fall+.91*drop)
    weight=(arrive*(1.-ease(b,8.54,8.992)),ease(b,8.435,8.856)*(1.-ease(b,10.62,11.056)),ease(b,10.24,10.74)*(1.-ease(b,12.96,13.98)))
    hue=ease(b,9.97,10.51)
    footage=('spray',mix(120.,166.,clip((b-6.953)/(14.287-6.953))))
    return Glass(b,*camera,footage,bit,slip,away,slide,weight,hue,drop)

class Wet:
    def __init__(self,studio,strip=None):
        self.s=studio;self.g=studio.g
        self.strip=strip or Strip(self.g,studio.w)
        self.text=typefields(self.g)
        self.shader=studio.screen('sugar.frag',common=True)
        setup(self.shader[0],clouds=0,fields=1,ink=2,imageA=4,nextA=5)
    def sample(self,b,jitter=(0.,0.),weight=1.,plan=sugar,out=None):
        s=self.s;g=self.g
        shot=plan(b)
        fb=out or s.base
        fb.use()
        s.clouds.use(0);s.fields.use(1);self.text.use(2)
        fraction=self.strip.bind((shot.photo,))[0]
        info=dict(size=(s.w,s.h),shift=(jitter[0]*2./s.w,jitter[1]*2./s.h),
                  stage=look(shot.camera,shot.aim,shot.roll),eye=shot.camera,
                  lens=1./tan(radians(.5*shot.lens)),sec=b*BEAT,warmth=shot.hue,
                  light=tuple(unit([-.51,.54,.93])),progress=b,
                  spanA=shot.bit,spanB=shot.slip,spanC=shot.away,
                  slide=shot.slide,wetness=shot.weight,portion=fraction,fade=shot.dissolve)
        g.disable(gl.BLEND|gl.DEPTH_TEST|gl.CULL_FACE)
        setup(self.shader[0],**info)
        self.shader[1].render(vertices=3)
        if out is not None:return
        g.enable(gl.BLEND)
        g.blend_func=gl.ONE,gl.ONE
        s.blend.use();s.play.use(0)
        setup(s.add[0],frame=0,weight=weight)
        s.add[1].render(vertices=3)
        g.disable(gl.BLEND)
        s.gain=1.
def review(studio,book,frames,plan,tag,n=2):
    for b in frames:
        guard.budget(ROOT)
        t=time.monotonic()
        studio.start()
        for j in range(n):
            shift=(j+.5)/n-.5
            jitter=(shift,(.618*(j+1))%1.-.5) if n>1 else (0.,0.)
            book.sample(b+shift*.36/(FPS*BEAT),jitter,1./n,plan)
        img=studio.rgb(round(b*FPS*BEAT))
        path=F/f'{tag}{b:g}.png'
        cv.imwrite(str(path),img[:,:,::-1])
        print(path.name,time.monotonic()-t,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=768,type=int)
    args.add_argument('-b',nargs='+',type=float,default=[7.03,7.24,7.53,7.83,8.22,8.36,8.52,8.70,8.88,9.21,9.65,10.03,10.35,10.61,10.84,11.06,11.45,12.,12.44,12.71,12.94,13.16,13.38,13.64])
    args.add_argument('-n',default=2,type=int)
    args.add_argument('--tag',default='wet')
    args.add_argument('--plan',default='sugar')
    a=args.parse_args()
    base=Studio(a.w)
    book=Wet(base)
    review(base,book,a.b,globals()[a.plan],a.tag,a.n)

