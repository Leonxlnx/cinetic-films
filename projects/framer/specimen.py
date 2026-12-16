"""Typesetter. The selected family and its result share a transforming galley."""
from editor import *
SPOOLS=7

def make_strip(j,size):
    # Different divisions of the same words turn through the lens.
    h=size//3
    surface=sk.Surface(size,h);c=surface.getCanvas()
    if j==0:
        c.clear(color(BLUE))
        c.scale(size/242.,h/39.)
        ui(c,'Instrument Serif',11,19.5,19,W,'Roman')
    elif j==SPOOLS-1:
        c.clear(color(PAGE))
        x,y,w,v=type_box('Roman')
        c.scale(size/w,h/v);c.translate(-x,-y)
        word(c,'Roman')
    else:
        face,ground,ink,alt=[
            ('Text',0x122330,CHALK,0x307CFF),
            ('Italic',0xFF410D,0x2B0305,0xF9D9B6),
            ('Strong',0xFBE6B7,0x40090D,RUST),
            ('Italic',0x290300,0xFAE8C9,VERMILION),
            ('Text',0xC5200A,0xFFD8B4,SOOT)
        ][j-1]
        c.clear(color(ground));c.scale(size/2000.,h/614.)
        w=1680 if j!=3 else 1590
        fit(c,CONTENT,1000-w*.5,71,w,456,ink,face,-.025)
        for x in [80,1920]:
            line(c,x,80,x,519,2.4,ink,.5)
            for k in range(13):
                y=121+32*k
                line(c,x- (13 if k%4==0 else 6),y,x+ (13 if k%4==0 else 6),y,2.35,ink,.89)
        label(c,'0'+str(j),80,551,29,ink,.5)
        label(c,'Rift',1920,551,29,ink,.5)
        line(c,173,568,1827,568,3,alt,.72)
    return pixels(surface)
def gallery(t):
    x,y=point(SWAP-.0001,1200.,373.)
    zoom=view(SWAP-.0001)[2]
    selected=State(t)
    a,b,w,h=selected.bounds
    xe,ye=point(t,a+w/2,b+h/2)
    s=view(t)[2]
    start=(x,y,242.*zoom,39.*zoom)
    stop=(xe,ye,s*w,s*h)
    attrs=trace([
        (SWAP,*start,0.,0.,0.),
        (7.313,882,554,1302,269,.05,.04,.031),
        (7.56,984,522,2302,730,.234,.135,-.174),
        (7.79,968,495,2119,668,.19,-.026,-.14),
        (8.018,928,586,2015,616,-.123,-.079,.035),
        (8.255,963,528,2144,742,-.146,-.111,.108),
        (8.475,956,540,1846,708,-.039,.054,.03),
        (8.633,956,564,1815,722,.028,.017,-.015),
        (8.901,*stop,0.,0.,0.),
        (ROLL_END,*stop,0.,0.,0.)
    ],t)
    turn=trace([(SWAP,0.),(7.356,.038),(7.562,1.14),(7.705,1.52),(8.031,3.588),
                (8.237,4.91),(8.488,6.),(8.562,6.041),(8.697,6.)],t)[0]
    opening=ramp(t,SWAP+.01,7.57)
    closing=ramp(t,8.483,8.89)
    fx=opening*(1.-closing)
    wiggle=(.97*pulse(t,7.605,.205)-.88*pulse(t,8.048,.295)+.026*pulse(t,8.446,.1))*fx
    return dict(extent=tuple(attrs[:4]),axisRot=tuple(attrs[4:]),roll=turn,fx=fx,openness=opening,closeUp=closing,wave=wiggle)
class Galley:
    def __init__(self,ctx,q):
        self.ctx=ctx
        w=2400 if q==2 else 1536
        self.cases=ctx.texture_array((w,w//3,SPOOLS),3)
        for j in range(SPOOLS):self.cases.write(make_strip(j,w),(0,0,j,w,w//3,1))
        self.cases.repeat_x=self.cases.repeat_y=False
        self.cases.build_mipmaps();self.cases.anisotropy=4 if q else 2
        n=203 if q==2 else 103
        coords=np.array(np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,7)),'f').transpose(1,2,0).copy()
        p=self.p=program(ctx,'galley.vert','galley.frag')
        send(p,dict(cases=11,pulp=9))
        self.turn=ctx.vertex_array(p,[(ctx.buffer(coords),'2f','coord')],ctx.buffer(tris(7,n)))
    def draw(self,t):
        self.cases.use(11)
        send(self.p,dict(clock=t,**gallery(t)))
        self.turn.render(instances=SPOOLS)
