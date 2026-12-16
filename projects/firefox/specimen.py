"""An original illustrated plate of a Crossota specimen.
The photograph and its measurements are only references. Construct the
linework, optical layers, soft washes and stippling independently here.
Plate coordinates are defined at the middle of the bell in CSS pixels.
"""
from paint import *
import numpy as np
SEED=900422
DARK='#1F3144'
SHADOW='#2E4462'
TEAL='#087888'
CYAN='#61C6C8'
PALE='#BBE6DA'
BLUSH='#FFAE7A'
AMBER='#FFBE22'
EGG='#FFDA40'
YELLOW='#FDE784'
FLAME='#F24B1A'
RED='#C3211C'
WINE='#7D1E2F'
CREAM='#FFF7D6'
WIDTH=724
HEIGHT=792
ANCHOR=(383,134)
# Each trailing filament has two C1 intervals and an independent tip.
# Profile observed in the public-domain Marianas footage, at approximately
# 21 to 23s. No traced bitmap is embedded in the illustration.
FILAMENTS=[
 (-79,-142,88,-185,224,-267,382,-315,466,-324,503,-330,514,-333,514,-350,515),
 (-72,-156,164,-204,359,-259,433,-292,483,-308,497,-322,516,-322,521,-323,537),
 (-54,-130,81,-155,160,-190,273,-204,320,-233,395,-268,432,-265,437,-251,434),
 (-65,-62,142,-60,212,-103,280,-132,322,-173,411,-196,452,-197,454,-203,480),
 (-45,-33,115,-157,218,-194,255,-197,258,-198,265,-202,276,-202,276,-198,262),
 (-86,-131,127,-165,254,-210,343,-245,407,-251,476,-270,493,-274,496,-256,510),
 (-49,-58,159,-129,333,-172,408,-187,437,-185,450,-191,474,-192,481,-191,479),
 (-36,-98,141,-143,291,-159,382,-164,410,-196,425,-198,445,-194,455,-196,460),
 (-27,-28,165,-28,298,-67,396,-110,488,-144,572,-155,568,-169,582,-178,590),
 (-26,-53,164,-87,252,-115,383,-121,414,-133,478,-147,528,-154,546,-157,554),
 (-19,12,100,23,199,4,284,-3,319,-14,414,-17,455,-18,458,-25,456),
 (-4,-33,143,-27,362,-41,459,-51,516,-44,530,-49,547,-62,550,-74,550),
 (3,-15,157,-61,308,-71,414,-73,427,-69,456,-68,458,-80,460,-91,457),
 (6,38,172,26,339,20,384,13,425,18,452,12,464,3,471,-16,474),
 (27,33,156,40,287,59,372,72,427,69,479,85,493,70,509,57,515),
 (33,29,181,57,348,74,415,86,456,102,477,108,481,106,491,96,493),
 (40,31,104,57,231,94,318,117,369,161,437,169,457,169,470,166,488),
 (51,104,156,114,327,145,406,148,421,187,426,191,441,191,448,180,476),
 (62,101,110,125,281,140,365,156,435,169,475,171,484,168,492,155,506),
 (68,139,126,126,248,170,331,184,354,216,391,217,398,216,418,205,436),
 (77,143,122,184,253,216,347,252,453,282,455,284,484,282,499,279,513),
 (2,18,145,72,244,107,286,141,329,174,352,182,373,183,376,185,383),
 (35,-20,180,-82,338,-114,431,-142,497,-147,517,-169,538,-170,539,-182,555),
 (63,69,177,70,282,125,359,138,379,145,463,140,491,139,495,107,500),
]
def arrcurve(pts,count=128):
    p=np.asarray(pts).reshape((-1,2))
    t=np.linspace(0,1,count)[:,None]
    return (1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3]
def stroke(c,uv,width,color,op=1):
    g=np.gradient(uv,axis=0);n=np.stack([-g[:,1],g[:,0]],1)/np.maximum(.05,np.hypot(*g.T)[:,None])
    nn=n*np.asarray(width).reshape(-1,1)*.5
    contour=np.vstack([uv+nn,(uv-nn)[::-1]])
    draw(c,sk.Path.Polygon([tuple(pt) for pt in contour],True),color,op=op)
    return n
