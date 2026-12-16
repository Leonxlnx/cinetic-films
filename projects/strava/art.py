"""Vector and lettering for the Stelvio film. Coordinates in display points."""
from prep import ROOT,A,C
import ink as g
import skia as sk
import numpy as np
import cv2 as cv
import json
from functools import lru_cache
from math import *
from ink import box,disk,paint,rr,line,path,txt,width,rect,xf,blit,frame,shape,clip,mix,ease,arrival
W=0xffffff
B=0x171719
O=0xfc5200
MAP_REV='r7'
MAP_CARD=(23.,208.,354.,276.)
MAP_FRAME=(18.,208.,364.,276.)
MAP_CROP=(0.,594.,1200.,1010.)
inkFaces=g.face
@lru_cache(None)
def fonts(k):
    if k not in ('Drive','Race'):return inkFaces(k)
    p=A/(k+'.ttf')
    tf=sk.Typeface.MakeFromFile(str(p))
    m=tf.getUnitsPerEm()
    return g.hb.Font(g.hb.Face(p.read_bytes())),sk.Font(tf,m),m
g.face=fonts
@lru_cache(None)
def mark(name='logo',colour=W):
    b=(A/(name+'.svg')).read_text('utf8').replace('#ffffff',f'#{colour:06x}').encode()
    svg=sk.SVGDOM.MakeFromStream(sk.MemoryStream(b))
    s=svg.containerSize()
    return svg,s.width(),s.height()
def logo(c,x,y,w,colour=W,name='logo'):
    svg,a,b=mark(name,colour)
    frame(c,x,y,w/a,(a*.5,b*.5))
    svg.render(c)
    c.restore()
def rgba(s):
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def image(a):
    return sk.Image.fromarray(np.ascontiguousarray(a),colorType=sk.ColorType.kRGB_888x_ColorType if a.shape[2]==4 else sk.ColorType.kRGB_888x_ColorType)
def paper(w,h,z=1.,fill=W):
    s=sk.Surface(round(w*z),round(h*z))
    c=s.getCanvas()
    if fill is None:c.clear(0)
    else:c.clear(g.color(fill))
    c.scale(z,z)
    return s,c
def outline(c,xy,w,colour,alpha=1.):
    if len(xy)<2:return
    q=sk.Path()
    q.addPoly([sk.Point(*j) for j in xy],False)
    c.drawPath(q,paint(colour,alpha,w))
def label(c,s,x,y,z,colour=0x45535c,k='Semibold',ls=-.015):
    txt(c,s,x,y,z,W,k,ls,stroke=z*.19,o=.9)
    txt(c,s,x,y,z,colour,k,ls)
def toXY(p):
    # Centre SS38 in a 400-point-wide map of Prato to the pass.
    return (np.asarray(p)-np.array([616627.,5158910.]))*np.array([1.,-1.])/35.4+np.array([200.,370.])
@lru_cache(1)
def card_alignment():
    # Crop and project the same source point through the saved activity and
    # the expanding map. Distances along the SS38 are in one-metre intervals.
    card=np.array(MAP_CARD)
    dest=np.array(MAP_FRAME)
    tex=np.array(MAP_CROP)
    fraction=(card[:2]-dest[:2])/dest[2:]
    first=(tex[:2]+fraction*tex[2:])/[1200.,2406.]
    last=first+(card[2:]/dest[2:])*tex[2:]/[1200.,2406.]
    route=np.load(A/'ss38.npy',mmap_mode='r')
    uv=toXY(route[24650-7708])/[400.,802.]
    tap=card[:2]+(uv-first)/(last-first)*card[2:]
    return tuple(np.r_[first,last]),tuple(uv),tuple(tap)
@lru_cache(1)
def reliefMap():
    nx,ny=760,1500
    x=np.arange(nx)/nx*400
    y=np.arange(ny)/ny*802
    x,y=np.meshgrid(x,y)
    X,Y=(x-200)*35.4+616627.,5158910.-(y-370.)*35.4
    u=((X-582400.)*2047/61440).astype('float32')
    v=((5184640.-Y)*2047/61440).astype('float32')
    z=cv.remap(np.load(A/'horizon.npy'),u,v,cv.INTER_CUBIC)
    zy,zx=np.gradient(z)
    lum=np.clip(2.4*(zx+zy),-23.,17.)
    low=np.array([189.,223.,180.],np.float32)
    high=np.array([235.,237.,229.],np.float32)
    contours=(np.clip(1.-abs((z+50)%100-50)/5.,0.,1.))*5.
    k=np.clip((z-1710)/810,0.,1.)[:,:,None]
    col=np.clip(low+(high-low)*k+(lum-contours)[:,:,None],0,255).astype('uint8')
    argb=cv.cvtColor(col,cv.COLOR_RGB2RGBA)
    return sk.Image.fromarray(argb,colorType=sk.ColorType.kRGBA_8888_ColorType)
