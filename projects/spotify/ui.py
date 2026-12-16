"""Measured mobile interface geometry and glyphs used throughout the film.

Units are nominal points on a 390 by 844.5 phone. Reference plates, normalization
and the cinematic framing choices are documented in the project notes.
"""
from common import *
sys.path.insert(0,str(H.parents[1]/'cinetic-studio/scripts'))
from lettering import shape
INK=0x121212
SURFACE=0x1f1f1f
PILL=0x2a2a2a
WHITE=0xffffff
GRAY=0xb3b3b3
GREEN=0x1ed760
TITLE=550
BODY=428
LABEL=526
PX=195
FONT=H/'media/DMSans.ttf'
@lru_cache(maxsize=1024)
def letters(msg,weight=BODY,kern=-.013):
    return shape(FONT,msg,tracking=kern,axes={'wght':weight,'opsz':18}).place(1000,0,0)
def measure(msg,size=16,wt=BODY,track=-.013):
    return letters(msg,wt,track).advance*size*.001 if msg else 0
def label(c,msg,x,y,size=16,k=WHITE,wt=BODY,a=1.,align=0.,track=-.013):
    if not msg or a<=0:return
    g=letters(msg,wt,track)
    with save(c):
        c.translate(x,y)
        c.scale(size*.001,size*.001)
        if align:c.translate(-align*g.advance,0)
        c.drawPath(g.path,ink(k,a))
def centered(c,msg,x,y,size=16,k=WHITE,wt=LABEL,a=1.,track=-.014):
    label(c,msg,x,y+size*.341,size,k,wt,a,.5,track)
@contextmanager
def stage(c,u=195,v=0,z=3.6,x=960,y=540,roll=0.,yaw=0.,pitch=0.,lens=2500):
    """Project a screen directly with a pinhole camera. Keep the point under a gesture fixed."""
    with save(c):
        c.translate(x,y)
        if roll:c.rotate(roll)
        if yaw or pitch:
            p,q=math.radians(pitch),math.radians(yaw)
            M=sk.Matrix.MakeAll(z*cos(q),z*sin(q)*sin(p),0,
                                 0,z*cos(p),0,
                                 z*sin(q)/lens,-z*sin(p)*cos(q)/lens,1)
            c.concat(M)
        else:c.scale(z,z)
        c.translate(-u,-v)
        yield c
@contextmanager
def about(c,x,y,scale=1.,angle=0):
    with save(c):
        c.translate(x,y); c.scale(scale,scale)
        if angle:c.rotate(angle)
        c.translate(-x,-y)
        yield c
def scale_press(f,hit,depth=.085,down=4,up=10):
    return 1-depth*(smooth(hit-down,hit,f)-out(hit,hit+up,f,2.4))
def cover(n):return src(n+'.png')
def coverage(im,size):
    if im.width()<=size:return im
    px=im.toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    return native(cv.resize(px,(size,size),interpolation=cv.INTER_AREA))
@lru_cache(maxsize=36)
def small_cover(n,size):return coverage(cover(n),size)
@lru_cache(maxsize=5)
def small_current(im,size):return coverage(im,size)
def art(c,n,x,y,s,r=4.,a=1.):
    if a<=0:return
    # Under a projective CTM, the raster backend ignores default mip levels.
    # Measure the actual projected width, then blend adjacent area-filtered
    # resolutions. A moving sleeve never drops back to point sampling.
    p=c.getTotalMatrix().mapPoints([(x,y+s*.5),(x+s,y+s*.5),(x+s*.5,y),(x+s*.5,y+s)])
    w,h=[hypot(p[i+1].x()-p[i].x(),p[i+1].y()-p[i].y()) for i in [0,2]]
    target=max(24,sqrt(max(w*h,0))*1.41)
    is_live=isinstance(n,sk.Image)
    get=small_current if is_live else small_cover
    im=n if is_live else cover(n)
    if target>=im.width()-.5:
        photo(c,im,x,y,s,s,a,r)
        return
    level=floor(math.log2(target)*2.)
    lo=round(2.**(level*.5));hi=min(im.width(),round(2.**((level+1)*.5)))
    t=smooth(lo,hi,target) if hi>lo else 1.
    if t<1.:
        # Source-over on opaque covers. Keep the requested total opacity.
        op=a*(1.-t)/(1.-a*t)
        photo(c,get(n,lo),x,y,s,s,op,r)
    if t>0.:photo(c,get(n,hi),x,y,s,s,a*t,r)
