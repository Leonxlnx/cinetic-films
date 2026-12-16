"""A checked sentence turns into the very thing it describes.

The dark word is a minimum-thickness region in an actual draped film. The
word 'thinnest.' travels on the exposed paper beneath it. The two meet at
the thinnest part of the projected shape.
"""
from frame import *
import answer as an

NEAR='darkest'
FAR='thinnest.'
TYPE=76.
WT=462
LS=-.023
LINE=63.5
QUOTE_LS=-.018
QTOP=535.
HOLD_X=960.
D_WIDTH=width(NEAR,TYPE,WT,LS)
T_WIDTH=width(FAR,TYPE,WT,LS)
OPTION=0

def install(s):
    if 'etched' in s.parent.setup:return
    import cv2
    cv2.setNumThreads(1)
    # A registered distance transform leaves the real glyph bearings intact.
    # Three samples per final letter pixel, then coverage at the GPU boundary.
    for token,name in ((NEAR,'etched'),(FAR,'thinnest')):
        a,ss,c=plate(1440,576,None)
        stop_clear(c)
        c.scale(3.,3.)
        txt(c,token,240.,96.,TYPE,WHITE,WT,'c',1.,LS)
        if name=='etched':
            inside=np.uint8(a[:,:,3]>=128)
            r=cv2.distanceTransform(1-inside,cv2.DIST_L2,5)
            b=cv2.distanceTransform(inside,cv2.DIST_L2,5)
            px=(r-b)*.333333
            px-=np.sign(px)*.16667
            cov=np.clip((.5+px/68.)*255.+.5,0,255).astype('u1')
        else:cov=a[:,:,3]
        s.stage.register(name,cov)
    s.parent.setup['etched']=True

@dataclass(frozen=True)
class QuoteFrame:
    x:float
    y:float
    w:float
    sz:float
    ls:float
    wet:float
    lift:float
    dark_x:float
    dark_w:float
    thin_x:float
    thin_w:float

def composition(f):
    v=curve(f,608.,650.,(.42,.02,.22,1.))
    size=mix(an.Q_SIZE,LINE,v)
    ls=mix(.0,QUOTE_LS,v)
    w=width(an.QUOTE,size,an.Q_WT,ls)
    x=mix(an.Q_LEFT+an.Q_LEN*.5,960.,v)-w*.5
    y=mix(an.Q_BASE,QTOP,v)
    c=curve(f,643,685,(.48,.01,.19,1.))
    place=x+letter_x(an.QUOTE,NEAR,size,an.Q_WT,ls)
    width_d=width(NEAR,size,an.Q_WT,ls)
    place2=x+letter_x(an.QUOTE,FAR,size,an.Q_WT,ls)
    width_t=width(FAR,size,an.Q_WT,ls)
    return QuoteFrame(x,y,w,size,ls,c,v,place+.5*width_d,width_d,place2+.5*width_t,width_t)
def release(f):
    # The chosen word makes a little space on each side before the liquid
    # reaches it. The two short clauses remain intact while separating.
    a=curve(f,639.,655.,(.36,.014,.45,1.))
    b=curve(f,639.,656.,(.32,.021,.41,1.))
    return 102.*a,110.*b,smooth(f,654.,641.),smooth(f,655.,642.)
def source_elements(c,f,p):
    q=curve(f,608.,636.,(.33,.004,.23,1.))
    if q<1.:
        with alpha(c,1.-q):
            with local(c,0.,p.y-an.Q_BASE-27.*q):
                an.response(c,590.)
                an.header(c,590.,0.)
                an.source(c,590.,0.,False)
    if f<665:
        clear=smooth(f,639.,657.)
        h=p.sz*1.173
        base=tint('#d7e6e5','#dce9e7',p.lift)
        u,v,aL,aR=release(f)
        rect(c,p.x-2.-u,p.y-p.sz*.566,p.w+4.+u+v,h,base,1.+6.*p.lift,1.-clear)
        ink=tint(an.EVIDENCE,INK,p.lift)
        if f<=639:
            txt(c,an.QUOTE,p.x,p.y,p.sz,ink,an.Q_WT,ls=p.ls)
        else:
            before,after=an.QUOTE.split(NEAR)
            xR=p.x+letter_x(an.QUOTE,after,p.sz,an.Q_WT,p.ls)

            txt(c,before,p.x-u,p.y,p.sz,ink,an.Q_WT,a=aL,ls=p.ls)
            txt(c,after,xR+v,p.y,p.sz,ink,an.Q_WT,a=aR,ls=p.ls)
            txt(c,NEAR,p.dark_x,p.y,p.sz,ink,an.Q_WT,'c',smooth(f,659.,650.),p.ls)
def wet_params(f,p):
    # First the highlight itself, then a wet field occupying the screen.
    half=keys(f,[(642.,.5,(.32,.08,.28,1.)),(654.,41.,(.41,.02,.22,1.)),(696.,531.,(.3,.17,.34,1.)),(731.,593.,(.41,.0,.31,1.)),(766.,188.,(.42,.03,.19,1.)),(800.,1.4),(816.,.63)])
    left=curve(f,651,680,(.41,.0,.22,1.))
    x=mix(p.dark_x,960.,left)
    w=mix(p.dark_w*.5+16.,1184.,left)
    y=mix(p.y,540.,left)
    t=(f-638.)/60.
    stretch=watch(f,648.,717.,747.,799.)
    depth=keys(f,[(638.,-.16),(691.,-.019,(.35,.02,.34,1.)),(705.,-.003,(.49,.0,.59,.19)),(715.,.027,(.49,.21,.23,1.)),(746.,1.007),(775.,1.08)])
    printed=smooth(f,640.,642.)*smooth(f,727.,716.)
    sx=mix(p.dark_x,960.,curve(f,660.,696.,(.22,.39,.25,1.)))
    sy=mix(p.y,535.,left)
    scale=mix(p.dark_w/D_WIDTH,1.,smooth(f,655.,690.))
    visible=0.
    if f>=729.:
        x0,y0,scale,visible=thin_params(f,p)
        sx=x0;sy=y0
    return dict(center=(x,y),radius=w,pose=.084*sin(t*.71)-.02,
        time=1.21+t*.61,seed=5,light=-.0215*t,shift=.017,
        exposure=1.07,backdrop=0.,
        control=(half,stretch,printed,depth),extra=(sx,sy,scale,visible))
def opening_amount(f):
    return curve(f,800.,837.,(.4,.014,.19,1.))
def thin_params(f,p):
    a=curve(f,725,756,(.19,.47,.23,1.))
    q=curve(f,766,794,(.37,.0,.22,1.))
    # The ink is reversed exactly once by the moving film. The rising
    # input carries the whole word above its edge while the ink clears.
    lift=111.39*opening_amount(f)
    leave=smooth(f,827.,810.)
    return mix(1061.,960.,a),535.-87.*q-lift,1.,smooth(f,729.,746.)*leave
def draw(s):
    f=s.f
    p=composition(f)
    c=s.start(PAPER)
    source_elements(c,f,p)
    if f<642:return
    install(s)
    if f>=730.:
        x,y,z,vis=thin_params(f,p)
        txt(c,FAR,x,y,TYPE*z,INK,WT,'c',vis,LS)
    s.lay('membrane',**wet_params(f,p))
if __name__=="__main__":
    proof('release-a',[(t,draw) for t in (628,653,674,699,723,751,777,797)],width=576,cols=2,render_width=1280,native=[3,6])


