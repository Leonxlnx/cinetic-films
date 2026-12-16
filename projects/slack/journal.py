"""Artwork for hum. Original drawings of an acoustic horn and an open flower.

All art is constructed in 600 by 792 artwork units. The final plates retain
their margins through screen sharing, annotation and the press reveal.
"""
from studio import *
from imprint import CW,CH,NAVY,MANGO,ROSE,FIREINK

COLD=(0x061963,0x031EAB,0x1B62F1,0x1DBDFF,0xA2F1FF,0xF5FFFF)
HOT=(0x620928,0xB80F30,0xF5352D,0xFF8432,0xFFC536,0xFFF9B2)
BLUE_STOCK=0x8DE0FE
RED_STOCK=0xFFBA39

def ruffle(c,note,phase,facets=33,animate=None):
    # A spiral described by a stack of flared, eccentric ellipses.
    # The downlight is fixed in page space.
    for i in range(facets):
        p=i/(facets-1)
        theta=2*pi*(1.28*p)+phase+.31
        stage=mix(-.27,.15,p)
        cr=cos(theta);si=sin(theta)
        r=(330+58*cos(theta*1.52)+24*sin(theta*2.7))*(1-p*.78)
        r*=1.+.065*note*sin(theta*3)
        w=r*(.69+.043*si)
        o=(2*p-1)*78
        z=.86+.15*cr
        light=.72+.21*si+.17*cr
        pivot=(o+61*cr,24+44*si,1,degrees(theta),1.03)
        params=(pivot,None,1)
        if animate:params=animate.flutter(i,facets,True,r,w,pivot)
        if params is not None: flute(c,*params,r,w,light)

def flute(c,pivot,shape,progress,r,w,light):
    with save(c,*pivot[:4],zy=pivot[4]):
        p1=[(-52,-25),(-r*.15,-.75*w,.29*r,-1.11*w,.68*r,-.93*w),
            (r*.99,-.79*w,r*1.1,-.28*w,.86*r,.01*w),
            (.70*r,.18*w,.44*r,.31*w,.22*r,.36*w),
            (-4,.40*w,-82,.13*w,-52,-25)]
        tones=[blend(COLD[0],COLD[1],.2),COLD[1],COLD[2],COLD[3],COLD[4],COLD[5]]
        tones=[blend(0x001559,b,.76+.28*light) for b in tones]
        planes=[(.56*r,-.96*w),(.47*r,.31*w)]
        if shape:p1,planes,tones=shape(p1,planes,tones)
        rim=path(p1,True)
        grad=linear(*planes,tones[::-1],[0,.06,.18,.35,.47,1.])
        mark(c,rim,grad)
        if progress<=.002:return
        with save(c):
            c.clipPath(rim,doAntiAlias=True)
            refl=grad_rad(.32*r,.27*w,.56*r,[(0xFFFFF1,.27*light*progress),(0x76EFFF,.0)])
            mark(c,rim,refl)
            for k in range(5):
                q=.018*k
                lineart=[(.14*r,(.31-q)*w),(.58*r,(.27-q)*w,.94*r,(-.02-q)*w,r,(-.32-q)*w)]
                mark(c,lineart,COLD[4],1.3-k*.125,(.54-k*.078)*progress)

def bell(c,note,phase,steps=32):
    # The same contour travels on a logarithmic shell.
    for j in range(steps):
        u=j/(steps-1)
        phi=tau*(u*1.52-.26)+phase+.085*note
        r=320*(1-.86*u)+52
        arm=30*note*sin(4*phi)
        x=85*(u-.5)+arm+24*sin(2*phi)
        y=-103*(u-.5)+.46*arm
        shift=sin(phi+.35)
        angle=degrees(phi)
        z=.75+.21*cos(phi*2.07)+.078*sin(3*phi)+.045*note
        with save(c,x,y,1,angle):
            h=r*z
            q=path([(-.33*r,-h*.13),(-.42*r,-h*.62,.04*r,-h*1.06,.40*r,-h*1.04),
                    (.63*r,-h*1.03,.86*r,-h*.86,.946*r,-h*.56),
                    (1.13*r,.02*h,.65*r,.41*h,.16*r,.34*h),
                    (-.28*r,.27*h,-.29*r,.17*h,-.33*r,-h*.13)],True)
            curve=[(.88*r,-.72*h),(1.19*r,-.17*h,.78*r,.37*h,.14*r,.26*h),
                   (-.28*r,.18*h,-.30*r,.03*h,-.32*r,-h*.10)]
            g=linear((.44*r,-1.03*h),(.51*r,.414*h),[0xFBFFFC,0x39CBFF,0x05A3FD,0x064ADD,0x001575,0x82EEFF],
                     [0,.09,.16,.29,.72,1])
            mark(c,q,g)
            with save(c):
                c.clipPath(q,doAntiAlias=True)
                mark(c,q,grad_rad(.71*r,-.12*h,r,[(0x3AA8F4,.18+.12*shift),(0x041366,0)]))
                for i in range(7):
                    k=.4+i*i*.057
                    with save(c,-i*.63,-k*r*.038):
                        mark(c,curve,0xE2FFFF,max(.5,1.03-i*.045),.52-i*.069)
                mark(c,q,grad_rad(0,-h*.1,r*.97,[(0x011235,.78),(0x041166,.34),(0x051189,.0)]))

