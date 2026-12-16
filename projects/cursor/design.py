"""1310–1845. An optical read, a real toolbar, one pointed span and a visual prompt."""
from question import *
import focus
EYE=shape('You can also edit by eye.')
EYE_SIZE=EYE.fit(121.,1500.)
MODE=shape('In Design Mode,')
MODE_SIZE=127.
POINT=shape('point to a word.')
POINT_SIZE=124.
MODE_Y=318.
ACTIVE_F=1502.
HIT=1629.
PROMPT2='Add a splash of paint when it lands.'
ORDER2=shape(PROMPT2)
LEAD2=ORDER2.part(0,PROMPT2.index(' when'))
REST2=ORDER2.part(PROMPT2.index('when'))
UPFRONT=ORDER2.fit(99.,1582.)
REQUEST2=shape(PROMPT2,SMALL,440,-.008,14.)
UI_SCALE=3.98
BOX_X=X-220.*UI_SCALE
BOX_Y=480.
BOX_W=440.
BOX_H=91.
AGENT2=1831.
START_2=962.
HOVER=0x519DD0
MUTED=0xA1A7AA
FOLLOW=route(1310.,HIGH_TRACK)
def watch(f):
    return route(f,((1306.,1119.,669.,2.,1.07),
        (1310.,FOLLOW.x,FOLLOW.y,FOLLOW.angle,FOLLOW.scale),(1323.,818.,667.,-10.,1.16),
        (1339.,422.,611.,-6.,1.17),(1355.,513.,592.,2.,1.14),
        (1374.,856.,587.,4.,1.135),(1384.,1149.,612.,6.,1.12),
        (1399.,1428.,624.,2.,1.2),(1417.,1581.,624.,9.,1.14),
        (1432.,1668.,648.,12.,1.05),(1451.,1694.,613.,6.,1.05),
        (1475.,1659.,558.,4.,1.12),(1490.,1650.,542.,2.,1.08),
        (1499.,1648.,534.,1.,1.04),(1502.,1648.,535.,1.,.959),
        (1506.,1630.,543.,2.,1.),(1514.,1552.,583.,3.,1.),
        (1525.,1496.,656.,2.,1.),(1538.,1452.,670.,0.,1.)))
def see(c,f):
    p=watch(f)
    if f<1336.:
        focus.cylinder(c,f,((D,SIZE),(EYE,EYE_SIZE)))
    elif f<1440.:
        amount=smooth(f,1347.,1366.)*(1.-smooth(f,1401.,1426.))
        y=lerp(Y,MODE_Y,ease(f,1423.,1449.,(.5,.015,.25,1.)))
        focus.lens(c,EYE,EYE_SIZE,p.x,amount,y,spread=198.,strength=.593)
def browser_icons(c,unit,pressed,a):
    gray=0x5E6062
    dark=0x414345
    muted=0xABADB0
    cy=20.5
    icon(c,'M-3.1 -5.3 H6.9 M-3.1 0 H6.9 M-3.1 5.3 H6.9',18.,cy,gray,1.31,a)
    for k in [-1,0,1]:dot(c,11.3,cy+k*5.3,1.,gray,a)
    for x,flip in [(49.,False),(79.,True)]:
        icon(c,'M6 0 H-6 M-1 -5 L-6 0 L-1 5',x,cy,muted,1.2,a,1.,180. if flip else 0.)
    icon(c,'M5 4 A6.5 6.5 0 1 1 5 -4 L6.4 -2 M6.4 -6.2 V-1.6 H2.2',109.,cy,dark,1.22,a)
    icon(c,'M0 -7.5 L2.64 -2.83 7.72 -2.1 4.12 1.42 4.78 6.63 0 4.16 -4.78 6.63 -4.12 1.42 -7.72 -2.1 -2.64 -2.83 Z',139.,cy,gray,1.16,a)
    label(c,'http://',13.6,167.,cy+.3,MUTED,a,track=-.006)
    label(c,'localhost',13.6,207.,cy+.3,0x444749,a,weight=500,track=-.006)
    label(c,':8000',13.6,268.,cy+.3,MUTED,a,weight=451,track=-.006)
    # Right edge of the editor browser. The pen stays anchored to the active pill.
    x=unit-83.
    y=cy
    n=pressed
    if n>.0:
        rect(c,x-14.-75.*n,cy-14.,28.+75.*n,28.,0xDFE6EF,a*n,14.)
        if n>.35:
            # Keep the moving nib outside the label's reveal.
            c.save()
            clip(c,x-72.*n+12.,cy-14.,72.*n-24.,28.)
            label(c,'Design',14.,x-60.,y,0x407A9C,a*smooth(n,.46,.91),weight=492,track=-.013)
            c.restore()
            close(c,x-.5,y,0x8FAABA,a*n,.47)
    pen_design(c,x-72.*n,cy,combine(dark,0x4C7E9F,n),a)
    terminal=unit-53.
    rect(c,terminal-7.5,cy-5.8,14.9,11.6,dark,a,1.,stroke(dark,1.19,a))
    icon(c,'M-4 -3 L-1 0 L-4 3 M1 2.7 H4.1',terminal,cy,dark,1.23,a)
    more(c,unit-23.,cy,dark,a,.56)
