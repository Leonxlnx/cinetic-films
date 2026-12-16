"""Move to a different original on the filmstrip. Select its water."""
from bench import *
from duskui import FRAME_A,FRAME_B,LANDSCAPE,WATER,CREATE
NEW_ON,NEW_OFF=25.776667,25.863333
LAND_ON,LAND_OFF=26.828333,26.913333
WATER_ON,WATER_OFF=27.471667,27.551667
CREATE_ON,CREATE_OFF=28.225,28.308333
START=24.5
WAVE=30.
OPEN=(1001.-.218*(286/.417),103.+.246*(286/.417)*.5625,286./.417)
MATCH=(563.,341.,192.)
def layout(t):
    strips=(494.,571.,456.)
    two=(716.,330.,875.)
    option=(989.,225.,386.)
    water=(996.,371.,369.)
    apply=(1028.,452.,316.)
    wet=(621.,291.,837.)
    full=(495.,296.,704.)
    if t<25.637:v=arc(OPEN,strips,t,24.49,25.256,1.88,-27.)
    elif t<26.442:v=arc(strips,two,t,25.877,26.461,1.86,24.)
    elif t<26.945:v=arc(two,option,t,26.44,26.851,1.67,-15.)
    elif t<27.563:v=arc(option,water,t,26.945,27.397,1.72,-6.)
    elif t<28.37:v=arc(water,apply,t,27.627,28.158,1.72,13.)
    elif t<29.112:v=arc(apply,wet,t,28.37,29.085,1.79,18.)
    elif t<29.419:v=arc(wet,full,t,29.082,29.446,1.597,-1.)
    else:
        f=ease(t,29.423,30.009,1.88)
        w=full[2]*exp(log(MATCH[2]/full[2])*f)
        v=mix(full[0],MATCH[0],f),mix(full[1],MATCH[1],f),w
    return v
def gesture(t):
    state=0 if t<NEW_OFF else 1 if t<LAND_OFF else 2 if t<CREATE_OFF+.03 else 3
    h=(0.,0.,0.,0.)
    if state==0:
        q=arc((812.,403.),(424.,611.),t,24.762,25.23,1.7,-45.)
        pt=arc(q,(594.,568.),t,25.189,25.757,1.91,18.)
        h=(ramp(t,25.364,25.489),against(t,NEW_ON,NEW_OFF),0.,0.)
    elif state==1:
        pt=arc((594.,568.),LANDSCAPE,t,26.102,26.808,1.75,2.)
        h=(.0,.0,ramp(t,26.642,26.792),against(t,LAND_ON,LAND_OFF))
    elif state==2:
        pt=arc(LANDSCAPE,WATER,t,26.948,27.435,1.76,-4.)
        pt=arc(pt,CREATE,t,27.735,28.204,1.77,29.)
        h=(ramp(t,28.026,28.153),against(t,CREATE_ON,CREATE_OFF),ramp(t,27.24,27.401),against(t,WATER_ON,WATER_OFF))
    else:pt=arc(CREATE,(1101.,539.),t,28.41,28.74)
    press=h[1]+h[3]
    scale=.119+.051*ramp(t,25.866,26.231)-.056*ramp(t,26.301,26.759)
    opacity=ramp(t,24.817,25.046)*(1.-ramp(t,28.49,28.767))
    pointer=(*pt,scale*(1.-.088*press),opacity)
    picked=ramp(t,WATER_OFF-.016,WATER_OFF+.036)
    alpha=ramp(t,WATER_OFF,27.792)*(1.-ramp(t,29.551,29.89))
    mark=ramp(t,28.356,28.56)*(1.-ramp(t,29.391,29.527))
    return dict(pointer=pointer,action=h,state=state,stateAt=(picked,alpha,mark))
class Filmstrip:
    def __init__(self,lens,photo=None,water=None,bench=None,color=None):
        self.lens=lens;self.ctx=lens.ctx
        self.pic=lens.texture('sky-photo') if bench is None else bench.pic
        self.day=lens.texture(np.load(TEX/'distribution.npy')[None,:,:],False) if color is None else color.profile
        self.dusk=lens.texture('lake') if photo is None else photo
        self.water=lens.texture('banks') if water is None else water
        self.night=lens.texture('dusk-graph',False)
        self.pointer=lens.texture('pointer') if bench is None else bench.pointer
        self.pages=[lens.texture('overlay') if color is None else color.panel,lens.texture('add') if bench is None else bench.ui[1],
                    lens.texture('landscape'),lens.texture('wet')]
        self.bar=lens.texture('fine-strip' if hasattr(lens,'detail') else 'strip')
        self.p,self.flat=lens.program('strip.frag')
    def expose(self,t,tm):
        view=layout(t);opts=gesture(t)
        i=opts['state']
        self.ctx.enable_only(gl.NOTHING)
        for k,tex in enumerate([self.pages[i],self.pic,self.dusk,self.water,self.night if i else self.day,self.bar,self.pointer]):
            tex.use(k)
        if hasattr(self.lens,'detail'):
            self.lens.detail.bind(self.p,('overlay','add','landscape','wet')[i])
        send(self.p,**opts,field=view,res=self.lens.size,time=t,pane=0,day=1,dusk=2,water=3,graph=4,bar=5,cursor=6)
        self.flat.render(vertices=3)
        f=ramp(t,START,25.185)
        self.lens.style=dict(halation=.043-.037*f,grain=.46-.22*f,prism=.002*(1.-f))
def stills(keys,width=800,count=1):
    lens=Device(width);scene=Filmstrip(lens)
    for k in keys:
        budget(ROOT)
        pic=lens.output(scene.expose,k/60.,count)
        Image.fromarray(pic).save(OUT/f'strip-{k}.png')
KEYS=[1470,1492,1506,1516,1528,1544,1553,1569,1579,1586,1596,1606,
      1612,1619,1624,1634,1644,1651,1661,1674,1683,1695,1706,1714,
      1720,1734,1747,1758,1764,1772,1782,1790,1799,1800]
if __name__=='__main__':stills(KEYS)
