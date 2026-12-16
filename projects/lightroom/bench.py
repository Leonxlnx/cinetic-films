"""One position per control, gesture, and magnified editorial view."""
from arrival import *
from masks import DOT,SKY
DOT_ON=5.655
TOOL_IN=6.441667
TOOL_OUT=6.526667
SKY_IN=7.968333
SKY_OUT=8.051667
DETECT=8.336667
NEEDLE=11.552
RELEASE=12.926
EV=103
def ev_offset(n):return 119.5*n*.002
def stop_at(t):return int(round(EV*(.78*ease(t,NEEDLE,12.58,1.44)+.22*ease(t,12.212,12.832,1.8))))
def arc(p,q,t,a,b,k=1.86,lift=.0):
    u=ease(t,a,b,k)
    values=[mix(x,y,u) for x,y in zip(p,q)]
    values[1]-=lift*sin(pi*u)
    return tuple(values)
def against(t,a,b):
    return ramp(t,a-.046,a+.022)*(1.-ramp(t,b-.009,b+.048))
def locate(c,w):
    return (DOT[0]-(c[0]-.5)*w,DOT[1]-(c[1]-.5)*w*.5625,w)
def punctuation(t,dot):
    draw=ease(t,DOT_ON,5.984,1.713)
    catch=ease(t,5.969,6.436,1.98)
    radius=dot[2]*exp(log(.207/dot[2])*draw)*exp(log((10.2/187.)/.207)*catch)
    x=mix(dot[0],.518,draw)
    y=mix(dot[1],.497,draw)
    c=(mix(x,.872,catch),mix(y,.518,catch))
    stop=locate(c,10.2/radius)
    dark=-.21+1.21*ease(t,5.789,6.092,1.95)
    stencil=ramp(t,5.786,6.153)
    dull=ramp(t,6.187,6.327)
    blur=draw*2.54
    return stop,(dark,stencil,blur,dull)
def frame(t,dot):
    source,pressure=punctuation(t,dot)
    corner=(1003.,133.8,372.)
    first=(1001.,134.,325.)
    over=(686.,262.,911.)
    light=(937.,399.,516.)
    focus=(994.,431.,348.)
    compare=(817.,321.,712.)
    reveal=(774.,189.,536.)
    if t<TOOL_OUT:view=source
    elif t<7.24:view=arc(source,corner,t,TOOL_OUT,7.208,1.684,12.)
    elif t<SKY_OUT:view=arc(corner,first,t,7.24,8.05,1.66)
    elif t<9.3:view=arc(first,over,t,SKY_OUT,9.034,1.94,-47.)
    elif t<10.76:view=arc(over,light,t,9.73,10.698,1.85,-23.)
    elif t<11.93:view=arc(light,focus,t,10.76,11.632,1.92)
    elif t<13.27:view=arc(focus,compare,t,11.93,13.24,1.926,-19.)
    elif t<13.824:view=arc(compare,reveal,t,13.287,13.808,1.76,-19.)
    else:
        z=ease(t,13.824,14.618,1.85)
        w=reveal[2]*exp(log(40./reveal[2])*z)
        x=806.+(reveal[0]-806.)*(1.-z)**2
        y=148.+(reveal[1]-148.)*(1.-z)**2
        view=(x,y,w)
    return view,pressure