def shell(c,tone,phase,n=29):
    # Animated blue fold, progressively shorter and brighter at its crest.
    for j in range(n):
        p=j/(n-1)
        theta=phase+tau*(1.17*p+.16)
        depth=.8+.23*cos(theta*2-.5)
        z=.28+.72*(1-p**1.28)
        a=.37*sin(tone*4+p*3)+.19*cos(p*7)
        x=65+55*cos(theta)-p*42
        y=-16+45*sin(theta)+p*97
        edge=[(-80,75),(115,77,336,-10,334,-186)]
        with save(c,x,y,z,degrees(theta),zy=z*depth):
            shape=path([(-120,65),(-167,-53,-131,-235,106,-270),
                        (239,-290,348,-241,350,-143),(352,5,111,113,-79,84),(-95,82,-110,74,-120,65)],True)
            pal=[0xEFFCFF,0x47D5FC,0x0080FB,0x0341E8,0x002B98,0x00106F]
            grad=linear((113,-267),(86,86),pal,[0,.08,.23,.43,.69,1])
            mark(c,shape,grad)
            with save(c):
                c.clipPath(shape,doAntiAlias=True)
                mark(c,shape,linear((-109,0),(310,0),[(0x010953,.55),(0x011688,.06),(0x64D1FF,.32)]))
                for j in range(4):
                    with save(c,0,-12-j*7):
                        mark(c,edge,0xB8FAFF,1.6,.56-j*.09)

def flower(c,note,phase,n=21,animate=None):
    # Each petal has its own two cubic arcs and a curling keel.
    for j in range(n):
        phi=j*tau/n+.26+phase
        r=304*(1+.14*sin(3*phi)+.051*cos(5*phi)+.04*sin(8*phi))
        r*=1+.04*cos(phi*3+.6)*note
        h=115*(1+.13*sin(3*phi)+.21*cos(phi)+.1*note*sin(phi*6))
        drift=1.14+.15*cos(3*phi)
        pivot=(0.,0.,1.,degrees(phi),drift)
        params=(pivot,None,1.)
        if animate:params=animate.flutter(j,n,False,r,h,pivot)
        if params is not None:petal(c,*params,r,h)
    if animate:animate.center(c)
    else:disc(c,0,0,19,0x7A0930)

def petal(c,pivot,shape,progress,r,h):
    with save(c,*pivot[:4],zy=pivot[4]):
        p1=[(5,13),(58,24,115,-h*.98,r*.71,-h*.87),
            (r*.98,-h*.79,r*1.16,-h*.11,r*.93,h*.22),
            (r*.68,h*.55,122,h*.68,2,13)]
        planes=[(r*.55,-h*.82),(r*.72,h*.42)]
        tones=HOT
        if shape:p1,planes,tones=shape(p1,planes,tones)
        q=path(p1,True)
        grad=linear(*planes,tones,[0,.29,.52,.73,.878,1])
        mark(c,q,grad)
        if progress<=.001:return
        rolled=path([(0,14),(107,57,r*.78,h*.44,r*.945,h*.20),
                      (r*.89,h*.32,r*.64,h*.68,0,14)],True)
        with save(c):
            c.clipPath(q,doAntiAlias=True)
            mark(c,q,grad_rad(0,0,r*.91,[(0x6B002A,.90*progress),(0xC3002B,.58*progress),(0xFF9222,.0)],[0,.36,1]))
            for i in range(8):
                lineart=[(r*.32,12-i*4),(r*.55,37-9*i,r*.86,35-9*i,r*.992,-4-10*i)]
                fade=linear((r*.31,0),(r*.91,0),[(0xFFF9AF,0),(0xFFF9AF,.15*progress),(0xFFF9AF,(.86-i*.071)*progress)],[0,.32,1])
                mark(c,lineart,fade,1+i*.047)
        mark(c,rolled,linear((10,26),(r,12),[(0x7C0831,progress),(0xF44720,progress),(0xFFFDB7,progress)]))

def print_edition(c,which,edition=0,note=0,phase=0,marks=True):
    blue=which=='blue'
    stock=BLUE_STOCK if blue else RED_STOCK
    face=NAVY if blue else FIREINK
    with save(c):
        crop(c,0,0,CW,CH)
        box(c,0,0,CW,CH,stock)
        if blue:
            if edition==0:
                with save(c,292,501,1.19,-10):ruffle(c,note,phase,27)
            elif edition==1:
                with save(c,320,544,1.08,-20):bell(c,note,phase,28)
            else:
                with save(c,288,527,1.25,3):shell(c,note,phase,26)
        else:
            if edition==0:
                with save(c,304,644,1.25,-111):flower(c,note,phase,24)
            elif edition==1:
                with save(c,276,616,1.14,16):flower(c,note,phase,17)
            else:
                with save(c,296,655,1.21,-18):flower(c,note,phase,21)
        if not marks:return
        mast=title('hum',200,536,'hankengrotesk',-.059)
        mast.draw(c,33,33,face,'left','top')
        title('Journal of sound',19,530,'hankengrotesk',-.016).draw(c,565,48,face,'right')
        title('Vol. 08',19,520,'hankengrotesk',-.018).draw(c,565,73,face,'right')

def study():
    scale=.617
    s,c=page(1980,1760,scale,PAPER)
    for i in range(3):
        for j in (0,1):
            with save(c,40+655*i,50+858*j):
                print_edition(c,['red','blue'][j],i)
    export(s,D/'cache'/'editions-C.png')
if __name__=='__main__':study()