def water(c):
    records=json.loads((C/'water.json').read_text('utf8'))
    for f in records['features']:
        props=f['properties']
        rank=props['MAP_CLASS']
        if rank>3:continue
        ways=f['geometry']['coordinates']
        if f['geometry']['type']=='LineString':ways=[ways]
        for seg in ways:
            p=toXY(seg)
            p=cv.approxPolyDP(p.astype('float32'),.18,False).reshape((-1,2))
            if len(p)<2:continue
            if (np.max(p,axis=0)<0).any() or (np.min(p,axis=0)>[400.,802.]).any():continue
            wt=(1.34,.88,.48)[rank-1]
            outline(c,p.tolist(),wt,0x70b0dc,.82 if rank<3 else .66)
def trail(c):
    try:
        raw=json.loads((C/'roads.json').read_text('utf8'))
    except Exception:return
    ways=[]
    for f in raw['features']:
        cat=f['properties'].get('CATEGORY')
        wt={'SS':1.32,'SP':.92,'LS':.92,'SC':.77}.get(cat,.44)
        if f['geometry'] is None:continue
        lines=f['geometry']['coordinates']
        if f['geometry']['type']=='LineString':lines=[lines]
        for seg in lines:
            p=toXY(seg)
            p=cv.approxPolyDP(p.astype('float32'),.22,False).reshape((-1,2))
            if len(p)<2:continue
            if (np.max(p,axis=0)<0).any() or (np.min(p,axis=0)>[400.,802.]).any():continue
            ways.append((wt,p.tolist()))
    for wt,p in ways:
        if wt>.5:outline(c,p,wt+.62,0xaab7a2,.54)
    for wt,p in ways:
        if wt>.5:outline(c,p,wt,W)
        else:outline(c,p,.41,0x899282,.65)
def peak(c,s,x,y):
    path(c,[(x-3,y+1),(x,y-3.1),(x+3,y+1)],0,0x6a7268,1.,True)
    # Keep the summit icon at its geographic position and inset the name
    # inside the tighter activity crop.
    origin=max(x,13.+.5*width(s,7.2,'Semibold',-.015))
    label(c,s,origin,y+7,7.2,0x62685f,'Semibold')
@lru_cache(1)
def cartography():
    dest=C/f'cartography-{MAP_REV}.png'
    if dest.exists():return sk.Image.open(str(dest))
    route=np.load(A/'ss38.npy')[:24651][::-1]
    xy=toXY(route)
    s,c=paper(400,802,3)
    blit(c,reliefMap(),0.,0.,400.,802.)
    water(c)
    trail(c)
    xyt=cv.approxPolyDP(xy.astype('float32'),.076,False).reshape((-1,2)).tolist()
    outline(c,xyt,4.0,0xffffff,.75)
    outline(c,xyt,2.38,O)
    for x,y,s1 in [(222,247,'Stelvio'),(228,332,'Gomagoi'),(202,418,'Trafoi'),(302,219,'Prato allo Stelvio'),(300,445,'Solda'),(56,307,'Santa Maria'),(136,364,'Stelvio National Park'),(119,550,'Passo dello Stelvio')]:
        label(c,s1,x,y,10.4 if 'Passo' not in s1 else 11.8,0x405041,'Strong')
    for s1,x,y in [('Ortles',253,509),('Monte Livrio',113,573),('Gran Zebrù',296,570),('Piz Umbrail',18,458),('Cima Madaccio',145,507)]:
        peak(c,s1,x,y)
    for x,y in [xy[0],xy[-1]]:
        disk(c,x,y,7,W)
    x,y=xy[0]
    disk(c,x,y,5,0x74ab39)
    x,y=xy[-1]
    c.save()
    c.clipPath(sk.Path().addCircle(x,y,5.9),doAntiAlias=True)
    for i in range(-2,2):
        for j in range(-2,2):
            if (i+j)%2==0:rr(c,x+i*3.1,y+j*3.1,3.15,3.15,0,B)
    c.restore()
    snapshot=s.makeImageSnapshot()
    snapshot.save(str(dest),sk.kPNG)
    return snapshot
