"""Convert outline fonts and a four-channel set of surface fields to material textures."""
from paths import *
from PIL import Image,ImageFont,ImageDraw
from scipy import ndimage
import math
SOURCE=[('Anton','COLD',1.22,.047),('Shrikhand','Funk',.96,-.014)]
def wordfont(name,title,stretch,tracking,size=512):
    font=ImageFont.truetype(str(A/(name+'.ttf')),size)
    glyphs=[]
    x0=0.;last=''
    y0,y1=1e6,-1e6
    for ch in title:
        im=Image.new('L',(2*size,2*size))
        d=ImageDraw.Draw(im)
        d.text((size//2,size*5//4),ch,font=font,fill=255,anchor='ls')
        box=im.getbbox()
        img=np.asarray(im.crop(box))
        left=box[0]-size//2;top=size*5//4-box[1]
        height,width=img.shape
        y0=min(y0,top-height);y1=max(y1,top)
        if last:x0+=font.getlength(last+ch)-font.getlength(ch)+size*tracking
        glyphs.append((ch,img,x0+left,top))
        last=ch
    l=glyphs[0][2]
    r=glyphs[-1][2]+glyphs[-1][1].shape[1]
    span=y1-y0
    data=[]
    for ch,img,x,y in glyphs:
        height,width=img.shape
        wide=width*stretch/span
        high=height/span
        cx=(x+.5*width-.5*(r+l))*stretch/span
        cy=(y-.5*height-.5*(y0+y1))/span
        data.append((ch,img,wide,high,cx,cy))
    return data
def glyph_field(img,wide,high,res=640):
    limit=max(wide,high)*1.145
    n,m=round(res*wide/limit),round(res*high/limit)
    field=np.zeros((res,res),'u1')
    y,x=(res-m)//2,(res-n)//2
    field[y:y+m,x:x+n]=cv.resize(img,(n,m),interpolation=cv.INTER_CUBIC)
    field=field[::-1].copy()
    solid=(field>=128).astype('u1')
    plus=cv.distanceTransform(1-solid,cv.DIST_L2,cv.DIST_MASK_PRECISE)
    minus=cv.distanceTransform(solid,cv.DIST_L2,cv.DIST_MASK_PRECISE)
    dist=plus-minus
    dist-=np.sign(dist)*.50
    dist[np.abs(dist)<1.]=.5-field[np.abs(dist)<1.].astype('f')/255.
    dist=cv.GaussianBlur(dist,(7,7),1.42)
    dist*=limit/res
    return np.ascontiguousarray(dist,dtype='f2'),limit
def geometry():
    textures=[];sets=[]
    for name,title,stretch,tracking in SOURCE:
        info=[]
        for ch,img,w,h,x,y in wordfont(name,title,stretch,tracking):
            layer,side=glyph_field(img,w,h)
            info.append((len(textures),x,y,w,h,side))
            textures.append(layer)
        sets.append(info)
    return np.stack(textures),sets
def surface(seed=112,n=768):
    # Tiled, decorrelated sets of ridges, small pits, stress lines and foam.
    rng=np.random.default_rng(seed)
    def field(period):
        grid=rng.standard_normal((period,period)).astype('f')
        xy=np.arange(n,dtype='f')*(period/n)
        u,v=np.meshgrid(xy,xy)
        return cv.remap(grid,u,v,cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
    def fract(start,octaves,ratio):
        return sum(field(start*2**i)*ratio**i for i in range(octaves))
    m=fract(5,7,.64)
    t=fract(13,6,.76)
    u=fract(7,6,.63)
    v=fract(20,6,.68)
    tx,ty=np.meshgrid(np.arange(n,dtype='f'),np.arange(n,dtype='f'))
    a=(tx/n+.016*u)%1.;b=(ty/n+.021*m)%1.
    points=rng.uniform(size=(56,2))
    from scipy.spatial import cKDTree
    # Sparse mineral faces separated by frost veins in the frozen glyphs.
    best=cKDTree(points,boxsize=1.).query(np.stack((a,b),axis=-1),k=2,workers=1)
    d,id=best
    edge=np.clip((d[:,:,1]-d[:,:,0])/.009,0.,1.)
    cracks=(.18+.82*np.clip(.7+t*.62,0.,1.))*np.exp(-5.*edge)
    tile=np.stack((m*.126+.50,t*.122+.5,(.5+.125*v)*.89+cracks*.58,cracks*.69+.25*rng.uniform(size=56)[id[:,:,0]]),axis=2)
    return (np.clip(tile,0.,1.)*255.).astype('u1')
def environment():
    sky=cv.imread(str(A/'kloppenheim_06_puresky.hdr'),cv.IMREAD_UNCHANGED)[:,:,::-1]
    return np.ascontiguousarray(sky,dtype='f2')

