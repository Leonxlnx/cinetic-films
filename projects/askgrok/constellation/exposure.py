"""Premultiplied RGBA operations used by both the pass-through and the reply."""
from .ink import *

def screen(pg,source,power=1.):
    """Composite an opaque map of reflected light on the current Skia raster.

    Use the equivalent complement-product for Screen. The destination is always
    opaque. The scratch map contains the light in its premultiplied RGB channels.
    """
    base=pg.ready()
    inverse=cv2.convertScaleAbs(source,alpha=-power,beta=255.)
    if inverse.shape[:2]!=base.shape[:2]:
        inverse=cv2.resize(inverse,(pg.w,pg.h),interpolation=cv2.INTER_LINEAR)
    cv2.bitwise_not(base,base)
    cv2.multiply(base,inverse,base,1./255.)
    cv2.bitwise_not(base,base)

def bloom(pg,low,levels,amount):
    light=low.ready()
    h,w=light.shape[:2]
    glow=np.zeros_like(light)
    layers={1:light}
    for sigma,weight in levels:
        factor=1 if sigma<3. else 2 if sigma<8. else 4 if sigma<21. else 8
        if factor not in layers:
            layers[factor]=cv2.resize(light,(round(w/factor),round(h/factor)),interpolation=cv2.INTER_AREA)
        layer=layers[factor]
        scale=layer.shape[1]/w
        # The downsampling step already integrates a small part of the footprint.
        width=math.sqrt(max(.1,(sigma*scale)**2-(.23 if factor>1 else 0.)))
        out=cv2.GaussianBlur(layer,(0,0),width)
        if factor>1:out=cv2.resize(out,(w,h),interpolation=cv2.INTER_LINEAR)
        cv2.addWeighted(glow,1.,out,weight,0.,dst=glow)
    screen(pg,glow,amount)

def over(pg,img,x,y,w,h,opacity):
    """Align the optical tile to device pixels before premultiplied source-over."""
    q=pg.rate
    l,u=round(x*q),round(y*q)
    r,d=round((x+w)*q),round((y+h)*q)
    a=max(l,0)
    b=max(u,0)
    c=min(r,pg.w)
    e=min(d,pg.h)
    if a>=c or b>=e:return
    if r-l!=img.shape[1] or d-u!=img.shape[0]:
        # Preserve subpixel translation when returning from the reduced focal
        # plane. Quantizing the offset here produces a crawl in distant type.
        rw,rh=w*q/img.shape[1],h*q/img.shape[0]
        matrix=np.array([[rw,0.,x*q-a+.5*rw-.5],[0.,rh,y*q-b+.5*rh-.5]])
        src=cv2.warpAffine(img,matrix,(c-a,e-b),flags=cv2.INTER_LINEAR)
    else:src=img[b-u:e-u,a-l:c-l]
    if opacity<.999:src=cv2.convertScaleAbs(src,alpha=opacity)
    layer=pg.ready()[b:e,a:c]
    mask=cv2.bitwise_not(cv2.extractChannel(src,3))
    mask=cv2.merge((mask,mask,mask,mask))
    cv2.multiply(layer,mask,layer,1./255.)
    cv2.add(layer,src,dst=layer)

def soft_ink(pg,path,color,power,sigma,width=None):
    """Draw a world-length stroke at its optical bandwidth, including a full blur apron."""
    density=min(pg.rate,max(.064,1.63/sigma))
    pad=3.45*sigma+(0. if width is None else .5*width)+3./density
    bounds=path.getBounds()
    x=math.floor(max(-pad,bounds.left()-pad)*density)
    y=math.floor(max(-pad,bounds.top()-pad)*density)
    r=math.ceil(min(pad+1920.,bounds.right()+pad)*density)
    d=math.ceil(min(pad+1080.,bounds.bottom()+pad)*density)
    if r-x<2 or d-y<2:return
    paint=inkpaint(color,1.,width)
    sample=Page((r-x)/density,(d-y)/density,density)
    with sample.group(-x/density,-y/density):sample.canvas.drawPath(path,paint)
    tile=cv2.GaussianBlur(sample.ready(),(0,0),sigma*density,borderType=cv2.BORDER_CONSTANT)
    over(pg,tile,x/density,y/density,(r-x)/density,(d-y)/density,power)
