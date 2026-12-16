"""2076–2377. The fresh impression is drawn into the exact added line.
Review controls follow the per-change, two-button Windows inline placement.
"""
from conditional import *
from wetland import sheetmesh,grains,cloud,pressure_arrow
from pickup import Fold,collar
REV=shape('Review the changes.')
SAVE=shape('Keep the ones you like.')
RSZ=125.
KSZ=SAVE.fit(124.,1510.)
RY=305.
RN=59.
RH=94.
RX=X-LITERAL.cx*RN
BASE_DIFF=680.
ROW=BASE_DIFF+LITERAL.cy*RN
CENTER_X=RX+LITERAL.cx*RN
ROW0=ROW-RH*.5
UNDER=BASE_DIFF+RH
ADD_COLOR=0x284536
PALE_GREEN=0x9BD0A7
LABEL_K=4.34
RIGHT=1816.
BOTTOM=ROW+RH*.5+7.
LCTRL=RIGHT-193.*LABEL_K
KEEP_X=LCTRL+113.*LABEL_K
KEEP_Y=BOTTOM+11.*LABEL_K
KEEP_NOW=2339.
def pull_cursor(f):
    p=pressure_arrow(42.)
    return route(f,(
        (2076.,p.x,p.y,p.angle,p.scale),(2079.,1450.,646.,-3.,1.22),
        (2085.,1502.,572.,9.,1.31),(2096.,1732.,647.,12.,1.22),
        (2104.,1817.,674.,4.,1.16),(2108.,1766.,687.,-4.,1.18),
        (2113.,1493.,680.,-11.,1.25),(2119.,727.,655.,-14.,1.39),
        (2124.,117.,669.,-8.,1.23),(2132.,-142.,706.,-2.,1.13)))
def print_shrink(f):
    k=ease(f,2085.,2116.,(.57,.013,.21,1.))
    y=lerp(Y,ROW,k)+39.*sin(pi*k)*sin(2.2)
    w=lerp(HERO.width*HEIGHT,LITERAL.w*RN,k)
    face=1.-ease(f,2099.,2114.,(.48,.02,.28,1.))
    return y,w,face
def reveal_line(c,f):
    t=f-IMPACT
    ptr=pull_cursor(f)
    front=lerp(W+7.,ptr.x,ease(f,2103.5,2108.,(.35,.03,.24,1.)))
    if front>0.:
        grip=Fold(f,ptr,front,ROW)
        c.save()
        grip.left(c)
        fade=1.-smooth(f,2104.,2122.)
        grains(c,cloud(),t,.78*fade)
        sheetmesh(c,t,n=grip.columns,deform=grip)
        grains(c,collar(),f-2076.)
        y,w,face=print_shrink(f)
        exchange.word(c,face,X,y,w,combine(SHARP,PAPER,face))
        c.restore()
    if front>0. and front<W:
        c.save()
        grip.right(c)
        green_row(c,f)
        c.restore()
    elif front<=0.:green_row(c,f)
    arrow(c,ptr)
def number(c,n,y,a=1.,active=False):
    mono(c,str(n),RN*.79,149.,y,VARIABLE if active else GUTTER,a,'r',True)
def green_row(c,f,start=0.):
    if start>=W:return
    c.save()
    clip(c,start,ROW0-3.,W-start,RH+6.)
    state=1.-smooth(f,KEEP_NOW,KEEP_NOW+12.)
    rect(c,0.,ROW0,W,RH,ADD_COLOR,state)
    # The green line and its caret survive as the material is wiped left.
    number(c,7,BASE_DIFF,1.,True)
    if state>.002:
        line(c,170.,ROW,196.,ROW,PALE_GREEN,3.8,state)
        line(c,183.,ROW-13.,183.,ROW+13.,PALE_GREEN,3.8,state)
    js(c,COND,RX,BASE_DIFF,RN)
    c.restore()
def surrounding(c,f):
    u=ease(f,2132.,2157.,(.51,.005,.23,1.))
    v=ease(f,2139.,2162.,(.51,.005,.23,1.))
    if u>0.:
        prior=BASE_DIFF-RH-37.*(1.-u)
        number(c,6,prior,u)
        js(c,PB,RX,prior,RN,u,bright=.78)
    if v>0.:
        post=BASE_DIFF+RH+38.*(1.-v)
        number(c,8,post,v)
        js(c,'}',RX-2.*.6*RN,post,RN,v,bright=.82)
def decision_cursor(f):
    return route(f,((2180.,1854.,905.,-4.,1.04),(2206.,1659.,859.,-3.,1.09),
            (2229.,1319.,871.,-5.,1.04),(2251.,1336.,855.,1.,1.),
            (2283.,1471.,831.,-2.,1.),(2314.,1507.,797.,-1.,1.04),
            (2330.,KEEP_X+31.,KEEP_Y+13.,0.,1.01),
            (2336.,KEEP_X+31.,KEEP_Y+11.,.0,1.01),
            (2339.,KEEP_X+31.,KEEP_Y+11.,.0,.915),
            (2343.,KEEP_X+31.,KEEP_Y+12.,.0,1.02),
            (2367.,1572.,806.,5.,1.06),(2376.,1615.,842.,9.,1.08),
            (2391.,1656.,866.,4.,1.)))