def toolbar(c,f):
    k=3.23
    w=W/k
    enter=ease(f,1431.,1460.,(.48,.015,.25,1.))
    leave=ease(f,1522.,1555.,(.51,.005,.215,1.))
    if enter<.001 or leave>.999:return
    top=lerp(640.,458.,enter)-61.*leave
    a=smooth(f,1436.,1457.)*(1.-smooth(f,1525.,1545.))
    local(c,0.,top,k)
    rect(c,0.,0.,w,41.,0xF5F6F7,a)
    line(c,0.,0.,w,0.,0xE2E4E6,.94,a)
    line(c,0.,41.,w,41.,0xE1E3E4,1.,a)
    hover=smooth(f,1482.,1494.)*(1.-smooth(f,1502.,1506.))
    rect(c,w-97.,6.5,28.,28.,0xE3E4E7,hover,6.)
    browser_icons(c,w,ease(f,1502.,1513.,(.35,.03,.24,1.)),a)
    c.restore()
def page_y(f):
    t=ease(f,1448.,1474.,(.52,.01,.225,1.))
    u=ease(f,1521.,1557.,(.51,.025,.24,1.))
    v=ease(f,1647.,1683.,(.52,.006,.23,1.))
    return lerp(lerp(lerp(889.,785.,t),651.,u),296.,v)
def page_size(f):
    return lerp(SIZE,141.,ease(f,1647.,1683.,(.52,.006,.23,1.)))
def mode_title(c,f):
    if f<1440.:
        see(c,f)
        return
    if f<1558.:
        origin=MODE.locate(MODE_SIZE,X,lerp(Y,MODE_Y,ease(f,1423.,1449.,(.5,.015,.25,1.))))
        for i,p in enumerate(MODE.words):
            q=ease(f,1435.+i*1.6,1447.+i*1.88)
            k=fast(f,1555.,1564.)
            tone=DARK if i!=1 else combine(DARK,ACCENT,smooth(f,1502.,1510.)*(1.-smooth(f,1528.,1556.)))
            MODE.stamp(c,origin,MODE_SIZE,tone,.62+.38*q,p,dy=(1.-q)*29.-k*76.)
    elif f<1665.:
        t=POINT
        sz=POINT_SIZE
        pos=t.locate(sz,X,MODE_Y)
        for i,p in enumerate(t.words):
            appear=ease(f,1551.+i*1.4,1564.+i*1.57)
            out=ease(f,1655.+i*.42,1663.+i*.42)
            t.stamp(c,pos,sz,DARK,(.75+.25*appear)*(1.-out),p,dy=(1.-appear)*28.-143.*out)
def probe(f):
    if f<1538.:return watch(f)
    return route(f,(
        (1538.,1452.,670.,0.,1.),(1547.,1424.,625.,0.,1.),
        (1559.,1298.,612.,0.,1.),(1565.,1204.,638.,0.,1.),
        (1575.,1117.,653.,0.,1.),(1586.,1029.,671.,0.,1.),
        (1599.,1016.,669.,0.,1.),(1619.,1014.,659.,0.,1.),
        (1626.,1007.,651.,0.,1.),(1629.,1005.,649.,0.,.865),
        (1632.,1007.,649.,0.,1.),(1641.,1010.,651.,0.,1.)))
