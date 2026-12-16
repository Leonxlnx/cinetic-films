"""Independent static checks of key changeovers on common small viewports."""
from proofs import *
from replay import show
from functools import lru_cache

# These are selected static compositions for examining aliasing, focus and UI.
EXPOSURE=[
    (164,1180,642),(305,1317,481),(414,1277,654),(439,1129,626),
    (538,483,565),(647,613,467),(923,431,475),(1121,686,511),
    (1174,553,555),(1325,392,498),(1415,533,454),(1523,904,460),
    (1647,546,553),(1724,1064,524),(1833,1146,591),(2156,493,415)]
PHONE=[
    (233,954,616),(381,1262,330),(542,446,459),(718,912,550),
    (959,1503,770),(1068,1649,563),(1394,960,495),(1485,160,397),
    (1557,949,336),(1613,1770,438),(1676,922,509),(1881,479,496),
    (2063,960,225),(2127,585,552),(2295,1120,543),(2598,973,540)]
PRESS=[
    (1416,637,459),(1433,579,510),(1444,567,478),(1472,167,478),
    (1516,349,480),(1536,964,461),(1557,961,474),(1586,1312,429),
    (1604,1759,418),(1619,1780,444),(1626,1742,453),(1636,1603,434)]
STITCH=[
    (155,953,516),(160,961,519),(164,323,516),(170,132,621),
    (397,1265,527),(542,396,588),(1485,193,451),(1557,990,422),
    (1626,1766,440),(1828,746,512),(1833,477,534),(1837,759,559),
    (1843,955,713),(2063,954,484),(2125,852,508),(2295,957,541)]
TRANSFER=[
    (152,940,530),(159,921,536),(163,961,562),(168,220,589),
    (1825,973,520),(1833,409,528),(1839,840,562),(1844,960,852)]

def texture(picture,w,h,pan=.0):
    # Simulate one hardware linear fetch per output pixel. Real players may
    # instead antialias with a wider filter or delegate this to an OS overlay.
    im=np.asarray(picture)
    x=(np.arange(w)+.5)*im.shape[1]/w-.5+pan
    y=(np.arange(h)+.5)*im.shape[0]/h-.5
    i=np.int32(x)
    j=np.int32(y)
    u=np.float32(x-i)[None,:,None]
    v=np.float32(y-j)[:,None,None]
    def row(ii):
        a=im[ii[:,None],i[None,:]]
        b=im[ii[:,None],np.minimum(im.shape[1]-1,i+1)[None,:]]
        return a*(1.-u)+b*u
    out=row(j)*(1.-v)+row(np.minimum(im.shape[0]-1,j+1))*v
    return Image.fromarray(np.uint8(np.rint(out).clip(0,255)))
def mini(pic,w=390):
    h=round(w*9/16)
    return pic.resize((w,h),Image.Resampling.BILINEAR)
def patch(pic,x,y,w=378,h=213):
    x=clamp(x-w//2,0,pic.width-w)
    y=clamp(y-h//2,0,pic.height-h)
    return pic.crop((x,y,x+w,y+h))

def interference(pic,w):
    # Judge the normalized residual near the centre of the printed waveform.
    # This number cannot identify every moire pattern. Review both by eye too.
    h=round(w*9/16)
    fast=np.asarray(texture(pic,w,h),dtype='f')
    soft=np.asarray(mini(pic,w),dtype='f')
    changed=np.abs(fast-soft)
    return dict(mean=round(float(np.mean(changed)),3),upper=round(float(np.percentile(changed,98)),3))
def inspect(tag,sheet,cols=4):
    cols=int(cols)
    choices=dict(exposure=EXPOSURE,phone=PHONE,press=PRESS,stitch=STITCH,transfer=TRANSFER)[sheet]
    c=Canvas(W)
    a=Spectrum(c)
    points=[]
    native=[]
    filtered=[]
    spot=[]
    for f,x,y in choices:
        c.start(f)
        show(c,a,f)
        pic=c.image()
        native.append(patch(pic,x,y))
        coded=limited(pic)
        mini360=mini(coded,360)
        filtered.append(mini360)
        if sheet=='phone':
            spot.append(texture(coded,390,219))
            measurements={w:interference(coded,w) for w in (360,390,433)}
            points.append(dict(frame=f,values=measurements))
        if len(native)%4==0:guard.budget(ROOT,10)
    exportjson('test/'+tag+'.json',dict(choices=choices,phone=points))
    path='proof/'+tag
    make_grid(native,cols).save(path+'-crop.png',compress_level=2)
    make_grid(filtered,cols).save(path+'-360.jpg',quality=97,subsampling=0)
    if spot:make_grid(spot,cols).save(path+'-fetch.jpg',quality=97,subsampling=0)
    c.gpu();c.release();size()
if __name__=='__main__':inspect(*sys.argv[1:])