def cir(c,x,y,r=20,n=W):
    disk(c,x,y+2,r,B,.18,0,3.9)
    disk(c,x,y,r,n)
def icon(c,x,y):
    path(c,[(x-11,y-3),(x,y-9),(x+11,y-3),(x,y+3)],1.34,B,1.,True)
    path(c,[(x-5,y+.5),(x-11,y+4),(x,y+10),(x+11,y+4),(x+5,y+.5)],1.34,B)
def ride_metrics(c):
    # The same glyph outlines are rendered at two resolutions. Their placements
    # never change, including the 11x focus move from distance to elevation.
    for i,(label_,v) in enumerate([('Distance','24.65 km'),('Elevation Gain','1,847 m'),('Moving Time','1:58:00'),('Avg Speed','12.5 km/h')]):
        x=23+(i%2)*180
        y=520+floor(i/2)*68
        txt(c,label_,x,y,13.8,0x525459,'Text',-.007,0.)
        txt(c,v,x,y+26,22.7,B,'Semibold',-.027,0.)
@lru_cache(1)
def focus_plane():
    s,c=paper(400,157,12.)
    c.translate(0,-489)
    ride_metrics(c)
    return rgba(s)
@lru_cache(4)
def screen(scene='map',z=4):
    dest=C/f'ui-{scene}-{z}-{MAP_REV}.png'
    if dest.exists():return cv.cvtColor(cv.imread(str(dest),cv.IMREAD_UNCHANGED),cv.COLOR_BGRA2RGBA)
    s,c=paper(400,864,z)
    if scene=='map':
        blit(c,cartography(),0,0,400,802)
        cir(c,39,62)
        line(c,30,53,48,71,1.36,B)
        line(c,30,71,48,53,1.36,B)
        cir(c,363,660)
        txt(c,'3D',363,660,12.1,B,'Strong')
        cir(c,363,709)
        icon(c,363,709)
        cir(c,363,758,20,O)
        path(c,[(356.8,747.5),(371.7,758.),(356.8,768.5)],1.42,W,1.,True)
        disk(c,33,770,9,W,.93)
        disk(c,33,770,9,0x336491,1,1.05)
        txt(c,'i',33.,770,12.,0x336491,'Strong')
        rr(c,0,796,400,68,0,W)
        rr(c,24,807,352,29,6,O)
        txt(c,'Save Route',200,821.4,12.4,W,'Semibold',-.014)
    elif scene=='ride':
        txt(c,'Ride',200,60,17.4,B,'Strong')
        path(c,[(23,52),(15,60),(23,68)],2,B)
        txt(c,'You',46,60,16.9,B,'Text')
        for x in (361.,369.,377.):disk(c,x,60,2.,B,1.,1.)
        path(c,[(312,56),(309,56),(309,70),(323,70),(323,56),(320,56)],1.35,B)
        line(c,316,49,316,62,1.35,B)
        path(c,[(311,54),(316,49),(321,54)],1.35,B)
        line(c,0,84,400,84,.5,0xe2e3e7)
        disk(c,44,119,21,0x25272a)
        logo(c,44,119,15,W,'echelon')
        txt(c,'You',78,110,14.4,B,'Strong',-.012,0)
        txt(c,'Today at 6:20 AM · South Tyrol, Italy',78,130,11.4,0x55575a,'Text',-.015,0)
        txt(c,'Passo dello Stelvio',23,181,23.5,B,'Strong',-.024,0)
        c.save()
        box(c,*MAP_CARD,9.)
        blit(c,cartography(),*MAP_FRAME,crop=rect(*MAP_CROP))
        c.restore()
        ride_metrics(c)
        line(c,23,648,377,648,.55,0xd4d8da)
        txt(c,'Elevation',24,682,19.,B,'Strong',-.023,0.)
        zdata=np.load(C/'route.npy')[::130,2]
        p=[(23+i/(len(zdata)-1)*354,809-(float(h)-909.)/19.) for i,h in enumerate(zdata)]
        g.path(c,p+[(377,809),(23,809)],0,0xdee0e0,1.,True)
        g.path(c,p,1.5,0x75797c)
    rr(c,130,848,140,5,3,B)
    pixels=rgba(s)
    cv.imwrite(str(dest),cv.cvtColor(pixels,cv.COLOR_RGBA2BGRA))
    return pixels
if __name__=='__main__':
    for scene in ['ride','map']:
        rgba_=screen(scene,2)
        cv.imwrite(str(ROOT/'review'/f'{scene}.png'),cv.cvtColor(cv.resize(rgba_,(440,950)),cv.COLOR_RGBA2BGR))