def thread(c,item,rng,layer):
    x,*row=item
    p0=(x,48+.10*math.sqrt(max(0,97*97-x*x)))
    a=arrcurve([*p0,*row[:6]],136)
    b=arrcurve([*row[4:6],*row[6:12]],81)
    d=np.array(row[10:12]);m=np.array(row[12:14]);z=np.array(row[14:])
    tip=arrcurve([*d,*m,*m,*z],19)
    tr=np.concatenate([a,b[1:],tip[1:]],0)
    t=np.linspace(0,1,len(tr))
    w=(2.51+3.08*np.exp(-6*t)+.21*np.cos(8*t*pi)+.41*t**4)*rng.uniform(.86,1.12)
    path=tr.copy()
    g=grad(tuple(path[0]),tuple(path[-1]),[WINE,SHADOW,'#124D6C',DARK],[0,.14,.67,1])
    n=stroke(c,path,w+1.03,g,.97*layer)
    fill=grad(tuple(path[0]),tuple(path[-1]),[BLUSH,'#C67B6C','#8ECACE','#FFF8D6','#FE9860'],[0,.13,.32,.88,1])
    stroke(c,path+.025*w[:,None]*n,w*.59,fill,layer*.86)
    stroke(c,path-.16*w[:,None]*n,w*.145,'#F9EFE0',layer*.9)
    for i in range(1,len(path),3):
        q=path[i]+n[i]*w[i]*rng.uniform(-.24,.24)
        circ(c,*q,rng.uniform(.09,.31),WHITE if rng.random()>.35 else SHADOW,.6*layer)
    for i in range(2,27,3):
        q=path[i];r=w[i]
        draw(c,poly([q-.54*r*n[i],q+.54*r*n[i]]),WINE,.37,layer*.75)
    circ(c,*path[-1],float(w[-1]*.58),WINE,.81*layer)
    circ(c,*path[-1],float(w[-1]*.33),BLUSH,.91*layer)
def dome():
    p=sk.Path().moveTo(-78,50)
    p.cubicTo(-98,41,-118,6,-94,-41)
    p.cubicTo(-78,-75,-41,-81,-11,-81)
    p.cubicTo(32,-83,76,-68,93,-36)
    p.cubicTo(120,12,97,48,74,61)
    p.cubicTo(31,68,-53,62,-78,50)
    p.close()
    return p
def vault(x=.95):
    return sk.Path().moveTo(-77*x,48).cubicTo(-105*x,12,-92*x,-61,0,-58).cubicTo(92*x,-56,102*x,15,76*x,54).cubicTo(48*x,48,-34*x,57,-77*x,48).close()
def stipple(c,rng,n):
    for i in range(n):
        angle=rng.uniform(-pi*.12,pi*1.12)
        scale=1-rng.random()**2*.46
        x=104*math.cos(angle)*scale
        y=7-88*math.sin(angle)*scale+2.7*sin(angle*2)
        r=rng.uniform(.08,.47)
        hue=rng.choice([WHITE,DARK,TEAL,CREAM,DARK])
        circ(c,x,y,r,hue,rng.uniform(.26,.65))