def native(src):
    return sk.Image.fromarray(src,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
@lru_cache(maxsize=3)
def falloff(n):
    """Same radial profile as the optical lights, sampled once at native density."""
    x=(np.arange(n,dtype='float32')+.5)*(2./n)-1.
    d=np.sqrt(x[:,None]**2+x[None,:]**2)
    return np.interp(d,[0.,.26,.69,1.],[255.,102.,16.,0.]).round().astype('uint8')
@lru_cache(maxsize=54)
def glow(k,n):
    alpha=falloff(n)
    b=np.empty((n,n,4),dtype='uint8')
    for i in range(3):b[:,:,i]=cv.convertScaleAbs(alpha,alpha=((k>>(8*i))&255)/255.)
    b[:,:,3]=alpha
    return native(b)
def haze(c,x,y,r,k,a=1.,ry=None):
    if a<=0:return
    if r>27.:
        sy=ry or r
        n=256 if r<96 else 512 if r<245 else 1024
        photo(c,glow(k,n),x-r,y-sy,2*r,2*sy,a)
        return
    with save(c):
        c.translate(x,y)
        if ry:c.scale(1,ry/r)
        dot(c,0,0,r,radial(0,0,r,[(k,1.),(k,.4),(k,.062),(k,0.)],[0.,.26,.69,1.]),a)
@lru_cache(maxsize=12)
def diffuse_rect(w,h,r,radius):
    pad=ceil(radius*3.1)
    z=2.
    ww=ceil(z*(w+pad*2));hh=ceil(z*(h+pad*2))
    c,arr=new_canvas(ww,hh,True)
    c.scale(z,z)
    p=ink(0)
    p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,radius,True))
    c.drawRoundRect(R(pad,pad,w,h),r,r,p)
    return native(arr),pad,ww/z,hh/z
def rounded_shadow(c,x,y,w,h,r=8,alpha=.72,d=5.,radius=8):
    if alpha<=0:return
    img,pad,ww,hh=diffuse_rect(w,h,r,radius)
    photo(c,img,x-pad,y+d-pad,ww,hh,alpha)
