"""A flat brush passes the raised letterforms of the first words.

Two pigments are loaded against a surface cut to the actual heading. Their
height and bending fields are evaluated in local coordinates at 2x density.
The reserve is printed later, directly from the original glyphs.
"""
from common import *
from pigment import cv,np,mix,unit,sm,table,rgb,save_rgba,Oil
from ink import sk,color,pig
from intro import TITLE,HEAD,HEADSIZE
cv.ocl.setUseOpenCL(False)
DENSITY=2
SX,SY=1120,336
W,H=SX*DENSITY,SY*DENSITY
IRON=(0x451b0e,0x762708,0xb63b04,0xe85005,0xfe760d,0xffa036,0xffcb71,0xffe6b8)
INDIGO=(0x080e1a,0x0F1929,0x132442,0x1B345D,0x25457D,0x375A98,0x4C72B9,0x7694CC,0x9FB2D4)
def plate():
    raw=np.zeros((H,W,4),np.uint8)
    info=sk.ImageInfo.Make(W,H,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,raw,W*4)
    c=surface.getCanvas()
    c.clear(0)
    c.scale(DENSITY,DENSITY)
    TITLE.stamp(c,(SX*.5-HEAD.cx*HEADSIZE,SY*.5-HEAD.cy*HEADSIZE),HEADSIZE,0xFFFFFF,part=HEAD)
    covered=(raw[...,3]>=128).astype('u1')
    distance=(cv.distanceTransform(1-covered,cv.DIST_L2,5)-cv.distanceTransform(covered,cv.DIST_L2,5))/DENSITY
    return distance.astype('f4')
def soft(a,s):
    return cv.GaussianBlur(a,(0,0),DENSITY*s)
def grad(x):
    return (cv.Sobel(x,cv.CV_32F,1,0,scale=DENSITY/8.),
            cv.Sobel(x,cv.CV_32F,0,1,scale=DENSITY/8.))
