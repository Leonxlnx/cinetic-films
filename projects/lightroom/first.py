"""Focal-plane shutter, print roll and original daylight exposure."""
from device import *
from fraction import cut,RATIO,PLATE,SWIVEL,HEIGHT
def metal():
    r=np.random.default_rng(216)
    grain=r.normal(0.,1.,(1024,1024)).astype('f4')
    coat=r.normal(0.,1.,grain.shape).astype('f4')
    rub=cv.GaussianBlur(coat,(81,3),17.,sigmaY=.36,borderType=cv.BORDER_REFLECT)
    polish=cv.GaussianBlur(grain,(21,3),3.2,sigmaY=.45,borderType=cv.BORDER_REFLECT)
    grain=.64*grain+.36*polish/np.std(polish)
    coat=.88*rub/np.std(rub)+.12*polish/np.std(polish)
    return np.clip(.5*255+np.stack((grain,coat),2)*46.,0,255).astype('u1')
class Gate:
    def __init__(self,lens,photo=None,design=0):
        self.lens=lens;self.ctx=lens.ctx
        self.photo=lens.texture('sun') if photo is None else photo
        self.etched=lens.texture(metal());self.etched.repeat_x=self.etched.repeat_y=True
        self.title=lens.texture(f'fraction-{design%3}')
        self.front,self.slats=lens.program('curtain.frag','curtain.vert',92,9)
        self.air,self.back=lens.program('shutter-air.frag')
        self.design=design
    def seat(self,design):
        self.design=design
        self.title.release()
        self.title=self.lens.texture(f'fraction-{design%3}')
    def draw(self,t,tm,behind=None,edging=False,emerge=None):
        # The first exposure is deliberately dilated in time. Keep a little
        # motion in the camera while the shutter settles on the fraction.
        kick=1.-ease(t,-.14,1.12,2.16)
        close=1.-ease(t,-.148,.83,1.41)
        drift=ease(t,.83,2.65,1.39)
        escape=ease(t,2.33,3.01,2.27)
        stepout=ease(t,2.49,3.51,2.13)
        launch=(t-2.385)*1.71
        travel=1.-ramp(t,-.51,1.19)
        recoil=pulse(t,.813,.078)
        shutter=1.264*close+.391*pulse(t,.23,.106)
        wake=1.-ramp(t,.83,1.16)
        top=SWIVEL*travel-.057*drift+.063*recoil-.61*escape
        left=-1.52*travel+.98*close-2.565*sin(5.41*t)*kick-.073*drift
        yaw=-31.3*travel-.59+1.26*drift+7.13*escape+9.4*sin(6.26*t)*kick
        tip=49.44*kick+16.0*(travel-kick)+1.2-2.54*drift-19.4*escape
        roll=-35.58*kick-3.7*close+.31-.54*drift+8.77*escape
        gate=32.*exp(-1.049*kick-.39*close+.032*drift-.053*recoil-.54*escape)
        focal=1.57+.046*kick
        view=dict(camLens=(gate*focal,focal),camAim=(left,top,.0),camRot=rz(roll)@rx(tip)@ry(yaw))
        saturation=ramp(t,.205,.706)*(1.-ramp(t,2.366,2.655))
        # As the leaves clear, the original still occupies the gate.
        source_x=.542+.031*close+.018*travel+.018*sin(t*3.35)*kick
        source_y=.259-.118*close+.062*travel+.012*sin(t*3.)*kick
        source_y=mix(source_y,.442,stepout)
        source_x=mix(source_x,.526,stepout)
        zoom=1.4+1.26*close+.62*travel-.29*stepout
        light=.012*kick+.79*saturation+.05*recoil
        stripe=kick*.83+escape
        visibility=1.-ramp(t,2.289,2.565) if behind is not None else 1.
        layered=visibility<1. and emerge is not None and launch<1.01
        if visibility<1.:
            behind(t,tm)
        self.photo.use(1)
        send(self.air,summit=1,sourceAt=(source_x,source_y),wide=zoom,roll=-.145*travel+.081*stepout,
             light=light,negative=0.,edge=.31*close+.42*recoil+.46*pulse(t,2.510,.076),clock=t,veil=.86,alpha=visibility)
        if visibility>.001:
            self.ctx.enable_only(gl.BLEND)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.back.render(vertices=3)
            self.ctx.enable_only(gl.NOTHING)
        if launch<1.01:
            self.title.use(2);self.etched.use(3)
            send(self.front,**view,res=self.lens.size,title=2,summit=1,etched=3,time=t,
                 gap=shutter,action=(t+.022)*1.65,wake=wake,launch=launch,bend=close,
                 flash=recoil,stroke=stripe,plane=.81*kick+.63*escape,direction=2 if edging else int(self.design>=3))
            self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
            self.ctx.depth_func='<='
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            if layered:
                self.lens.plate.depth_mask=False
                send(self.front,upper=1)
                self.slats.render(instances=7)
                self.lens.plate.depth_mask=True
                emerge()
                self.title.use(2);self.etched.use(3)
                self.ctx.enable_only(gl.BLEND)
                send(self.front,upper=0)
                self.slats.render(instances=7)
            else:
                send(self.front,upper=0)
                self.slats.render(instances=14)
            self.ctx.enable_only(gl.NOTHING)
        self.lens.style=dict(halation=.047+.084*kick+.056*escape,grain=.56,prism=.0013+.022*kick+.013*escape)
def stills(keys,width=800,design=0,count=1):
    lens=Device(width);scene=Gate(lens,design=design)
    for k in keys:
        budget(ROOT)
        pic=lens.output(scene.draw,k/60.,count)
        Image.fromarray(pic).save(OUT/f'gate-{design}-{k}.png')
if __name__=='__main__':
    cut()
    stills([0,8,15,21,30,39,48,57,72,93,131,150,155,159,164,168,174,184])
