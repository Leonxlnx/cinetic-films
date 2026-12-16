"""Analytic layout and a discrete vector shutter for a single changing type outline.

For glyph shapes which change size quickly, translating the whole glyph is incorrect.
Integrate its coverage instead. Each temporal tap rasterizes a clean vector shape.
Use this only where two-dimensional position and scale actually warrant it.
"""
from movement import *

def path_bounds(q):
    b=q.computeTightBounds()
    return (b.left(),b.top(),b.right(),b.bottom())

def points_dist(a,b):
    # For no rotation, corresponding corners bound all intermediate contour speeds.
    x,y,X,Y=a
    u,v,U,V=b
    return max(math.hypot(x-u,y-v),math.hypot(X-U,Y-V),
               math.hypot(x-u,Y-V),math.hypot(X-U,y-v))

def shutter_width(t,pose,rate,exposure=.31,span_limit=56.,step=.80):
    """Choose the frame fraction by the fastest visible point of this pass."""
    start=pose(t-.5*exposure)
    stop=pose(t+.5*exposure)
    distance=points_dist(start.ink,stop.ink)
    scale=min(1.,span_limit/max(.0001,distance))
    travel=distance*scale*rate
    count=1 if travel<1. else min(93,math.ceil(travel/step))
    return exposure*scale,count

def taps(count):
    """Split unit opacity exactly, distributing residual channel steps evenly."""
    if count==1:return ((0.,255),)
    result=[]
    prev=0
    for i in range(count):
        tau=(i+.5)/count-.5
        level=round(255.*(i+1)/count)
        result.append((tau,level-prev))
        prev=level
    return result

def store_alpha(w,h):
    data=np.zeros((h,w),'uint8')
    coverage=sk.ImageInfo.Make(w,h,sk.kAlpha_8_ColorType,sk.kPremul_AlphaType)
    target=sk.Surface.MakeRasterDirect(coverage,data,w)
    if target is None:raise RuntimeError('Skia A8 unsupported')
    return target,data

def coverage_mask(page,t,place,exposure=.31,span_limit=57.,step=.825):
    """
    Return premultiplied A8 coverage. The exposure remains local to the moving glyph.
    Any fully covered pixel stays at 255 for every sample count.
    """
    duration,count=shutter_width(t,place,page.rate,exposure,span_limit,step)
    target,data=store_alpha(page.w,page.h)
    canvas=target.getCanvas()
    canvas.scale(page.rate,page.rate)
    paint=sk.Paint(AntiAlias=True,Color=0xffffffff)
    paint.setBlendMode(sk.BlendMode.kPlus)
    for tau,weight in taps(count):
        contour=place(t+tau*duration)
        paint.setAlpha(weight)
        canvas.drawPath(contour.path,paint)
    target.flushAndSubmit()
    return data

def cover(page,plate,data):
    if data.shape!=(page.h,page.w) or data.dtype!=np.uint8:raise ValueError('mask geometry')
    # Preserve the identical, possibly fractional edge in background and foreground.
    # This avoids applying an antialiased edge twice to two different type fields.
    pix=plate.ready()
    image=sk.Image.fromarray(data.reshape(page.h,page.w,1),colorType=sk.kAlpha_8_ColorType,
                             alphaType=sk.kPremul_AlphaType,copy=False)
    paint=sk.Paint(AntiAlias=False)
    paint.setBlendMode(sk.BlendMode.kDstIn)
    canvas=plate.canvas
    canvas.save()
    try:
        canvas.resetMatrix()
        canvas.drawImage(image,0.,0.,sk.SamplingOptions(),paint)
    finally:
        canvas.restore()
    page.paste(plate)

def tinted(page,alpha,color):
    image=sk.Image.fromarray(alpha.reshape(page.h,page.w,1),colorType=sk.kAlpha_8_ColorType,
                            alphaType=sk.kPremul_AlphaType,copy=False)
    paint=sk.Paint(AntiAlias=False,Color=tone(color))
    canvas=page.canvas
    canvas.save()
    try:
        canvas.resetMatrix()
        canvas.drawImage(image,0.,0.,sk.SamplingOptions(),paint)
    finally:
        canvas.restore()

def closing_rule(page,plate,start,end,axis=0,reverse=False):
    """Apply the exact cumulative coverage of a moving straight edge.

    Positions are the two shutter endpoints in design units. The source plate only
    affects the covered side. Use this for a real transition between the two native
    backgrounds where text still has to read through the crossing.
    """
    a,b=sorted((start*page.rate,end*page.rate))
    size=page.w if axis==0 else page.h
    loc=np.arange(size,dtype='float64')+.5
    scale=max(1.,b-a)
    midpoint=(a+b)*.5
    q=np.clip(.5+(midpoint-loc)/scale,0.,1.)
    if reverse:q=1.-q
    q=np.rint(q*255.).astype('uint8')
    alpha=np.broadcast_to(q[None,:] if axis==0 else q[:,None],(page.h,page.w)).copy()
    cover(page,plate,alpha)

def motion_letter(page,t,place,color,exposure=.33,maximum=47.):
    duration,count=shutter_width(t,place,page.rate,exposure,maximum)
    if count==1:page.text(place(t),color)
    else:tinted(page,coverage_mask(page,t,place,exposure,maximum),color)

def selfcheck():
    for k in (1,2,7,23,39):
        assert sum(v for _,v in taps(k))==255
    target=Page(150.,72.,back=BLACK)
    fake=lambda u:words('O',80.+u*22.,75.+u*3.,36.,'reader')
    a=coverage_mask(target,0.,fake)
    assert a.max()==255 and a.min()==0
    tinted(target,a,0x82d0ff)
    assert np.all(target.ready()[a==255,:3]==np.array([130,208,255]))
    q=Page(150.,72.,back=0x143050)
    plate=Page(150.,72.,back=WHITE)
    cover(q,plate,a)
    assert np.all(q.ready()[a==255,:3]==255)
    assert np.all(q.ready()[a==0,:3]==np.array([20,48,80]))
    test=Page(144.,21.,back=BLACK)
    end=Page(144.,21.,back=WHITE)
    closing_rule(test,end,65.,88.)
    profile=test.ready()[10,:,0].astype(int)
    assert profile[0]==255 and profile[-1]==0 and max(np.diff(profile))==0
    assert min(np.diff(profile))>=-12
    print('A8 mask, tint, exact residual, and edge crossing passed.')

if __name__=='__main__':selfcheck()