def tag(c,x,y,word,a):
    k=2.62
    label_text='span "'+word+'"'
    ui=shape(label_text,SMALL,475,-.016,14.)
    w=ui.width*15.3+31.
    local(c,x+12.*k,y+21.*k,k)
    shade(c,0.,0.,w,35.,8.,a*.75)
    rect(c,0.,0.,w,35.,HOVER,a*.94,8.)
    ui.stamp(c,ui.locate(15.3,w*.5,17.8),15.3,WHITE,a)
    c.restore()
def span_edges(q,size,center,mid):
    # The span has 0.095 em padding and a 1.2 em line height. The outer
    # hit area extends a little further vertically as a separate element.
    return (center+(q.x-.095-q.cx)*size,mid-.60*size,
            (q.adv+TRACK+.19)*size,1.20*size)
def design_target(f,origin,mid,sz):
    if f>=HIT:return JUMP
    p=probe(f)
    if abs(p.y-mid)>.60*sz:return None
    dist=[]
    for i,word in enumerate(D.words):
        left=origin[0]+(word.x-.095)*sz
        right=left+(word.adv+TRACK+.19)*sz
        dist.append((max(0.,left-p.x,p.x-right),i))
    d,i=min(dist)
    # A couple of screen pixels between elements do not generate a flash.
    return i if d<5. else None
def selection(c,f):
    mid=page_y(f)
    sz=page_size(f)
    a=smooth(f,1447.,1466.)
    if a<.002:return
    short=smooth(f,1637.,1655.)
    alignment=X-(D.words[3].cx-D.cx)*sz*smooth(f,1648.,1683.)
    origin=D.locate(sz,alignment,mid)
    p=probe(f)
    selected=smooth(f,HIT,HIT+4.)
    hovered=design_target(f,origin,mid,sz)
    if hovered is not None:
        hover=smooth(f,1534.,1543.)
        q=D.words[hovered]
        center=origin[0]+q.cx*sz
        x0,y0,ww,hh=span_edges(q,sz,center,mid)
        rect(c,x0,y0,ww,hh,0x82BDD9,hover*lerp(.044,.144,selected))
        rect(c,x0,y0,ww,hh,ACCENT,hover,0,
             stroke(combine(0x9CC2D5,0x319BD7,selected),lerp(3.,4.7,selected),hover))
    for j,word in enumerate(D.words):
        b=a
        if j!=JUMP:b*=1.-short
        D.stamp(c,origin,sz,DARK,b,word)
    if f<1630. and hovered==3:
        tag(c,p.x,p.y,'jump',smooth(f,1587.,1595.)*(1.-smooth(f,1627.,1630.)))
def design(c,f):
    mode_title(c,f)
    if f>1430.:toolbar(c,f)
    if f>1445.:selection(c,f)
    if f<1637.:
        p=probe(f)
        swap=smooth(f,1512.,1518.)
        arrow(c,p,1.-swap)
        cross(c,p,swap*(1.-smooth(f,1630.,1637.)))
def bubblefield(c,f):
    # This reference bubble belongs to the selected span in the running page.
    # Shape follows the June clip. The model name and controls are UI, not copy.
    enter=ease(f,1763.,1792.,(.56,.01,.22,1.))
    fold=fast(f,1835.,1850.)
    a=smooth(f,1769.,1788.)*(1.-fold)
    if a<.001:return
    local(c,BOX_X,BOX_Y-116.*fold,UI_SCALE)
    t=lerp(4.,0.,enter)
    h=lerp(62.,BOX_H,enter)
    shade(c,0.,t,BOX_W,h,13.,a)
    rect(c,0.,t,BOX_W,h,FIELD,a,13.)
    delay=smooth(f,1777.,1791.)*(1.-fold)
    pointer_label(c,20.5,22.,PROMPT_BLUE,delay)
    label(c,'span',16.,31.,22.,PROMPT_BLUE,delay,weight=500,track=-.008)
    y=h-24.
    rect(c,11.,y-14.,52.,28.,0xF0EDFA,delay,14.)
    model_glyph(c,29.,y,delay,.95)
    close(c,50.2,y,0x807DAC,delay,.51)
    label(c,'Composer 2.5 Fast',14.84,72.,y+1.,0x49494A,delay,weight=445,track=-.007)
    down(c,214.,y,0x949597,delay,.69)
    microphone(c,380.,y,delay)
    submit(c,414.,y,14.,delay,smooth(f,1829.,1831.)*(1.-smooth(f,1831.,1835.)),
           smooth(f,1831.,1836.),0x232323)
    c.restore()
