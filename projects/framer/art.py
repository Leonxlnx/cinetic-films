"""Type, colour management, and the Rift field journal."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PROJECT=HERE if HERE.name!='sealed' else HERE.parents[2]
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
import ink
from ink import *
from timing import *
import cv2 as cv
cv.setNumThreads(1)
D=PROJECT/'private'
S=PROJECT/'scratch'
S.mkdir(exist_ok=True)
CREAM=0xFFF0CF
CHALK=0xFFF8E8
SOOT=0x21100E
RUST=0xBD1809
VERMILION=0xFF380D
SUN=0xFFCA65
VINE=0x430407
BLUE=0x0099FF
standard_face=ink.face
@lru_cache(None)
def face(k):
    if k not in ('Roman','Italic'):return standard_face(k)
    fn=D/(k+'.ttf')
    tf=sk.Typeface.MakeFromFile(str(fn))
    if not tf:raise ValueError(fn)
    em=tf.getUnitsPerEm()
    return hb.Font(hb.Face(fn.read_bytes())),sk.Font(tf,em),em
ink.face=face
def trace(keys,t):
    """Monotone C1 cubic through absolute-time samples."""
    if t<=keys[0][0]:return np.asarray(keys[0][1:],dtype='f')
    if t>=keys[-1][0]:return np.asarray(keys[-1][1:],dtype='f')
    j=next(i for i,v in enumerate(keys) if v[0]>t)
    a=np.asarray(keys[j-1],dtype='f');b=np.asarray(keys[j],dtype='f')
    low=np.asarray(keys[max(0,j-2)],dtype='f')
    high=np.asarray(keys[min(len(keys)-1,j+1)],dtype='f')
    delta=b[0]-a[0];u=(t-a[0])/delta
    def slope(a,b):return (b[1:]-a[1:])/max(.0001,float(b[0]-a[0]))
    def tan(x,y):
        return np.where(x*y<=0.,0.,np.sign(x)*(2.*np.abs(x*y)/(np.abs(x)+np.abs(y)+1e-8)))
    v=slope(a,b)
    left=tan(slope(low,a),v);right=tan(v,slope(b,high))
    return mix(a[1:],b[1:],u*u*(3.-2.*u))+delta*u*(1-u)*((1-u)*left-u*right)
def bounds(q):
    b=q.computeTightBounds()
    return b.x(),b.y(),b.width(),b.height()
def fit(c,s,x,y,w,h,i=CHALK,k='Roman',ls=-.03,o=1.,outline=0.,draw=True):
    q=s if isinstance(s,sk.Path) else shape(s,k,ls)[0]
    a,b,u,v=bounds(q)
    if w is None:w=u*h/v
    if h is None:h=v*w/u
    if u==0 or v==0:return sk.Path()
    m=sk.Matrix.MakeAll(w/u,0,x-a*w/u,0,h/v,y-b*h/v,0,0,1)
    f=sk.Path(q)
    f.transform(m)
    if draw and c is not None and o>0:c.drawPath(f,paint(i,o,outline))
    return f
def text_width(s,h,k='Roman',ls=-.03):
    _,_,w,v=bounds(shape(s,k,ls)[0]);return w*h/v
def label(c,s,x,y,h,i=CHALK,align=0,k='Strong',ls=-.02,o=1):
    w=text_width(s,h,k,ls)
    return fit(c,s,x-align*w,y,w,h,i,k,ls,o)
def text_path(c,arr,i=CHALK,o=1.,stroke=0):
    p=sk.Path()
    for points in arr:
        p.moveTo(*points[0])
        for q in points[1:]:
            if len(q)==2:p.lineTo(*q)
            else:p.cubicTo(*q)
        p.close()
    p.setFillType(sk.PathFillType.kEvenOdd)
    if c is not None and o>0:c.drawPath(p,paint(i,o,stroke))
    return p
@lru_cache(None)
def mast():
    # 1600 x 636 in letter space. Short bracketed serifs cut into a broad
    # sculptural face. The I shares its vertical stroke with the journal spine.
    R=[(0,0),(235,0),(387,0,460,55,460,151),(460,255,381,304,261,311),(261,315),
       (375,321,426,345,441,446),(455,538),(457,599,470,619,482,621),(482,636),
       (399,636),(325,636,304,579,294,495),(283,407),(274,334,250,316,196,316),
       (196,565),(196,612,204,618,250,621),(250,636),(0,636),(0,621),
       (47,618,53,612,53,566),(53,72),(53,28,47,19,0,15)]
    eye=[(196,17),(196,298),(217,298),(278,298,306,253,306,157),(306,52,281,17,217,17)]
    I=[(494,0),(756,0),(756,15),(705,20,698,25,698,73),(698,565),(698,612,705,617,756,621),
       (756,636),(494,636),(494,621),(547,617,554,610,554,565),(554,72),(554,26,547,20,494,15)]
    F=[(770,0),(1167,0),(1170,203),(1156,203),(1131,81,1083,18,997,18),(968,18),
       (968,301),(976,301),(1044,301,1071,254,1082,173),(1096,173),(1096,456),
       (1082,456),(1072,371,1043,320,976,320),(968,320),(968,546),
       (968,612,983,617,1058,621),(1058,636),(770,636),(770,621),
       (815,618,824,612,824,564),(824,73),(824,26,818,20,770,15)]
    T=[(1182,0),(1600,0),(1600,216),(1586,216),(1563,94,1527,26,1464,18),
       (1464,560),(1464,612,1473,618,1536,621),(1536,636),(1246,636),(1246,621),
       (1309,618,1319,612,1319,560),(1319,18),(1252,26,1220,94,1196,216),(1182,216)]
    return tuple(text_path(None,a) for a in ((R,eye),(I,),(F,),(T,)))
def title(c,x,y,w,h,i=CHALK,o=1,stroke=0,skip='',pitch=None):
    xf(c,x,y,w/1600,sy=h/636)
    for k,q in enumerate(mast()):
        if 'RIFT'[k] in skip:continue
        c.save()
        if pitch:pitch(c,k)
        c.drawPath(q,paint(i,o,stroke*1600/w))
        c.restore()
    c.restore()
def sheet(w=960,h=None):
    h=h if h is not None else w*9//16
    surface=sk.Surface(w,h)
    c=surface.getCanvas()
    c.scale(w/1920,w/1920)
    return surface,c
def pixels(surface):
    return surface.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType)[:,:,:3].copy()
def encode(path,image,quality=96):
    params=[cv.IMWRITE_PNG_COMPRESSION,2] if Path(path).suffix=='.png' else [cv.IMWRITE_JPEG_QUALITY,quality]
    if not cv.imwrite(str(path),image[:,:,::-1],params):raise IOError(path)
def grade(im,look):
    if look=='natural':return im
    if look=='slate':
        key=[0,24,46,74,128,165,207,255]
        palette=[0x14080A,0x21100F,0x52150F,0xA5250E,0xF6521D,0xFF8432,0xFFBF65,0xFFF5DD]
    elif look=='saffron':
        key=[0,20,46,68,100,140,188,234,255]
        palette=[0x330507,0x4D0303,0x970E05,0xDA2304,0xF93D0F,0xFF7016,0xFFAA31,0xFFE599,0xFFF8DC]
    else:
        key=[0,18,35,60,99,142,176,223,255]
        palette=[0x100607,0x1B0807,0x350D08,0x731710,0xCB3216,0xF45E23,0xFC933D,0xFFDB85,0xFFFBDA]
    table=np.array([np.interp(np.arange(256),key,x) for x in np.array(list(map(rgb,palette))).T],np.uint8).T
    l=cv.transform(im,np.array([[.37,.54,.09]],np.float32))
    mapped=cv.applyColorMap(l,table.copy().reshape(256,1,3))
    return cv.addWeighted(mapped,.91,im,.09,0)
@lru_cache(8)
def plate(name='walls',look='red',size=1800):
    if not (D/(name+'.jpg')).exists():raise FileNotFoundError(name)
    flags=cv.IMREAD_REDUCED_COLOR_4 if size<=760 else (cv.IMREAD_REDUCED_COLOR_2 if size<=1500 else cv.IMREAD_COLOR)
    im=cv.imread(str(D/(name+'.jpg')),flags)
    if not im.size:raise ValueError(name)
    w=min(size,im.shape[1])
    h=round(w/im.shape[1]*im.shape[0])
    if w<im.shape[1]:im=cv.resize(im,(w,h),interpolation=cv.INTER_AREA)
    im=grade(cv.cvtColor(im,cv.COLOR_BGR2RGB),look)
    return sk.Image.fromarray(cv.cvtColor(im,cv.COLOR_RGB2RGBA),colorType=sk.kRGBA_8888_ColorType)
def crop(c,img,x,y,w,h,z=1,cx=.5,cy=.5,o=1.):
    iw,ih=img.width(),img.height()
    zoom=max(w/iw,h/ih)*z
    sw,sh=w/zoom,h/zoom
    sx,sy=min(iw-sw,max(0,cx*iw-sw*.5)),min(ih-sh,max(0,cy*ih-sh*.5))
    blit(c,img,x,y,w,h,o,rect(sx,sy,sw,sh))
def arrow(c,x,y,d,i=CHALK,rot=-45,weight=.072):
    xf(c,x,y,d,rot)
    p=sk.Path().moveTo(-.52,0).lineTo(.48,0).moveTo(.08,-.4).lineTo(.48,0).lineTo(.08,.4)
    pen=paint(i,1,weight)
    pen.setStrokeCap(sk.Paint.kButt_Cap)
    pen.setStrokeJoin(sk.Paint.kMiter_Join)
    c.drawPath(p,pen)
    c.restore()
