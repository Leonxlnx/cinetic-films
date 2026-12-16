"""The chosen blue, now in a word that can stay on paper.

Only the middle noun is inked by the vibrating plate. The common article
links the two clauses, and the final verb is stationary once it lands.
"""
from studio import *
from voice import say,ORANGE,AZURE
from callend import leave_stage,opening,then_title,window,WHEN,STAYS,EARLY,LATE
from opening import PULP,VIOLET
from membrane import art_array,cv2,RGB,BYTE,clamp,grade,cubic01
from transfer import push
from registration import wave as printfront,nip

TONE=0x0464C5
COLDINK=(0x041758,0x04257B,0x043CAA,0x065CD5,0x0B82D9,0x45A3EF)
CONTACT=1500.
END=1645.
LOCK=1.258
CENTER=541.
WASH=2
CALL_CAMERA=2

@lru_cache(maxsize=1)
def surface_grid():
    g=LATE[1]
    d=2
    w=ceil((g.w+4)*d);h=ceil((g.h+4)*d)
    y,x=np.mgrid[0:h,0:w].astype(RGB)
    x=(x+.5-w*.5)/d;y=(y+.5-h*.5)/d
    u=x/g.w+.5
    v=y/g.h+.5
    co,si=cos(.293),sin(.293)
    tx=np.mod((x*co+y*si)*.20+.5,1.)-.5
    ty=np.mod((y*co-x*si)*.20+.5,1.)-.5
    rad=np.sqrt(tx*tx+ty*ty)
    g=say('decision',143.)
    art=art_array()
    px=(300.+x*.977)*2.
    py=(507.+y*.94)*2.
    plate=cv2.remap(art,px,py,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ink=cv2.cvtColor(plate,cv2.COLOR_RGB2GRAY).astype(RGB)/255.
    return w,h,d,x,y,u,v,rad,ink

def wash(c,x,y,t,take=WASH):
    # Drawn below a clipped glyph run in the line's own coordinates.
    w,h,d,X,Y,u,v,dot,plate=surface_grid()
    if t>=1609.:
        box(c,x-w/d*.5,y-h/d*.5,w/d,h/d,TONE)
        return
    q=1.-ease(t,1579.,1609.)
    travel=(t-1490.)/58.
    field=np.sin(X*.0075+Y*.018+t*.038)
    wave=clamp(1.-np.abs(u-travel)*2.1)
    if take==0:
        ref=np.sin(X*.024+Y*.032-t*.126)*.5+.5
        level=.31+.23*plate+.17*field+.19*wave+.15*ref
        pix=grade(level,COLDINK)
    else:
        # A sheet of blue ink passes over the plate. The wave leaves a real
        # halftone, with tiny openings between round contacts at low pressure.
        intensity=.08+.49*plate+.21*wave+.09*field
        base=grade(intensity,COLDINK)
        volume=clamp(.17+.46*(1.-plate)+.35*wave+.17*np.cos(X*.022-.086*t))
        cell=clamp((dot-.13-.49*volume)*6.8)
        f=1.-ease(t,1542.,1594.)
        gain=.63 if take==1 else .27
        color=base.astype(RGB)+cell[:,:,None]*np.array([182.,137.,76.],RGB)*(f*gain)
        pix=BYTE(np.clip(color,0.,255.))
    if t>=1543.:
        front=mix(-.25,1.25,nip(t))
        wet=cubic01((u-front)*8.+.54)[:,:,None]
        pix=BYTE(pix.astype(RGB)*wet+(1.-wet)*np.array(rgb(TONE),RGB)+.5)
    rgba=np.empty((h,w,4),BYTE)
    rgba[:,:,:3]=pix;rgba[:,:,3]=255
    tex=sk.Image.fromarray(rgba,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
    dst=sk.Rect.MakeXYWH(x-w/d*.5,y-h/d*.5,w/d,h/d)
    c.drawImageRect(tex,dst,sk.SamplingOptions(sk.FilterMode.kLinear))

def impress(c,t,take=WASH):
    g=LATE[1]
    if t<1483.:return
    if t>1509.:
        if t>=1609.:mark(c,g.path,TONE)
        else:
            with save(c):
                c.clipPath(g.path,doAntiAlias=True)
                wash(c,g.cx,g.cy,t,take)
        return
    field=sk.Path()
    for j,ch in enumerate(g.marks):
        a=1485.+j*1.22
        p=swing(t,a,a+13.6,.37,1.77,2.25)
        if p<.009:continue
        axis=g.cy*(1.-p)
        target=sk.Path()
        ch.path.transform(ma(1.,p,0.,axis),target)
        field.addPath(target)
    with save(c):
        c.clipPath(field,doAntiAlias=True)
        wash(c,g.cx,g.cy,t,take)

def coordinates(t):
    p=swing(t,1473.,1504.,.447,2.061,2.83)
    z=mix(1.,LOCK,p)
    a=EARLY[1];b=LATE[0]
    origin=CX-WHEN.cx+a.cx
    end=CX-LOCK*STAYS.cx+LOCK*b.cx
    x=mix(origin,end,p)-b.cx*z
    y=mix(116.-WHEN.cy,CENTER-LOCK*STAYS.cy,p)
    return x,y,z

def phase(c,t,take=WASH):
    x,y,z=coordinates(t)
    with save(c,x,y,z):
        LATE[0].draw(c,0.,0.,VIOLET,'origin','baseline')
        printfront(c,t,0)
        impress(c,t,take)
        appear(c,t)

def appear(c,t):
    # The verb takes the same impression as the last letters of decision.
    g=LATE[2]
    if t<1495.53:return
    if t>=1515.24:
        g.draw(c,0.,0.,VIOLET,'origin','baseline')
        return
    for j,ch in enumerate(g.marks):
        a=1495.53+j*1.22
        p=swing(t,a,a+13.6,.37,1.77,2.25)
        if p<.004:continue
        axis=LATE[1].cy*(1.-p)
        target=sk.Path()
        ch.path.transform(ma(1.,p,0.,axis),target)
        mark(c,target,blend(TONE,VIOLET,p))

def closing_line(t):
    # The right-hand words retain their shapes and baseline until compressed.
    # Their shared ink stripe goes on to become the horizontal axis of decision.
    x,y,z=coordinates(t)
    article=LATE[1]
    step=ease(t,1468.,1480.)
    gather=swing(t,1469.,1483.,.422,2.,2.31)
    rise=ease(t,1471.,1479.)
    first=mix(CX-WHEN.cx+EARLY[2].l,x+article.l*z,step)
    cy=y+article.cy*z
    full=EARLY[3].r-EARLY[2].l
    flex=swing(t,1482.,1494.,.38,1.66,2.52)
    span=mix(mix(full,88.,gather),article.w,flex)*mix(1.,z,step)
    grow=ease(t,1474.,1478.7)
    height=5.1*grow*mix(1.,z,rise)*(1.-ease(t,1491.,1503.))
    return first,cy,span,height

def departing(c,t):
    # Carry the article down without clipping the last pixels of "When".
    if t>=1503.:return
    origin=CX-WHEN.cx
    base=116.-WHEN.cy
    p=ease(t,1470.,1481.7)
    if p<.996:
        part=EARLY[0]
        with save(c,origin+part.cx-74.*p,base+part.cy-36.*p,1.-.72*p,0,zy=1.-p):
            part.draw(c,0.,0.,VIOLET)
    first,cy,span,height=closing_line(t)
    if height>.08:
        col=linear((first,cy),(first+span,cy),[0x5C6ED3,0x59B9EF,0x084BC6])
        box(c,first,cy-.5*height,span,height,col,.45*height)
    if t>1480.:return
    full=EARLY[3].r-EARLY[2].l
    for j in (2,3):
        part=EARLY[j]
        a=1465.+j
        p=ease(t,a,a+11.7)
        if p>=.996:continue
        center=first+(part.cx-EARLY[2].l)*span/full
        mid=mix(base+part.cy,cy,ease(t,1471.,1479.))
        with save(c,center,mid,span/full,0,zy=1.-p):
            part.draw(c,0.,0.,blend(VIOLET,TONE,ease(t,1474.,1478.7)))

def stamp(c,t,take=WASH,camera=CALL_CAMERA):
    if t<1465.:return leave_stage(c,t,camera)
    box(c,0,0,W,H,PULP)
    if t<1491.:window(c,t,camera)
    departing(c,t)
    phase(c,t,take)

def test():
    moments=(1398,1422,1443,1468,1476,1485,1490,1497,1504,1513,1548,1614)
    s,c=page(W*3,4*H,.242,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            stamp(c,t)
    export(s,D/'cache'/'stamp-A.png')
if __name__=='__main__':test()
