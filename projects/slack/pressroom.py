"""A moving print of the selected cover, at three angles of light.

Full-tone RGB is separated into process inks and sampled by area. The rank
of each distance inside a rotated cell sets its printed coverage. The dots
are fixed to the original artwork, independently of camera position. As the
sheet retreats, the colors resolve into their continuous-tone appearance.
"""
from studio import *
from voice import say,ORANGE,AZURE
from duet import CW,CH,FELT,edition
from journal import COLD,NAVY
from membrane import RGB,BYTE,cv2,clamp,cubic01
from whatprint import print_line,target
from opening import PULP,VIOLET
from proofword import TONE

CONTACT=2385.
READY=2484.
PLATE_Z=.943
SHOWN=1.124
ZONE=(0x079FE3,0x1063B8,0x05378B)
AQUA=0x74D1FC
PROOF=0x273F73

def location(t,method=0):
    q=swing(t,2414.,2481.,.452,2.34,2.83)
    drift=ease(t,CONTACT,2457.)
    z0=3.63 if not method else 4.12
    z=exp(mix(log(z0),log(PLATE_Z),q))
    px=324.-72.*drift
    py=465.+106.*drift
    fx=mix(px,CW*.5,q)
    fy=mix(py,CH*.5,q)
    x=CX+z*(CW*.5-fx)
    y=mix(771.,640.,q)+z*(CH*.5-fy)
    spread=swing(t,2485.,2523.,.46,2.37,2.84)
    x=mix(x,CX,spread)
    y=mix(y,CY,spread)
    z=mix(z,SHOWN,spread)
    return x,y,z

@lru_cache(maxsize=1)
def ranks():
    grid=(np.arange(612,dtype=RGB)+.5)/612.-.5
    rr=grid[None,:]**2+grid[:,None]**2
    hist=np.bincount(np.minimum(4095,(8192.*rr).astype(np.int32)).flatten(),minlength=4096)
    return np.asarray(np.cumsum(hist)/hist.sum(),dtype=RGB)

def rank(x,y,angle,pitch):
    # A true halftone screen. The ranking table also covers dots large
    # enough to overlap the neighboring cells at high ink coverage.
    c=cos(radians(angle))/pitch
    s=sin(radians(angle))/pitch
    xx=x*c+y*s
    yy=y*c-x*s
    fx=xx-np.rint(xx)
    fy=yy-np.rint(yy)
    r2=np.minimum(4095.,(fx*fx+fy*fy)*8192.)
    return ranks()[r2.astype(np.int32)]