def instruction(c,f):
    if f<1660.:return
    first=110.
    q=ease(f,1739.,1765.,(.54,.008,.21,1.))
    enter=ease(f,1763.,1792.,(.56,.01,.22,1.))
    fold=fast(f,1835.,1850.)
    if f<1764.:
        base=ORDER2.locate(UPFRONT,X,583.)
        start_x=X-LEAD2.cx*first
        start_y=583.-LEAD2.cy*first
        origin=(lerp(start_x,base[0],q),lerp(start_y,base[1],q))
        size=lerp(first,UPFRONT,q)
        for i,p in enumerate(ORDER2.words):
            if i<5:
                start=(1661.,1663.,1665.,1668.,1670.)[i]
                enter_word=ease(f,start,start+11.,(.32,.005,.21,1.))
            else:
                start=1740.+(i-5)*2.5
                age=progress(f,start,start+15.)
                delta=max(0.,f-(start+15.))
                enter_word=smooth(age,0.,.77)
            if enter_word<.002:continue
            x=origin[0]+p.ink[0]*size
            y=origin[1]+p.cy*size
            if i>=5:
                wq=min(x+8.+p.w*size,W+90.)
                c.save()
                clip(c,x-9.,y-80.,wq-x+13.,160.)
            ink=combine(0x285583,DARK,smooth(enter_word,.18,.96))
            if i==4:
                ink=combine(ink,0x263F73,smooth(f,1681.,1700.)*(1.-smooth(f,1731.,1758.)))
            drop=(1.-enter_word)*39. if i<5 else -82.*(1.-age*age)-10.*sin(delta*.89)*exp(-delta*.34)
            ORDER2.stamp(c,origin,size,ink,enter_word,p,dy=drop)
            if i==4 and f>1683. and f<1753.:
                mark_x=x+p.w*size*.5
                q0=ease(f,1684.,1713.,(.42,.005,.24,1.))
                depart=ease(f,1730.,1752.,(.6,.03,.35,1.))
                swipe(c,'lapis',peak(mark_x,y+64.,p.w*size*1.17,15.,-3.1),q0,depart,
                      pressure=1.-.4*depart,steps=17,bands=4,taper=.28)
            if i>=5:c.restore()
        return
    target_size=16.1*UI_SCALE
    target_width=REQUEST2.width*target_size
    width=lerp(ORDER2.width*UPFRONT,target_width,enter)
    size=width/REQUEST2.width
    x=lerp(X-.5*ORDER2.width*UPFRONT,BOX_X+75.*UI_SCALE,enter)
    y=lerp(583.,BOX_Y+22.*UI_SCALE,enter)-116.*fold
    transfer.transfer(c,ORDER2,REQUEST2,progress(f,1765.,1792.),x,y,width,BODY,1.-fold)
    caret=smooth(f,1786.,1791.)*(1.-smooth(f,1807.,1812.)+smooth(f,1820.,1824.))
    if f<1831.:rect(c,x+width+4.,y-size*.565,4.4,size*1.1,BODY,caret)
def present(c,f):
    design(c,f)
    if f>1763.:bubblefield(c,f)
    instruction(c,f)
if __name__=="__main__":
    print(EYE_SIZE,UPFRONT,UI_SCALE,REQUEST2.width*16.1,BOX_W-75.)
    b=Board(1080)
    present(b.c,1805.)
    b.save('proofs/pointed.jpg')
