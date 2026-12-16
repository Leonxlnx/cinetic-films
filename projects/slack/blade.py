"""A continuous shutter for the fast sweep across the opening line.

The sweep passes several dozen pixels during a single exposure. Integrate
coverage analytically in the direction of local motion. The ink dots are
anchored to a staggered lattice on the page, so an individual dot can grow
and disappear without leaving a row of false exposures behind it.
"""
from studio import *
from voice import FROST

def profile(y,t,x0):
    q=swing(t,118.5,135.2,.458,2.,2.5)
    origin=mix(x0,-226.,q)
    rush=sin(q*pi)
    k=(y-CY)/CY
    x=origin+109.*rush*(1.54*k*k+np.sin(5.*k-3.1*q)*.31)+36.*rush*np.sin(9.*k+q*7.)-173.*rush
    return q,origin,rush,x

def unit(v):return np.clip(v,0.,1.)
def triangular(v):
    # Cumulative distribution of a center-weighted linear shutter.
    a=1.-unit(abs(v))
    k=.5*a*a
    return np.where(v<0.,k,1.-k)

def rgbf(color):return np.array(rgb(color),np.float32)

def ink(c,t,x0,base,blue,version=0):
    mat=c.getTotalMatrix()
    p=min(1.,max(.32,abs(mat.getScaleX())))
    h=max(1,round(H*p));p=h/H
    A=(np.arange(h,dtype=np.float32)[:,None]+.5)/p
    q,origin,rush,head=profile(A,t,x0)
    seconds=70./360. if version==0 else .115
    before=profile(A,t-seconds*.5,x0)[3]
    after=profile(A,t+seconds*.5,x0)[3]
    span=np.maximum(.87/p,(abs(after-before)*.5))
    spread=abs(rush)**.57
    edge=64.*spread
    top=origin-94.*rush
    initial=(1.-q)**8
    finish=origin+214.*rush+1.+124.*initial
    width=(68.+45.*np.exp(-np.square((A-418.)/154.)))*spread
    left=max(0,floor(float((head-width-span).min()-16.)*p))
    far=max(finish,float((head+edge+span).max())+5.)
    right=min(round(W*p),max(0,ceil(far*p)))
    if right/p<W:
        # Keep a half-pixel of overlap on the opaque side of this strip.
        box(c,max(0.,(right-1.)/p),0.,W+(2.-right)/p,H,base)
    if left>=right:return
    X=(np.arange(left,right,dtype=np.float32)[None,:]+.5)/p
    signed=X-head
    coverage=triangular(signed/span)
    stock=triangular((signed-edge)/span)
    stripe=coverage-stock
    crisp=triangular((signed+1.3)/span)-triangular((signed-1.3)/span)
    highlight=np.minimum(coverage,crisp*.9*spread)

    # Convert the moving boundary to exposure at each fixed print site.
    pitch=15. if version==0 else 17.
    row=np.rint(A/pitch)
    dx=np.mod(X+pitch*.5*(1.-np.mod(row,2.)),pitch)-pitch*.5
    dy=A-row*pitch
    center_x=X-dx
    center_y=A-dy
    ridge=profile(center_y,t,x0)[3]
    depth=unit((ridge-center_x)/np.maximum(.05,width+.20*span))
    radius=pitch*.52*np.power(1.-depth,.57)*min(1.,spread*7.)
    distance=np.hypot(dx,dy)
    alpha=unit((radius-distance)*p+.5)
    alpha*=unit((1.-depth)*12.)
    dots=alpha*(1.-coverage)

    mask=coverage+dots
    out=np.empty((*mask.shape,4),np.uint8)
    lut_y=np.array([-32.,(H+64.)/3-32.,2*(H+64.)/3-32.,H+32.])
    edge_colors=np.array([rgb(i) for i in [0x25B9E6,blue,0x68C4FF,0x237CC3]],np.float32)
    paper=rgbf(base)
    tint=rgbf(blend(0xB9ECFD,base,q))*(1.-initial)+rgbf(blue)*initial
    near=rgbf(0xBFEFF6)
    far=rgbf(0x1B9BDB)
    white=rgbf(FROST)
    run=unit((X-top)/max(1.,finish-top))
    for k in range(3):
        dye=np.interp(A[:,0],lut_y,edge_colors[:,k]).astype('f')[:,None]
        paper_line=tint[k]+run*(paper[k]-tint[k])
        dot=near[k]+depth*(far[k]-near[k])
        x=stock*paper_line+stripe*dye+dots*dot
        x+=highlight*(white[k]-dye)
        out[:,:,k]=np.clip(x+.5,0.,255.).astype('u1')
    out[:,:,3]=(mask*255.+.5).astype('u1')
    img=sk.Image.fromarray(out,colorType=sk.kRGBA_8888_ColorType,
            alphaType=sk.kPremul_AlphaType,copy=False)
    dst=sk.Rect.MakeXYWH(left/p,0.,(right-left)/p,H)
    c.drawImageRect(img,dst,sk.SamplingOptions(sk.FilterMode.kLinear))
