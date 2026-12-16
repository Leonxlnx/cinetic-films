"""Material-coordinate motion for the thrown pigment sheet."""
from spatter import *
class Pressure:
    """Material map in normalized coordinates. surface.js uses the same law."""
    def __init__(self,t):
        age=self.age=max(.04,t)
        self.width=(1.-exp(-.123*age))*(1.+.079*exp(-.042*(age-7.)))
        self.height=1.+.179*exp(-.065*(age-4.))
        self.wide=.27*exp(-age*.14)
        self.tall=.35*exp(-age*.1)
        self.flick=age*.051*exp(-age*.058)
        self.soften=smooth(age,22.,79.)
    def __call__(self,u,v):
        U=W*u
        V=H*v
        d=U-X
        h=V-SOURCE_Y
        source=X+tanh(d/267.)*221.
        front=1.-exp(-self.age*(.145-.046*tanh(h/287.)))
        radius=hypot(d*.00113,h*.00181)
        bias=smooth(radius,.13,1.1)
        x=lerp(source,U,self.width*(1.-self.wide*bias))
        y=SOURCE_Y+h*front*self.height*(1.-self.tall*bias)
        x+=self.flick*(.019*h)*cos(u*12.+v*7.)
        y+=self.flick*min(1.,radius)*(-17.-41.*sin(u*15.-v*6.))
        y+=self.soften*(28.+52.*cos(u*13.+v*4.))*bias
        x+=self.soften*(d*.039)*sin(u*8.-v*4.)*bias
        return x,y
@memo(None)
def uv_sheet(n,m):
    unit=[(u,v) for u in coords(n) for v in coords(m)]
    return unit,[(u*W,v*H) for u,v in unit]
@memo(8)
def active_sheet(name,n,m):
    # Index only cells that could sample ink. Shifting the sheet changes
    # their destination, never the material UV rectangle or its support.
    im,_=medium(name)
    rgba=im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    h,w=rgba.shape[:2]
    assert (w,h)==(W,H) and rgba.shape[2]==4
    alpha=rgba[:,:,3]
    base=triangles(n,m)
    cells=[]
    for i in range(n):
        for j in range(m):
            lo=max(0,floor(i*W/n)-3)
            hi=min(W,ceil((i+1)*W/n)+3)
            top=max(0,floor(j*H/m)-3)
            bottom=min(H,ceil((j+1)*H/m)+3)
            if alpha[top:bottom,lo:hi].any():
                k=6*(i*m+j)
                cells.extend(base[k:k+6])
    assert len(cells)>len(base)*.10
    return cells
def sheetmesh(c,t,name='wet-glaze',n=39,m=25,deform=None):
    if t<.0:return None
    age=max(.04,t)
    tex,shader=medium(name)
    unit,uv=uv_sheet(n,m)
    spread=Pressure(age)
    if deform is not None:
        points=[deform(*spread(u,v),u,v) for u,v in unit]
    else:points=[spread(u,v) for u,v in unit]
    mesh(c,points,uv,n,m,shader,min(1.,age*3.),active_sheet(name,n,m))
    return points
def pressure_arrow(t):
    if t<0.:
        return route(t,(
            (-37.,802.,653.,-4.,1.02),(-35.,X-(HERO.cx+.095)*SIZE,597.,-4.,1.04),
            (-26.,966.,513.,8.,1.17),(-21.,1027.,523.,6.,1.17),
            (-5.,1178.,613.,-3.,1.3),(0.,1201.,631.,1.,1.31)))
    q=min(1.,t/42.)
    x=1201.+q*230.
    y=631.-4.*q*(1.-q)*334.
    return Spot(x,y,1.+21.*sin(q*3.6),1.31+sin(q*pi)*.31)
def print_word(c,t,size,light=False):
    settle=sin(max(0.,t)*.45)*exp(-.183*max(0.,t))
    sx=1.+.046*settle
    sy=1.-.11*settle
    y=Y+vertical(t+35,'last')*DOM
    org=HERO.locate(size,X,y)
    pen=pig(PAPER if light else DARK)
    if light:pen.setBlendMode(sk.BlendMode.kSrcATop)
    HERO.stamp(c,org,size,sx=sx,sy=sy,anchor=(HERO.cx,0.),brush=pen)
def wet(c,f,kind=0,pointer=True):
    age=f-IMPACT
    if age<0.:print_word(c,age,HEIGHT)
    else:
        age=max(.18,age)
        grains(c,cloud(kind),age,.78)
        layered=age<14.
        if layered:
            print_word(c,age,HEIGHT)
            c.saveLayer(None,None)
        sheetmesh(c,age)
        if layered:
            print_word(c,age,HEIGHT,True)
            c.restore()
        else:label_jump(c,age,0)
    if pointer:arrow(c,pressure_arrow(age))
if __name__=="__main__":
    gated()
    b=Board(1560)
    wet(b.c,2056)
    b.save('proofs/impact-fluid.jpg')
    print(pulse())
