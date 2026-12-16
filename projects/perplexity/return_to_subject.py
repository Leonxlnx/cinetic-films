"""Carry the experiment's conclusion into the real answer, then the original 
question's physical world. The viewing window expands, leaving the live
object at its registered size and the imperative inside the dark spot.
"""
from frame import *
import study
import computer as comp
import opening,finale

BEGIN=1862.
FIELD_END=2115.
WATCH_END=2199.
HERO=2326.
TERM=study.FULL
WATCH='Watch the dark spot.'
LINE=TERM+' '+WATCH
AFTER_S=52.
AFTER_WT=450
AFTER_LS=-.012
WATCH_S=61.5
WATCH_WT=450
WATCH_LS=-.022
CARD=comp.panel(0.,body_y=353.,body_h=615.)
ANSWER_Y=159.
ANSWER_X=CARD.x
FOLLOW_X=ANSWER_X+letter_x(LINE,WATCH,AFTER_S,AFTER_WT,AFTER_LS)
LINE_W=width(LINE,AFTER_S,AFTER_WT,AFTER_LS)
TARGET=(960.,535.)
@dataclass(frozen=True)
class Notice:
    x:float
    y:float
    size:float
    ls:float
    alpha:float

def crossing(f):
    return curve(f,2052.,2115.,(.43,.01,.16,1.))

def origin(f):
    p=curve(f,1862.,1923.,(.39,.02,.22,1.))
    x0=mix(960.-.5*study.FW,ANSWER_X,p)
    y=mix(study.P_Y,ANSWER_Y,p)
    sz=mix(study.PSIZE,AFTER_S,p)
    ls=mix(study.PLS,AFTER_LS,p)
    return x0,y,sz,ls

def signal(f):
    # The common optical axis passes through the black opening in the
    # photograph. Position the sentence by its measured advance.
    before=curve(f,1903.,1950.,(.22,.51,.21,1.))
    v=crossing(f)
    x0=FOLLOW_X+.5*width(WATCH,AFTER_S,AFTER_WT,AFTER_LS)
    # Keep one measured space after the clause during its run home.
    if f<1923.:
        start,_,sz,ls=origin(f)
        end=start+width(TERM,sz,AFTER_WT,ls)
        x0+=end-ANSWER_X-width(TERM,AFTER_S,AFTER_WT,AFTER_LS)
    y0=ANSWER_Y+38.*(1.-before)
    x=bez2(x0,958.,TARGET[0],v)
    y=bez2(y0,457.,TARGET[1],v)
    a=smooth(f,1903.,1924.)
    return Notice(x,y,mix(AFTER_S,WATCH_S,v),mix(AFTER_LS,WATCH_LS,v),a)
def phrase(c,f):
    if f>=2082.:return
    x0,y,sz,ls=origin(f)
    q=curve(f,2043.,2078.,(.35,.03,.48,1.))
    with crop(c,111.,81.,1508.,147.):
        txt(c,TERM,x0-57.*q,y-108.*q,sz,INK,AFTER_WT,a=smooth(q,.82,.16),ls=ls)

def reminder(c,notice,col):
    txt(c,WATCH,notice.x,notice.y,notice.size,col,WATCH_WT,'c',notice.alpha,notice.ls)

def aperture(f):
    v=curve(f,2061.,2115.,(.37,.0,.19,1.))
    x=mix(CARD.x,-114.,v)
    w=mix(CARD.w,2148.,v)
    y=mix(CARD.top,-114.,v)
    h=mix(CARD.bottom-CARD.top,1308.,v)
    r=CARD.r*(1.-v)
    if v<.0001:
        shape=sk.Path()
        shape.addRRect(rr(x,y,w,h,r))
        shape.addRect(xywh(x,y,w,h-r))
        return shape
    # Cardinal wells begin at the top of the dark patch. Their contact
    # line is advected outward, leaving no window edge in the clean plate.
    top=[]
    bottom=[]
    for j in range(89):
        t=j/88.
        center=(2.*t-1.)
        width=sin(pi*t)**.54
        d=sin(pi*v)*width
        crest=105.*exp(-5.41*center*center)
        crest+=9.*sin(4.31*pi*t-3.1*v)+5.*sin(11.7*pi*t+v*5.2)
        top.append((x+w*t,y-crest*d))
        bottom.append((x+w*t,y+h+d*(54.+12.*sin(t*12.-v*4.86))))
    shape=sk.Path()
    shape.moveTo(*top[0])
    for a,b in top[1:]:shape.lineTo(a,b)
    shape.lineTo(x+w,y+h-r)
    shape.quadTo(x+w,y+h,x+w-r,y+h)
    for a,b in reversed(bottom[2:-2]):shape.lineTo(a,b)
    shape.lineTo(x+r,y+h)
    shape.quadTo(x,y+h,x,y+h-r)
    shape.lineTo(*top[0])
    shape.close()
    return shape