def expose(name='letterpress',seed=369,shear=1.,warmth=1.,shine=.92):
    oil=Oil(W,H,seed)
    x,y=(oil.x+.5)/DENSITY-SX*.5,(oil.y+.5)/DENSITY-SY*.5
    def n(a,b,motion=0):
        return oil.field(a*DENSITY,b*DENSITY,motion*DENSITY)
    d=plate()
    # Tangential direction at a raised contour. Use two radii to avoid
    # discontinuities where opposing faces of an aperture meet.
    dist=soft(d,3.8)
    bed=soft(d,8.35)
    d1,d2=grad(dist)
    g1,g2=grad(bed)
    nb=np.exp(-np.maximum(d,0.)/29.6)
    near=np.exp(-np.maximum(d,0.)/8.7)
    pull=(12.7*g2+4.4*d2+2.6*g1)*nb*shear
    flow=(4.5*np.sin(x*.0067+1.6)+1.4*np.sin(x*.023+y*.018)
         +3.05*n(223,49)+.71*n(67,21)+.16*n(28,11))
    tilt=-.0313*x+4.7*np.sin(.008*x-.19)+.68*y*np.sin(x*.0074)*.078
    # The upper and lower boundaries feel the load before the foot of the type.
    center=6.+tilt
    top=114.+13.*np.exp(-np.square((x+99.)/213.))+6.2*np.sin(x*.009-.74)
    bottom=125.+7.4*np.sin(x*.0058+.24)+4.3*np.sin(x*.014+.95)
    speed=(.06-.18*np.cos(y*.016))*np.sin((x+y*.6)*.008)
    curve=(y-center+flow*.67)/np.where(y<center,top,bottom)
    warp=(flow-tilt-pull+2.2*(curve+.28)*np.cos(x*.0049+curve*.52)
          +2.6*speed)
    # Long flat hairs split into groups where the handle turns.
    mass=n(425,77,warp)
    tour=n(214,23.5,warp)
    breakage=n(69,12.7,warp)
    ribs=n(246,5.1,warp)
    bristle=n(172,2.2,warp)
    fringe=n(106,1.08,warp)
    dry=n(31,.66,warp)
    tooth=n(2.33,1.41)
    grain=n(.59,.51)
    coarseness=sm(np.abs(curve),.57,1.1)
    whip=bristle*.56+fringe*.45+dry*.24+ribs*.28
    spread=1.5*mass+1.9*tour+.75*breakage+1.7*bristle+fringe+.7*ribs+.39*dry
    outer=(.927-.045*curve-np.abs(curve))*119.+spread*(.76+coarseness*.45)
    # The start is rounded where the hairs bend. Fine separate hairs yield
    # uneven lengths at the trailing edge. The outline is never rectangular.
    head=-475.+.00119*(y+20.)**2+.023*y+3.1*bristle+2.*fringe+5.25*tour+4.*ribs
    tail=(458.-.00146*(y+19.)**2-.056*y+14.2*ribs+8.8*tour+9.4*bristle
          +7.62*fringe+4.4*dry+1.38*tooth+1.29*grain)
    run=np.minimum(x-head,tail-x)
    contact=np.minimum(outer,run)
    pressure=sm(contact,-2.36,3.57)
    tails=sm(whip+breakage*.05+dry*.22,.56,1.24)
    light=sm(outer,-10.,-1.)*sm(run,-36.,1.)*tails*.78
    alpha=np.maximum(pressure,light)
    gaps=sm(-fringe-.35*dry-.17*grain,.63,1.56)
    alpha*=1.-gaps*(.55*sm(outer,21.,-2.)+.5*sm(run,59.,-9.))
    alpha*=sm(np.abs(x),552.,534.)*sm(np.abs(y),166.,159.)
    alpha=unit(alpha)
    # One ribbon of iron oxide under the blue, pulled into the same flow.
    # A thin twist can break its orange edge into separate strands.
    foot=(y-center+flow*.61-pull*.379)/bottom
    line=(.691+.081*np.sin(x*.0067-.27)+.027*np.sin(x*.016+.46)
          +.019*tour+.011*breakage+.015*ribs+.007*bristle+.003*fringe)
    strength=(foot-line)*119.+1.8*whip
    orange=sm(strength,-1.23,1.6)*warmth
    amber=sm(foot,.802,.935)
    small=sm(foot,line-.194,line-.137)*sm(foot,line-.124,line-.10)*.75
    small*=sm(-tour+whip*.42,.63,1.74)*sm(d,15.,53.)
    filaments=sm(whip+dry*.08,.69,1.43)*sm(strength,-14.,-3.)
    contrast=unit(np.maximum(np.maximum(orange,small),filaments*.83))
    tone=.44+.092*mass+.046*tour+.027*ribs+.018*bristle+.003*dry-.017*curve
    tone+=.055*np.sin(x*.013+foot*1.65)-.075*np.cos(x*.0036-1.6*foot)
    tone+=.055*sm(whip,.29,1.01)+.071*sm(outer,12.,1.)
    # Dark pools sit immediately outside each cap and counter.
    tone+=.083*nb-.198*near+.132*sm(near,.59,.78)*sm(near,1.,.82)
    albedo=table(INDIGO,tone)
    f=.54+.074*mass-.039*tour+.046*whip+.155*amber+.07*np.sin(x*.013)*np.sin(foot*2.)
    albedo=mix(albedo,table(IRON,f),contrast[...,None])
    # A surface with a small meniscus at the reserve and minor ridges where
    # the bristles separate. Evaluate one long studio light and a lower bounce.
    depth=(.5+.173*mass+.075*tour+.058*ribs+.033*bristle+.02*fringe+.006*grain)
    depth+=.071*np.exp(-((whip-.45)/.28)**2)+.18*sm(outer,9.,1.)+.14*contrast
    depth+=.42*np.exp(-((d-2.94)/2.75)**2)-.33*sm(d,3.3,-1.25)
    depth*=alpha
    nx,ny=grad(soft(depth,.61))
    scale=5.8
    nx*=-scale
    ny*=-scale
    nz=(1.+nx*nx+ny*ny)**(-.5)
    nx*=nz
    ny*=nz
    lit=.775*nz-.16*nx-.612*ny
    side=unit(.905*nz+.133*nx+.403*ny)**33
    spec=unit(.91*nz-.068*nx-.406*ny)**42
    diffuse=.959+.209*(lit-.63)+.014*tooth+.017*grain
    color0=albedo*diffuse[...,None]
    color0+=((.044*side+.087*spec)*shine)[...,None]*(rgb(0xfff8ea)-.71*color0)
    # One additional specular pass while the brush is still pressing.
    bright=unit(.65*spec+.32*side+.124*sm(whip,.81,1.3))
    bright*=.17+.23*sm(d,24.,.6)
    extra=np.empty_like(color0)
    extra[:]=rgb(0xfffbef)
    print(name,round(float(np.mean(alpha)),3),round(float(np.mean(contrast*alpha)),4),flush=True)
    save_rgba(name,np.clip(np.round(np.dstack((color0,alpha*255.))),0,255).astype('u1'))
    save_rgba(name+'-shine',np.clip(np.round(np.dstack((extra,alpha*bright*255.))),0,255).astype('u1'))
    pulse()
if __name__=="__main__":
    gated()
    expose()
    if 'studies' in sys.argv:expose('letterpress-alt',764,1.26,.94,.836)