def shortcuts(c,f):
    # The controls belong to the change, immediately beneath its last line.
    # Their proportions and desktop shortcut labels are native UI evidence.
    u=ease(f,2168.,2192.,(.44,.008,.23,1.))
    opacity=smooth(f,2168.,2186.)*(1.-smooth(f,KEEP_NOW+1.,KEEP_NOW+7.))
    if opacity<.002:return
    hit=smooth(f,KEEP_NOW-4.,KEEP_NOW)*(1.-smooth(f,KEEP_NOW,KEEP_NOW+5.))
    hover=smooth(f,2314.,2327.)*(1.-smooth(f,KEEP_NOW+1.,KEEP_NOW+7.))
    local(c,LCTRL,BOTTOM+(1.-u)*19.,LABEL_K)
    # Undo 83 × 22, Keep 108 × 22, 2-point gap.
    rect(c,0.,0.,83.,22.,BASE_EDITOR,opacity,4.)
    rect(c,.4,.4,82.2,21.2,0x41444A,opacity,3.6,stroke(0x42454C,.8,opacity))
    label(c,'Undo',12.15,7.,11.25,0xE2E5E8,opacity,weight=477,track=-.018)
    label(c,'Ctrl+N',10.7,40.5,11.43,0x9C9FA2,opacity,weight=490,track=-.012)
    bg=combine(combine(0x66A868,0x599B5F,hover),0x3B7D54,hit)
    rect(c,85.,0.,108.,22.,bg,opacity,3.8)
    label(c,'Keep',12.15,91.,11.45,0xFFFFFF,opacity,weight=629,track=-.023)
    label(c,'Ctrl+Shift+Y',10.66,124.,11.39,0xE0F0DE,opacity,weight=495,track=-.017)
    c.restore()
def verdict(c,f):
    if f<2135.:return
    current=REV.locate(RSZ,X,RY)
    target=SAVE.locate(KSZ,X,RY)
    if f<2256.:
        for i,q in enumerate(REV.words):
            k=ease(f,2137.+i*3.1,2152.+i*3.5,(.4,.015,.19,1.))
            if k<=.001:continue
            x=current[0]+q.ink[0]*RSZ
            c.save()
            clip(c,x-4.,RY-83.,q.w*RSZ+8.,168.)
            REV.stamp(c,current,RSZ,SHARP,k,q,dx=(1.-k)*-54.,dy=(1.-k)*24.)
            c.restore()
        return
    if f>=2279.:
        tint=combine(PALE_GREEN,SHARP,smooth(f,2308.,2343.))
        SAVE.stamp(c,target,KSZ,tint,part=SAVE.words[0])
        SAVE.stamp(c,target,KSZ,SHARP,part=SAVE.part(SAVE.words[1].start))
        return
    # Keep the word both sentences share. It changes position to make
    # room for the second half of the new instruction.
    t=ease(f,2258.,2278.,(.53,.01,.25,1.))
    old,new=REV.words[1],SAVE.words[1]
    center=lerp(current[0]+old.cx*RSZ,target[0]+new.cx*KSZ,t)
    base=lerp(current[1],target[1],t)
    size=lerp(RSZ,KSZ,t)
    REV.stamp(c,(center-old.cx*size,base),size,SHARP,1.,old)
    # Left and right halves change in different time, on the same baseline.
    c.save()
    clip(c,0.,RY-76.,W,155.)
    for i in [0,2]:
        q=REV.words[i]
        leave=fast(f,2256.+i*1.35,2266.+i*1.35)
        if leave<.999:
            REV.stamp(c,(center-old.cx*size,base),size,SHARP,1.-leave*.55,q,dy=-166.*leave)
    for i in [0,2,3,4]:
        q=SAVE.words[i]
        enter=ease(f,2260.+i*1.47,2271.+i*1.73,(.56,.005,.23,1.))
        if enter>.0:
            SAVE.stamp(c,(center-new.cx*size,base),size,PALE_GREEN if i==0 else SHARP,
                       .62+.38*enter,q,dy=(1.-enter)*165.)
    c.restore()
def review(c,f):
    if f<2136.:
        reveal_line(c,f)
        return
    c.clear(color(BASE_EDITOR))
    surrounding(c,f)
    green_row(c,f)
    shortcuts(c,f)
    verdict(c,f)
    if f>2180.:arrow(c,decision_cursor(f),smooth(f,2180.,2208.))
if __name__=="__main__":
    print(LCTRL,KEEP_X,KEEP_Y,ROW,CENTER_X)
    b=Board(1080)
    review(b.c,2300.)
    b.save('proofs/keep.jpg')