def macro_source(f):
    # Same negative-space lens as the first frame. The optical density is
    # now decreasing where the opening question rested.
    t=(f-1862.)/60.
    d=curve(f,1862.,2100.,(.33,.04,.32,1.))
    finale=curve(f,2198.,2327.,(.39,.04,.19,1.))
    tilt=curve(f,1852.,2268.,(.24,.23,.47,1.))
    radius=1295.+27.*sin(d*pi)-121.*finale
    aimX=-.187+.024*d-.029*finale
    aimY=-.432-.062*d+.031*finale
    cx=960.-radius*aimX+51.*(1.-d)-173.*finale
    cy=535.-radius*aimY+44.*(1.-d)-122.*finale
    cap=.179+.685*curve(f,1863.,2076.,(.24,.36,.33,1.))-.236*finale
    return {**opening.BUBBLE,'center':(cx,cy),'radius':radius,'aim':(aimX,aimY),
            'pose':.131-.094*tilt+.046*finale,'time':.65+.334*t,
            'dark':cap,'light':-.019+.057*d+.163*finale,
            'shift':82.-24.*d-12.*finale}

EYE=finale.hero(2326.)
def center(o):
    return tuple(x+o['radius']*q for x,q in zip(o['center'],o['aim']))
def opening_world(f):
    old=macro_source(f)
    if f<2052.:return old
    # Hold the angular domain of the world on the final 3:1 lens cut.
    # Same time, pose, aim, patch size, illumination and material offset.
    landing=curve(f,2198.,2325.,(.36,.03,.24,1.))
    slow=curve(f,2052.,2325.,(.29,.693,.805,.48))
    t=(2052.-1862.)/60.
    begin=.65+.334*t
    target_time=mix(begin,EYE['time'],slow)
    ax=mix(-.163,EYE['aim'][0],landing)
    ay=mix(-.494,EYE['aim'][1],landing)
    if f<2198.:
        ax,ay=old['aim']
    before=center(old)
    at=center(EYE)
    spot=before if f<2198. else mix2((960.,535.),at,landing)
    out={**old,'time':target_time,'aim':(ax,ay),
         'center':tuple(v-old['radius']*w for v,w in zip(spot,(ax,ay)))}
    for key in ('pose','light','dark','shift','squeeze'):
        out[key]=mix(old.get(key,0.),EYE.get(key,0.),landing)
    return out

def draw(s):
    f=s.f
    state=opening_world(f)
    note=signal(f)
    c=s.take('orb',**state)
    if f>=FIELD_END:
        if f<WATCH_END:reminder(c,note,SNOW)
        return
    mask=aperture(f)
    # The lens is already lit in the native render target. Inverting the
    # clip keeps the original insert untouched under the moving paper.
    c.save()
    c.clipPath(mask,sk.ClipOp.kDifference,True)
    rect(c,-2.,-2.,1924.,1084.,PAPER)
    phrase(c,f)
    if f<2077.:
        retract=smooth(f,2051.,2077.)
        with alpha(c,1.-retract,(216.,244.,1488.,126.)):
            if retract>0.:
                with crop(c,216.,244.,1488.,126.):
                    comp.render_panel(c,CARD,lambda:None)
            else:
                comp.render_panel(c,CARD,lambda:None)
    reminder(c,note,INK)
    c.restore()
    if f>=2066.:
        with stencil(c,mask):
            reminder(c,note,SNOW)
    if f<2063.:
        rect(c,CARD.x,CARD.y,CARD.w,CARD.h,HAIR,CARD.r,smooth(f,2063.,2052.),.8*comp.CARD_Z)

def inspect():
    print('full response',ANSWER_X,LINE_W,FOLLOW_X)
    for f in (1862,1896,1903,1915,1922,1950,2040,2052,2065,2082,2102,2115,2187,2212,2325):
        n=signal(f);kw=opening_world(f)
        spot=kw['center'][0]+kw['radius']*kw['aim'][0],kw['center'][1]+kw['radius']*kw['aim'][1]
        print(f,round(n.x),round(n.y),round(n.size),tuple(round(x) for x in spot),round(kw['dark'],3))
if __name__=="__main__":inspect()
