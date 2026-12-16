from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from paper import *
from measure import *
import measure

@lru_cache(None)
def figure(k,j=-1,sides=5,vertical=False):
    p=fitted(str(k),0.,0.,h=1.,k='Heavy',ls=-.009,ax=.5,ay=.5)
    if j<0:return p
    tape=sk.Path()
    span=1./sides
    lo=-.5+span*j
    tape.addRect(rect(lo,-.6,span,1.2) if vertical else rect(-.6,lo,1.2,span))
    return sk.Op(p,tape,sk.kIntersect_PathOp)

def old(c,t):
    for j in range(5):
        d=ease(t,6.865+.072*j,7.333+.072*j,1.495)
        cosine=cos(pi*d)
        rectclip(c,-.57,-.5+.2*j,1.14,.2)
        xf(c,0.,0.,max(.004,abs(cosine)),0.,1.)
        k=tint(BLACK,0x939393,1.-abs(cosine))
        text(c,'2' if d<.5 else '5',0.,0.,1.,k,'Heavy',-.009,.5,.5)
        c.restore();c.restore()

def projected(p,axis,theta,radius,xturn=False,depth=.0):
    # Local shadow and signed face. Positive depth moves towards camera.
    q=sk.Path(p)
    sn=sin(theta)
    cs=max(.003,abs(cos(theta)))
    z=sn/radius
    if cos(theta)<0.:z=-z
    scale=1./(1.-axis*z)
    u=cs+axis*z
    v=axis*(1.-u)+depth*sn
    if not xturn:
        m=sk.Matrix.MakeAll(u*scale,0.,v*scale,0.,scale,0.,z*scale,0.,1.)
    else:
        m=sk.Matrix.MakeAll(scale,0.,0.,0.,u*scale,v*scale,0.,z*scale,1.)
    q.transform(m)
    return q
def hinge(c,t,mode):
    one=mode==1
    rings=1 if one else 5
    xturn=mode in (3,7,8)
    vertical=mode==4
    first=6.954 if not one else 6.93
    duration=.65 if one else (.436 if not vertical else .348)
    lag=.042 if mode==2 else (.043 if mode==3 else .074)
    if mode==7:
        first=6.9;duration=.6;lag=.031
    if mode==8:
        first=6.996;duration=.357;lag=.041
    if t<first or t>first+duration+lag*(rings-1):
        c.drawPath(figure(2 if t<first else 5),paint(BLACK));return
    ready=[]
    for j in range(rings):
        phase=ease(t,first+j*lag,first+j*lag+duration,1.472)
        theta=pi*phase
        k=2 if phase<.5 else 5
        part=figure(k,-1 if one else j,rings,vertical)
        axle=-.5+(j+.5)/rings if xturn or vertical else 0.
        d=.074 if one else (.061 if mode==2 else .025)
        if mode==7:d=.044
        if mode==8:d=.019
        radius=3.4 if not (xturn or vertical) else 6.4
        if mode==2:theta=-theta
        angle=sin(abs(theta))
        rear=projected(part,axle,theta,radius,xturn,-d*.5)
        rim=projected(part,axle,theta,radius,xturn,d*.5)
        if .005<phase<.995:translated(c,rear,-.023*angle,.033*angle,paint(BLACK,angle*.19))
        ready.append((angle,rear,rim,theta,d))
    for angle,rear,rim,theta,d in ready:
        if angle>0.:
            for j in range(7):
                x=d*angle*j/7.*(1. if theta>0 else -1.)
                y=.0
                if xturn:x,y=y,x
                translated(c,rear,x,y,paint(tint(0x69696D,0x252528,j/7.)))
        c.drawPath(rim,paint(tint(BLACK,0x29292C,angle**2)))
        c.drawPath(rim,paint(BLACK,.91,.003))

def transition(c,t,mode):
    if mode==0:return old(c,t)
    if mode<=4 or mode in (7,8):return hinge(c,t,mode)
    for j in range(5):
        k=4-j if mode==6 else j
        d=ease(t,6.943+.043*k,7.38+.043*k,1.472)
        rectclip(c,-.59,j*.2-.5,1.18,.201)
        w=mix(-.42,.42,d)
        band=.33*sin(pi*d)
        lo=w-.5*band
        hi=w+.5*band
        rectclip(c,-.52,-.55,lo+.52,1.1)
        translated(c,figure(5),-.18*(1.-d),0.,paint(BLACK))
        c.restore()
        rectclip(c,hi,-.55,.52-hi,1.1)
        translated(c,figure(2),.12*d,0.,paint(BLACK))
        c.restore()
        c.drawRect(rect(lo,-.5+j*.2,band,.2),paint(BLACK))
        c.restore()

def factor(c,t,mode):
    ext=UNIT*5*.451
    ratio=ext/1538.
    whole=ratio*2412.567871
    size=1514.*ratio
    x2=-whole*.5+ratio*1141*.5
    x5=whole*.5-ratio*1173*.5
    slide=ease(t,6.869,7.583,1.746)
    amount=ease(t,8.927,9.632,1.958)
    height=mix(mix(size,307.,slide),.842*UNIT,amount)
    rx=mix(mix(x5,278.,slide),1.75*UNIT,amount)
    ry=mix(12.*ratio,0.,slide)
    xf(c,rx,ry,1.,-90.*amount)
    text(c,'5',0.,0.,height,BLACK,'Heavy',-.009,.5,.5)
    c.restore()
    lx=mix(mix(x2,-278.,slide),0.,amount)
    ly=mix(mix(-12.*ratio,0.,slide),-1.75*UNIT,amount)
    xf(c,lx,ly,height)
    transition(c,t,mode)
    c.restore()
    cross=ease(t,7.271,7.644,1.75)*(1.-ease(t,8.907,9.184,1.72))
    if mode==7:cross=ease(t,7.218,7.632,1.277)*(1.-ease(t,8.907,9.184,1.72))
    if mode==8:cross=spring(t,7.227,7.632,5.25)*(1.-ease(t,8.907,9.184,1.72))
    if cross>.0:
        xf(c,0.,0.,cross)
        text(c,'×',0.,0.,182.,BLACK,'Heavy',.0,.5,.5)
        c.restore()
def render(c,value):
    mode,t=value
    f=measure.factor
    measure.factor=lambda dest,sec:factor(dest,sec,mode)
    try:measure.answer(c,t)
    finally:measure.factor=f
def sample(modes,times,output):
    rows=[]
    for mode in modes:
        frames=[]
        for t in times:
            guard.budget(PROJECT)
            s,c=sheet(640)
            c.clear(color(WHITE))
            xf(c,960.,540.)
            for j in range(-2,3):
                x=(j-.5)*188.
                line0(c,(x,-470.),(x,470),3.2,BLACK,.45)
                line0(c,(-470.,x),(470.,x),3.2,BLACK,.45)
            factor(c,t,mode)
            c.restore()
            image=pixels(s)[88:272,151:430,:]
            image=cv.resize(image,(256,168),interpolation=cv.INTER_AREA)
            frames.append(cv.copyMakeBorder(image,1,1,1,1,cv.BORDER_CONSTANT,value=(53,53,52)))
        rows.append(np.hstack(frames))
    encode(S/output,np.vstack(rows))
if __name__=='__main__':sample([1,3,7,8],[7.168,7.228,7.262,7.291,7.333,7.366,7.409],'hinge-b.png')