class Plates:
    def __init__(self,res):
        self.res=res
        s,c=page(CW,CH,res,None)
        edition(c,1)
        original=np.asarray(s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType))[:,:,:3].copy()
        h,w=original.shape[:2]
        self.contone=original
        self.screen=np.empty((h,w,4),BYTE)
        x=(np.arange(w,dtype=RGB)[None,:]+.5)/res
        pitch=6.8
        angles=(15.,75.,0.,45.)
        for lo in range(0,h,192):
            hi=min(h,lo+192)
            y=(np.arange(lo,hi,dtype=RGB)[:,None]+.5)/res
            row=original[lo:hi].astype(RGB)/255.
            black=1.-row.max(axis=2)
            for channel,angle in enumerate(angles):
                ink=black if channel==3 else 1.-row[:,:,channel]/np.maximum(.001,1.-black)
                pattern=rank(x,y,angle,pitch)
                d=(ink-pattern)*min(15.,res*pitch*.54)
                dots=cubic01(.5+d)
                dots=np.minimum(dots,ink*32.)
                dots=np.maximum(dots,1.-(1.-ink)*32.)
                # A shallow shoulder leaves a trace of paper in the deepest colors.
                amount=dots*.884+.116*ink
                self.screen[lo:hi,:,channel]=BYTE(clamp(amount)*255.+.5)
        # Integrate the area of each ink on the page before reducing it.
        # A continuous blend of area levels suppresses crawling spots as the
        # whole sheet recedes from a macro view to its final printed size.
        self.pyramid=[(self.screen,self.contone)]
        for i in range(2):
            prior=self.pyramid[-1]
            W0=(prior[0].shape[1]+1)//2
            H0=(prior[0].shape[0]+1)//2
            self.pyramid.append(tuple(cv2.resize(x,(W0,H0),interpolation=cv2.INTER_AREA) for x in prior))

    def visit(self,x0,y0,z,ppu,area=True):
        # Restrict the pullback to the visible part of the sheet.
        x1=x0+CW*z;y1=y0+CH*z
        left=floor(max(-2.,x0-1.)*ppu)
        right=ceil(min(W+2.,x1+1.)*ppu)
        top=floor(max(214.,y0-1.)*ppu)
        bot=ceil(min(H+1.,y1+1.)*ppu)
        w=right-left;h=bot-top
        if w<1 or h<1:return
        scale=self.res/(ppu*z)
        ox=((left+.5)/ppu-x0)*self.res/z-.5
        oy=((top+.5)/ppu-y0)*self.res/z-.5
        level=min(2.,max(0.,log2(scale))) if area else 0.
        ilo=int(level)
        ihi=min(2,ilo+1)
        alpha=level-ilo
        def warped(arr):
            ry=arr.shape[0]/self.screen.shape[0]
            rx=arr.shape[1]/self.screen.shape[1]
            matrix=np.array([[scale*rx,0.,(ox+.5)*rx-.5],[0.,scale*ry,(oy+.5)*ry-.5]],np.float64)
            return cv2.warpAffine(arr,matrix,(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,
                borderMode=cv2.BORDER_REPLICATE)
        def sample(channel):
            a=warped(self.pyramid[ilo][channel])
            if alpha<.003:return a
            b=warped(self.pyramid[ihi][channel])
            return cv2.addWeighted(a,1.-alpha,b,alpha,0.)
        x=(np.arange(left,right,dtype=RGB)[None,:]+.5)/ppu
        y=(np.arange(top,bot,dtype=RGB)[:,None]+.5)/ppu
        return sample(0),sample(1),x,y,left/ppu,top/ppu

@lru_cache(maxsize=2)
def plates(scale):
    return Plates(scale)

def press(c,t,method=0):
    cx,cy,z=location(t,method)
    x0=cx-z*CW*.5
    y0=cy-z*CH*.5
    if t<CONTACT:return
    if t>=2476.:
        with save(c,x0,y0,z):
            edition(c,1)
        return
    scale=abs(c.getTotalMatrix().getScaleX())
    ppu=max(.25,min(1.,scale))
    resolution=3.52 if ppu>.672 else 1.65 if ppu>.314 else .825
    image=plates(resolution).visit(x0,y0,z,ppu)
    if image is None:return
    rgbk,continuous,x,y,left,top=image
    elapsed=t-CONTACT
    # The advancing pressure reaches the right side, under 'print', first.
    pathdelay=1.1*(1.-np.cos(x*.0109-.66))+1.21*np.cos(x*.028)
    press_x=np.maximum(.0,np.abs(x-1520.)*.00893+pathdelay)
    strike=elapsed-press_x
    # The repeat screen is aligned in the coordinates of the artwork.
    lead=(H-y)*.028
    path=lead+1.53*np.sin(x*.019+y*.005+.35)
    k=1.-ease(t,2426.,2467.)
    # An unbroken high-key region above the print carries the editorial statement.
    swell=102.*np.sin(x*.0041+.087*t)**2
    warm=46.*np.sin(x*.017-.121*t)**2
    crest=228.+k*(swell+warm)+4.7*np.sin(x*.071+t*.31)*k
    edge=cubic01((y-crest)/(18.+19.*k))
    touch=strike-path
    f1=cubic01(touch/5.23)
    f2=cubic01((touch-8.3)/5.38)
    f3=cubic01((touch-11.81)/6.7)
    f4=cubic01((touch-15.91)/7.71)
    w,h=continuous.shape[1],continuous.shape[0]
    out=np.empty((h,w,4),BYTE)
    floor=1./255.
    black=1.-f4*rgbk[:,:,3]*floor
    # The pitch reaches two mobile pixels at f2450. Most of the ink has
    # already resolved by that point, preserving the colors through motion.
    clarity=ease(t,2429.,2462.)
    # A small amount of base ink carries the raking highlights over the screen.
    clear=.105+.895*clarity
    revealed=f2*.66+f3*.34
    cyan=f1*rgbk[:,:,0]*floor
    for i,channel in enumerate((f1,f2,f3)):
        rate=1.-channel*rgbk[:,:,i]*floor
        if i==0:rate=1.-.978*(1.-rate)
        if i==1:rate*=1.-.284*cyan
        if i==2:rate*=1.-.094*cyan
        screened=rate*black*255.
        val=screened+(continuous[:,:,i]-screened)*clear*revealed
        out[:,:,i]=BYTE(np.clip(val,0.,255.)+.5)
    out[:,:,3]=BYTE(clamp(edge*f1)*255.+.5)
    tex=sk.Image.fromarray(out,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
    dst=sk.Rect.MakeXYWH(left,top,w/ppu,h/ppu)
    with save(c):
        crop(c,x0,y0,CW*z,CH*z)
        c.drawImageRect(tex,dst,sk.SamplingOptions(sk.FilterMode.kLinear))

def trim(c,t,method=0,rule=2.58):
    # Only the printer's tick marks, in pairs outside the four corners.
    strength=ease(t,2471.,2488.)*ease(t,2515.,2493.)
    if strength<.001:return
    cx,cy,z=location(t,method)
    for ix in (-1,1):
        for iy in (-1,1):
            x=cx+ix*z*CW*.5
            y=cy+iy*z*CH*.5
            d=19.+21.*(1-strength)
            w=31.*strength
            for ax,ay in ((ix,0),(0,iy)):
                line(c,(x+ax*d,y+ay*d),(x+ax*(d+w),y+ay*(d+w)),PROOF,rule,strength)
    if method:
        for i,col in enumerate((0x11BBF8,0x124ADA,0x071F73)):
            for sign in (-1.,1.):
                x=cx+(CW*.5*z+45.)*sign
                y=cy+(i-1)*15.
                disc(c,x,y,4.7*strength,col)

def job(c,t,method=0):
    print_line(c,t)
    if t>CONTACT:
        press(c,t,method)
        trim(c,t,method)
def test():
    moments=(2389.,2401.,2412.,2421.,2435.,2446.,2453.,2463.,2479.,2492.,2504.,2537.)
    s,c=page(W*3,4*H,.223,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0.,0.,W,H,0,False)
            job(c,t)
    export(s,D/'cache'/'proof-B.png')
if __name__=='__main__':test()