def anatomy(c,rng):
    # Rear tentacles, internal edge and folded ring around the underside.
    for i in [3,0,4,6,7,10,9,13,14,16,19,17,20,1]:
        thread(c,FILAMENTS[i],rng,.84 if i%2 else .73)
    for i in range(11):
        u=(i/10-.5)*140
        path=sk.Path().moveTo(u,45).cubicTo(u-20,83+rng.uniform(-3,4),u+16,82+rng.uniform(-2,6),u+8,45)
        draw(c,path,SHADOW,2.4,.51)
        draw(c,path,BLUSH,1.15,.88)
    oval(c,-3,54,76,15,'#803731',.86)
    oval(c,-3,58,66,8,'#2E4654',.71)
    for k,item in enumerate(FILAMENTS):
        if k not in [3,0,4,6,7,10,9,13,14,16,19,17,20,1]:thread(c,item,rng,1.)
    # Polar wash. A translucent cyan veil over a warm reflected lip.
    shell=dome()
    draw(c,shell,grad((-39,-80),(39,64),['#DCEEEA','#9FDAD3','#DEECD8','#F6BC96'],[0,.17,.48,1]),op=.77)
    with local(c):
        c.clipPath(shell,doAntiAlias=True)
        for i in range(16):
            p=sk.Path().moveTo(-105+3*i,48).cubicTo(-138+i*4,-108+i*2,117-i*2,-95+i*2,101-2*i,50)
            draw(c,p,TEAL,1.1,.08)
        for i in range(17):
            theta=pi*i/16
            u=math.cos(theta);v=math.sin(theta)
            p=sk.Path().moveTo(-13,-79).cubicTo(100*u,-86+17*v,130*u,12,84*u,63-18*v)
            draw(c,p,TEAL,1.8-1.6*v,.22)
        p=sk.Path().moveTo(-88,50).cubicTo(-151,-93,98,-144,105,24)
        draw(c,p,WHITE,6,.37,blur=2)
        inner=vault()
        draw(c,inner,radial(-19,-24,119,['#FEF39A','#FFD575','#F38141','#C4391E','#5C224C'],[0,.45,.69,.88,1]),op=.98)
        with local(c):
            c.clipPath(inner,doAntiAlias=True)
            for x in [-84,-60,-37,-9,16,38,67,86]:
                q=sk.Path().moveTo(-3,-64).cubicTo(x,-63,x*1.28,-1,x,54)
                draw(c,q,RED,13,.25,blur=4)
                draw(c,q,BLUSH,7,.72)
                draw(c,q,FLAME,2.4,.7)
                draw(c,q,WINE,.63,.75)
            for i in range(22):
                x=rng.uniform(-85,86)
                q=sk.Path().moveTo(-3,-59).cubicTo(x,-53,x*1.2,12,x,63)
                draw(c,q,WINE,.34,.34)
            # Round yellow structures arrayed around the central axis.
            for j,(cx,cy,rx,ry,r) in enumerate([(-73,-10,9,14,22),(-44,-9,11,16,12),(-20,-6,9,13,5),(11,-6,10,14,-4),(37,-5,9,16,-14),(62,-7,11,16,-15),(74,-4,8,14,-17)]):
                with local(c,cx,cy,1,r):
                    oval(c,0,0,rx*1.3,ry*1.5,AMBER,.66,blur=6)
                    oval(c,0,0,rx+.3,ry+.3,FLAME,.7)
                    oval(c,0,-1,rx,ry,radial(-rx*.28,-ry*.25,ry*1.24,['#FFFEDF','#FFF37A','#FFCE09','#F4870C'],[0,.36,.78,1]))
                    oval(c,-rx*.36,-ry*.4,rx*.26,ry*.24,WHITE,.76,blur=.86)
                    for i in range(20):
                        a=rng.random()*pi*2;v=.8*rng.random()**.33
                        circ(c,rx*cos(a)*v,-1+ry*sin(a)*v,.24,FLAME,.45)
            # Red canals, with the bright edge catching the light.
            for i,(start,curve,end) in enumerate([(-7,-99,-70),(-4,-82,-50),(1,23,12),(7,106,57),(9,127,72)]):
                a=np.array([start,-60,curve*.84,-58,curve,7,end,56])
                uv=arrcurve(a)
                t=np.linspace(0,1,len(uv))
                width=(4.8+6.6*np.sin(pi*t*1.07)**2)*(.48 if i in (0,4) else 1)
                n=stroke(c,uv,width+1,WINE,.38)
                g=grad((0,-59),(0,56),['#A13122','#FF5F25','#FE3018','#C52116','#981625'],[0,.18,.46,.74,1])
                stroke(c,uv,width,g,1)
                stroke(c,uv+n*width[:,None]*.32,width*.13,'#FFD595',.79)
                stroke(c,uv-n*width[:,None]*.27,width*.18,WINE,.48)
                for k in range(45):
                    j=rng.randrange(9,len(uv))
                    q=uv[j]+n[j]*width[j]*rng.uniform(-.38,.38)
                    circ(c,*q,rng.uniform(.17,.48),CREAM,.7)
            for k in range(1600):
                x=rng.uniform(-90,90);y=rng.uniform(-55,55)
                d=rng.uniform(.1,.45)
                circ(c,x,y,d,rng.choice([DARK,RED,CREAM]),rng.uniform(.19,.62))
            oval(c,-21,-44,102,50,grad((-16,-76),(21,4),[rgba(WHITE,.7),rgba(WHITE,.04)]),.39)
        draw(c,inner,WINE,.64,.76)
        for k in range(18):
            t=k/17.
            x=lerp(-75,76,t)
            y=44+12*sin(pi*t)+5*t
            with local(c,x,y,1,lerp(11,-12,t)):
                oval(c,0,-.8,5.3,7.4,FLAME,.84)
                oval(c,-1,-1.7,3.8,6.3,rgba(AMBER,.78))
                oval(c,0,2.6,3.2,4.2,RED,.81)
                seg(c,-3,-5,-3.3,2,CREAM,.8,.67)
            if k%2==0:
                q=sk.Path().moveTo(x,y-8).cubicTo(x-3,y-17,x+5,y-23,x-3,y-34)
                draw(c,q,WINE,.51,.5)
        stipple(c,rng,3100)
        # A bright cuticle with subtle refracted arches.
        for i in range(5):
            q=sk.Path().moveTo(-102+i*1.6,27).cubicTo(-112+i*.8,-112+i*2,85-i*1.6,-112+i*2,104-i*.9,-7)
            draw(c,q,WHITE if i%2 else '#0B6676',.81 if i!=1 else 2,.58 if i<2 else .37)
        for x,y,rx,ry,deg in [(-57,-64,21,2.9,-22),(-31,-71,7,1.5,-8),(23,-71,25,2.1,10),(84,-38,3,9,-41),(-96,-12,1.7,11,9)]:
            with local(c,x,y,1,deg):oval(c,0,0,rx,ry,WHITE,.92,blur=.25)
    draw(c,shell,DARK,1.32,.93)
    for k in range(64):
        t=k/63.;x=lerp(-78,74,t);y=49+11*sin(pi*t)+11*t
        circ(c,x,y,rng.uniform(.22,.67),DARK,rng.uniform(.55,.9))
    # One short filament arcs up and curls out beyond the right rim.
    p=sk.Path().moveTo(79,50).cubicTo(99,28,125,48,138,36).cubicTo(143,34,148,44,154,61)
    draw(c,p,DARK,3.3,.96);draw(c,p,BLUSH,1.53,.81)
    p=sk.Path().moveTo(80,52).cubicTo(117,40,141,58,157,63)
    draw(c,p,SHADOW,2.6,.9);draw(c,p,CREAM,1.27,.85)