@lru_cache(maxsize=5)
def mark_surface(icon,width):
    im=src('mark.png' if icon else 'logo.png')
    if width>=im.width():return im
    px=im.toarray(colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    h=round(width*im.height()/im.width())
    return native(cv.resize(px,(width,h),interpolation=cv.INTER_AREA))
def logo(c,x=960,y=540,w=390,a=1.,icon=False):
    im=src('mark.png' if icon else 'logo.png')
    h=w*im.height()/im.width()
    a0,b0=c.getTotalMatrix().mapPoints([(x-w/2,y),(x+w/2,y)])
    physical=max(1,round(hypot(a0.x()-b0.x(),a0.y()-b0.y())))
    photo(c,mark_surface(icon,physical),x-w/2,y-h/2,w,h,a)
def plus(c,x,y,r,k=WHITE,a=1.,w=None):
    w=w if w else r*.22
    line(c,x-r,y,x+r,y,k,w,a)
    line(c,x,y-r,x,y+r,k,w,a)
def mark(c,x,y,d=28,progress=0.,a=1.,base=WHITE,selected=GREEN):
    if a<=0:return
    if progress<1:
        with about(c,x,y,1-.23*progress,progress*-18):
            dot(c,x,y,d*.436,base,a*(1-progress),d*.088)
            plus(c,x,y,d*.216,base,a*(1-progress),d*.084)
    if progress>0:
        q=progress
        dot(c,x,y,d*.487*smooth(0,.61,q),selected,a*min(1,q*2.7))
        p=smooth(.3,1,q)
        if p>0:
            with save(c):
                c.translate(x,y); c.scale(d,d)
                pts=[(-.236,-.007),(-.068,.15),(.237,-.161)]
                q=.345
                end=1 if p<=q else 2
                t=p/q if end==1 else (p-q)/(1-q)
                e=tuple(lerp(j,h,t) for j,h in zip(pts[end-1],pts[end]))
                poly(c,pts[:end]+[e],0x121212,a,.075)
def triangle(c,x,y,h,k=WHITE,a=1.,r=.055):
    with save(c):
        c.translate(x,y);c.scale(h,h)
        poly(c,[(-.33,-.428),(-.33,-.544,-.227,-.489),(.48,-.062),(.579,0,.48,.062),(-.227,.489),(-.33,.544,-.33,.428)],k,a)
def pause(c,x,y,h,k=WHITE,a=1.):
    for j in [-1,1]:
        box(c,x+h*(.255*j-.134),y-h*.5,h*.268,h,k,a,h*.056)
def skip(c,x,y,s=24,k=WHITE,a=1.,rev=False):
    with save(c):
        c.translate(x,y)
        c.scale((-1 if rev else 1)*s*.04167,s*.04167)
        poly(c,[(-11,-9.6),(-11,-11.9,-8.7,-10.51),(6.37,-1.47),(6.37,-10),(6.37,-11.4,7.77,-11.4),(9.9,-11.4),(11.3,-11.4,11.3,-9.99),(11.3,9.96),(11.3,11.4,9.9,11.4),(7.77,11.4),(6.37,11.4,6.37,10),(6.37,1.47),(-8.7,10.51),(-11,11.9,-11,9.6)],k,a)
def chevron(c,x,y,w=6,k=GRAY,a=1.,angle=0.,sw=1.6):
    with save(c):
        c.translate(x,y)
        if angle:c.rotate(angle)
        poly(c,[(-w*.26,-w*.5),(w*.24,0),(-w*.26,w*.5)],k,a,sw)
def glyph(c,n,x,y,s=24,k=WHITE,a=1.):
    if a<=0:return
    with save(c):
        c.translate(x,y); c.scale(s/24,s/24)
        def L(x,y,X,Y,w=1.85):line(c,x,y,X,Y,k,w,a)
        def P(pts,w=1.85):poly(c,pts,k,a,w)
        if n=='search':
            dot(c,-1.8,-1.8,8.35,k,a,2.04)
            L(4.35,4.35,10.45,10.45,2.04)
        if n=='x':
            L(-6.9,-6.9,6.9,6.9,2.2);L(-6.9,6.9,6.9,-6.9,2.2)
        if n=='back':
            L(10,0,-10,0,1.9);P([(-1.3,-8.7),(-10,0),(-1.3,8.7)],1.9)
        if n=='plus':plus(c,0,0,9.7,k,a,1.84)
        if n=='mix':
            L(-5,10,-5,7.3,1.8);L(-5,1.7,-5,-10,1.8)
            L(5,10,5,-.4,1.8);L(5,-6,5,-10,1.8)
            box(c,-9,2.2,8,4.5,k,a,.9);box(c,1,-5.7,8,4.5,k,a,.9)
        if n=='bars':
            for j,h in enumerate([8,15,20,12,8]):L(-10+5*j,-h/2,-10+5*j,h/2,1.8)
        if n=='more':
            for j in [-1,0,1]:dot(c,j*8,0,1.51,k,a)
        if n=='sort':
            P([(-4.3,-5.4),(0,-9.6),(4.3,-5.4)],2)
            P([(-4.3,5.4),(0,9.6),(4.3,5.4)],2)
            L(-9,0,9,0,2)
        if n=='check':
            P([(-8,0),(-2.2,5.8),(8,-5.8)],2.14)
        if n=='edit':
            for j in [-1,0,1]:L(-10,5*j,10,5*j,1.83)
        if n=='minus':
            dot(c,0,0,9,k,a,1.75);L(-4,0,4,0,1.72)
        if n=='library':
            L(-9.8,-9.8,-9.8,9.8,2.12);L(-3.3,-9.8,-3.3,9.8,2.12)
            P([(3.2,-9.8),(9.8,-6.1),(9.8,9.8),(3.2,9.8),(3.2,-9.8)],1.85)
        if n=='home':
            P([(-10,-3),(0,-10.4),(10,-3),(10,9.8),(3.2,9.8),(3.2,2.4),(-3.2,2.4),(-3.2,9.8),(-10,9.8),(-10,-3)],1.93)
        if n=='share':
            P([(-5,-3),(-8,-3),(-8,10),(8,10),(8,-3),(5,-3)],1.85)
            L(0,-10,0,3)
            P([(-4.6,-5.7),(0,-10),(4.6,-5.7)])
        if n=='download':
            dot(c,0,0,10,k,a,1.77)
            L(0,-5,0,5,1.7);P([(-3.92,1.3),(0,5.21),(3.92,1.3)],1.7)
        if n=='queue':
            box(c,-10,-10,20,5,k,a,2.25,1.86)
            L(-8.5,1.75,8.5,1.75);L(-8.5,8,8.5,8)
        if n=='devices':
            P([(-6,-9),(-10,-9),(-10,7),(-6,7)],1.76)
            box(c,-3,-9,13,18,k,a,1.6,1.78)
            dot(c,3.55,-5.3,1.09,k,a)
            dot(c,3.55,3.08,3.01,k,a,1.72)
        if n=='shuffle':
            P([(-10,-7.2),(-7.3,-7.2),(-5.4,-7.2,-4,-5.4),(-2.35,-3.1)])
            P([(-10,7.4),(-7.5,7.4),(-5.2,7.4,-4.2,5.6),(3.4,-5.4),(4.5,-7.2,6.4,-7.2),(10,-7.2)])
            P([(2.3,3.1),(4.1,5.8),(5.2,7.4,6.5,7.4),(10,7.4)])
            for j in [-7.2,7.4]:P([(7,j-3),(10,j),(7,j+3)])
        if n=='repeat':
            P([(-6.3,6.4),(-8.7,6.4,-10,4.8,-10,2.2),(-10,-5),(-10,-8,-7.3,-8),(7.4,-8),(10,-8,10,-5.4),(10,3.5),(10,6.4,7.2,6.4),(-1.9,6.4)])
            P([(1.2,3.4),(-1.9,6.4),(1.2,9.5)])
        if n=='autostar':
            box(c,-9,-9,18,18,k,a,2.2)
            def star(x,y,r):
                poly(c,[(x,y-r),(x+.18*r,y-.16*r,x+r,y),(x+.17*r,y+.14*r,x,y+r),(x-.12*r,y+.17*r,x-r,y),(x-.17*r,y-.12*r,x,y-r)],WHITE if k==0 else INK,a)
            star(-2,1.3,6.6);star(4,-4,3.3)
def shuffle_time(value):
    s=max(0,int(value))
    return f'{s//60}:{s%60:02}'
def sweep_shader(x,y,offset=0):
    colors=[0x141414,0x535353,0x69696a,0x37373c,0x121215,0x303034,0x717174,0x38383c,0x141414]
    return sk.GradientShader.MakeSweep(x,y,collist(colors),[0,.12,.19,.23,.42,.53,.68,.82,1],localMatrix=sk.Matrix.RotateDeg(offset,(x,y)))
def mixplay(c,x,y,size=48,mixed=1.,playing=False,spin=0,a=1.,tone=GREEN):
    r=size*.5
    with save(c):
        c.translate(x,y);c.scale(size/48,size/48)
        if mixed<1:dot(c,0,0,24,tone,a*(1.-mixed*.5))
        if mixed>0:
            haze(c,0,0,34,GREEN,.24*mixed*a)
            dot(c,0,0,24,0x0c1814,a*mixed)
            dot(c,0,0,23.5,0x78ed8d,a*mixed,.34)
            dot(c,0,0,21.8,GREEN,a*mixed,2.75)
            dot(c,0,0,18.55,sweep_shader(0,0,spin),a*mixed)
            dot(c,0,0,18.55,radial(0,0,18.6,[(0x030304,.95),(0x161618,.31),(0x0b0b0d,.03),(0x070709,.91)],[0,.38,.76,1]),a*mixed)
            for rr in (9.3,10.4,11.8,12.6,13.4,14.4,15.2,16.3,17.4):
                dot(c,0,0,rr,0x2a2a2b,.29*mixed*a,.35)
        k=0 if mixed<.32 else WHITE
        if playing:pause(c,0,0,16.7,k,a)
        else:triangle(c,.61,0,16.1,k,a)