def controls(t,ev):
    mark=ramp(t,DETECT+.13,DETECT+.25)*(1.-ramp(t,NEEDLE-.01,NEEDLE+.087))
    mask=ramp(t,DETECT,DETECT+.571)*(1.-ramp(t,NEEDLE-.02,NEEDLE+.157))
    state=0 if t<TOOL_OUT else 1 if t<SKY_OUT+.109 else 2 if t<NEEDLE+.093 else 3
    scale=.131
    if t<TOOL_OUT:
        pt=arc((1103.,349.),DOT,t,6.136,TOOL_IN,2.1,10.)
        hover=ramp(t,6.344,6.401)
        hand=against(t,TOOL_IN,TOOL_OUT)
        show=ramp(t,6.177,6.258)
        scale=.091
    elif t<SKY_OUT+.109:
        pt=arc(DOT,(1005.,134.),t,6.809,7.836,1.64,28.)
        hover=ramp(t,7.369,7.531)
        hand=against(t,SKY_IN,SKY_OUT)
        show=1.
        scale=.091+.036*ramp(t,6.585,6.954)
    else:
        focus=(1001.5,471.)
        cursor=(1001.5-ev_offset(ev),471.)
        if t<NEEDLE:
            pt=arc((1005.,134.),(1098.,228.),t,8.125,8.886,1.87,-18.)
            pt=arc(pt,focus,t,9.837,11.409,1.72,-9.)
        else:pt=arc(cursor,(1021.,499.),t,13.115,13.67,1.71,2.)
        hand=against(t,NEEDLE,RELEASE)
        show=1.-ramp(t,13.297,13.689)
        scale=.144-.038*ramp(t,10.41,11.229)+.042*ramp(t,12.01,12.945)
        hover=ramp(t,11.12,11.332)*(1.-ramp(t,13.083,13.325))
    pointer=(*pt,scale*(1.-.091*hand),show)
    return dict(state=state,mark=mark,maskAmount=mask,pointer=pointer,hover=hover,hand=hand)
class Bench:
    def __init__(self,lens,arrival=None):
        self.lens=lens;self.ctx=lens.ctx
        self.opening=arrival if arrival is not None else Arrival(lens)
        self.transit=0
        self.dot=self.opening.query.dot
        self.ui=[lens.texture(k) for k in ['edit','add','masked','adjust']]
        self.pic=lens.texture('sky-photo')
        self.depth=lens.texture('sky-range')
        self.graph=lens.texture('profile',False)
        self.numbers=lens.texture('fine-readout' if hasattr(lens,'detail') else 'readout')
        self.pointer=lens.texture('pointer')
        self.p,self.flat=lens.program('bench.frag')
        self.echo=self.ctx.texture(lens.size,4,dtype='f2')
        self.echo.repeat_x=self.echo.repeat_y=False
        self.stage=self.ctx.framebuffer([self.echo],self.ctx.depth_renderbuffer(lens.size))
    def expose(self,t,tm):
        if t<DOT_ON:
            self.opening.draw(t,tm);return
        view,pressure=frame(t,self.dot)
        if pressure[0]<1.:
            self.stage.use()
            self.stage.clear()
            self.opening.draw(t,tm,drop=True)
            self.lens.plate.use()
            self.echo.build_mipmaps(max_level=5)
            self.echo.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        ev=stop_at(t)
        opts=controls(t,ev)
        self.ctx.enable_only(gl.NOTHING)
        for i,tex in enumerate([self.ui[opts['state']],self.pic,self.depth,self.graph,self.numbers,self.pointer,self.echo]):
            tex.use(i)
        if hasattr(self.lens,'detail'):
            self.lens.detail.bind(self.p,('edit','add','masked','adjust')[opts['state']])
        send(self.p,**opts,ev=ev,old=self.dot,field=view,res=self.lens.size,pulse=pressure,macro=ramp(t,13.823,14.617),transit=self.transit,
             ui=0,photo=1,depth=2,profile=3,values=4,cursor=5,scenery=6)
        self.flat.render(vertices=3)
        self.lens.style=dict(halation=.038-.032*ramp(t,5.655,6.152),grain=.42-.21*ramp(t,5.655,6.152),prism=.0)
def boards(keys,w=848,count=1):
    lens=Device(w)
    set=Bench(lens)
    for k in keys:
        budget(ROOT)
        pic=lens.output(set.expose,k/60.,count)
        Image.fromarray(pic).save(OUT/f'bench-{k}.png')
KEYS=[332,339,340,344,348,351,354,357,359,361,364,366,369,372,377,382,386,390,393,399,407,414,421,432,441,461,471,478,482,486,492,498,506,514,524,533,555,578,603,619,635,658,681,692,699,711,724,743,759,774,788,806,829,847,859,872,898]
if __name__=='__main__':boards(KEYS)