def render(scale=3):
    s,c=canvas(WIDTH*scale,HEIGHT*scale)
    c.clear(0);c.scale(scale,scale);c.translate(*ANCHOR)
    anatomy(c,random.Random(SEED))
    write(s,'files/plate.png')
    s,c=canvas(900,900)
    c.clear(argb('#FFFAEE'))
    plate(c,470,166,1.17)
    write(s,'style/plate.jpg')
@memo(18)
def adapted(level,matte=None):
    # Keep premultiplication and colour detail. Projective Skia transforms drop
    # mip levels on several CPU paths, so filter the ink before the camera.
    im=picture('plate.png')
    data=np.asarray(im)
    if level<72:
        data=cv2.resize(data,(round(WIDTH*level/24),round(HEIGHT*level/24)),interpolation=cv2.INTER_AREA)
    if matte:
        # Source is premultiplied, so only add the complementary paper.
        alpha=255-data[:,:,3];color=argb(matte)
        channels=[]
        for i in range(3):
            curve=np.round(np.arange(256)*(color>>(i*8)&255)/255).astype(np.uint8)
            channels.append(cv2.add(data[:,:,i],cv2.LUT(alpha,curve)))
        channels.append(np.full(alpha.shape,255,np.uint8))
        data=cv2.merge(channels)
        return sk.Image.fromarray(data,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
    return sk.Image.fromarray(data,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
def plate(c,x,y,scale=1,angle=0,op=1,quality=LINEAR,matte=None):
    with local(c,x,y,scale,angle):
        x1,y1=project(c,-200,190);x2,y2=project(c,200,190)
        expected=math.hypot(x2-x1,y2-y1)/400
        level=max(4,round(24*1.17*expected))
        photo(c,adapted(level,matte),-ANCHOR[0],-ANCHOR[1],WIDTH,HEIGHT,op=op,quality=quality)
if __name__=='__main__':render()

