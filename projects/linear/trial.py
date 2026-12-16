"""The punctuation track becomes a passing test, then a repaired local browser replay."""
from blocking import *
import desktop as U
import opener as O
import revision as C
import bay
import voyage as V

PUNCT=902
ORBIT=917
CONSOLE=947
STATUS=1030
HANDOVER=1097
ARRIVED=1164
RESTORE=1268
FILLED=1342
LEAVE=1372
SWAP=1536
TERMINAL='132334'
BRIGHT='F1F6FE'
MINT='7BE5AE'
TRACK='FF7245'
RESULT='ok 1 - Line 2 stops at Harbor'
STATUS_TXT='ok 1 - '
DETAIL_TXT='Line 2 stops at '
SZ=59.
PITCH=tw('M',SZ,500,m=True)
X=960.-len(RESULT)*PITCH*.5
Y=510.
DIR_X=X+(len(RESULT)-6)*PITCH
TARGET_X=DIR_X+3*PITCH
TARGET_Y=699.
OPERATOR=C.TX+(C.TCODE[8].index('.')+.5)*C.TW,C.CHECK_START+C.TS*.294
APP_X=1176.
SIDEBAR=.738
APP_TITLE_H=66.
PHASE=3.
def syntax_anchor(c,f):
    x=C.T_HARBOR
    y=C.CHECK_START
    if f<916:
        C.quote(c,C.NAME,x,y,C.TS,1)
        return
    q=sm(f,917,956)
    z=sm(f,916,946)
    sx=lerp(x,DIR_X,q)
    sy=glide(f,[(916,y),(935,573,-4.99),(956,Y)])
    sz=lerp(C.TS,SZ,q)
    C.mono(c,C.NAME,sx,sy,sz,C.STR)
    if f>918:
        with save(c):
            aperture=sk.Path();aperture.addCircle(*OPERATOR,circle(f))
            c.clipPath(aperture,doAntiAlias=True)
            C.mono(c,C.NAME,sx,sy,sz,'FFF2C8')
    for offset in (-1,6):
        b=1-sm(f,918,933)
        h=sz*.6*offset
        s=-1 if offset==-1 else 1
        C.mono(c,'"',sx+h+s*(1-b)*34,sy+22*(1-b),sz,C.STR,b)
def circle(f):
    return glide(f,[(906,0),(916,4.14),(920,15.2,5.1),(926,89,35.9),(939,1357,136.72),(947,2112)])
def syntax_background(c,f):
    if f<CONSOLE:
        C.tests(c,f,False)
        x,y=OPERATOR
        r=circle(f)
        if r>0:
            circ(c,x,y,r+2.7,'FFF0D5',sm(f,917,930))
            circ(c,x,y,r,TERMINAL)
    else:c.clear(col(TERMINAL))
def track_figure(f):
    """The underline lengthens into the route. Its free end meets the assertion's dot."""
    dot_x,dot_y=OPERATOR
    x0=glide(f,[(903,C.T_HARBOR),(912,C.T_HARBOR),(922,dot_x),(936,141,-54.),(947,-246)])
    x1=glide(f,[(903,C.T_HARBOR),(916,C.T_HARBOR+6*C.TW,3.8),(956,1627)])
    y=glide(f,[(902,C.CHECK_START+C.TS*.59),(922,C.CHECK_START+C.TS*.59),(968,642.)])
    dy=glide(f,[(943,0),(972,39.,1.16),(999,TARGET_Y-642.)])
    w=glide(f,[(901,0),(912,6.),(925,6.),(957,14.01),(1005,12.2)])
    center=TARGET_X
    if x1-x0<=1:return sk.Path(),w,x0,x1,y
    if dy<.001 or x0>center-239 or x1<center+239:
        p=poly([(x0,y),(x1,y)])
    else:
        p=poly([(x0,y),(center-243,y),(center-166,y,center-186,y+dy,center-108,y+dy),
                (center+108,y+dy),(center+186,y+dy,center+166,y,center+243,y),(x1,y)])
    return p,w,x0,x1,y+dy
def cart(c,x,y,k=3.,angle=0):
    with save(c,x,y,k,angle):
        for j in (-1,0):box(c,(j+.36)*23.65,-4.03,7.44,8.06,'223848',1)
        for j in (-1,0,1):
            with save(c,j*23.65,0):bay.wagon(c,j)
def guide(c,f):
    p,w,a,b,y=track_figure(f)
    if w<.07:return
    alpha=1-sm(f,1120,1152)
    if alpha>0:
        if f<=930:
            left=(a,y)
            # Pull the first pixel of the bar into contact with the dot before leveling it.
            yy=left[1]+(OPERATOR[1]-left[1])*pulse(f,913,9,9)
            p=poly([(a,yy),(lerp(a,b,.21),left[1],b,left[1])])
        path(c,p,TRACK,w,alpha)
        if f>923:
            circ(c,b,y,w*.48,TRACK,alpha*(1-sm(f,925,937)))
    if f>957 and f<1141:
        v=land(f,957,981,.077,.59)
        s=sm(f,956,981)*(1-sm(f,1112,1138))
        circ(c,TARGET_X,y,23*v,'0D1C2A',s)
        circ(c,TARGET_X,y,15*v,BRIGHT,s)
    # The green mark travels no farther than the test it confirms.
    if STATUS-4<=f<1113:
        t=sm(f,STATUS-4,1066)
        circ(c,TARGET_X,TARGET_Y,25+61*out(t,0,1,1.58),MINT,.64*(1-t),3.)
        glow(c,TARGET_X,TARGET_Y,150,'6DDBA6',pulse(f,1023,11,45)*.34)
def progress(f):
    return glide(f,[(951,-105.,18.7),(981,521.,22.49),(1008,1098.,17.86),(STATUS+2,TARGET_X),(1112,TARGET_X)])
def train_on_test(c,f):
    if f<951 or f>=HANDOVER:return
    t=progress(f)
    line,_,a,b,y=track_figure(f)
    if not line.isEmpty():
        ms=sk.PathMeasure(line,False,4.)
        lo,hi=0.,ms.getLength()
        for i in range(13):
            mid=(lo+hi)*.5
            if ms.getPosTan(mid)[0].x()<t:lo=mid
            else:hi=mid
        bay.metro(c,ms,(lo+hi)*.5,2.79)
def console_text(c,f):
    # The shell command and TAP line are actual output from the local example.
    command='node --test'
    if f<935:return
    shift=-67*sm(f,1096,1121)
    alpha=1-sm(f,1099,1121)
    with save(c,0,shift):
        for i,w in enumerate(['$','node','--test']):
            px=X if i==0 else X+52 if i==1 else X+52+tw('node ',49,470,m=True)
            t=936+5*i
            C.mono(c,w,px,378-32*(1-out(f,t,t+20)),49,'94A8BC' if i==0 else 'BECEDD',alpha*sm(f,t,t+13),470)
        for i,(before,token) in enumerate([('','Line 2'),('Line 2 ','stops'),('Line 2 stops ','at')]):
            t=948+i*7
            C.mono(c,token,X+(len(STATUS_TXT)+len(before))*PITCH,Y+20*(1-out(f,t,t+17)),SZ,BRIGHT,alpha*sm(f,t,t+12))
        if f>=STATUS:
            q=sm(f,STATUS,1044)
            with save(c):
                clip(c,X-13,Y-54,13+q*7*PITCH,99)
                C.mono(c,'ok 1',X,Y,SZ,MINT,alpha,540)
                C.mono(c,'-',X+5*PITCH,Y,SZ,'8A9EB5',alpha,500)
        if f>=956:C.mono(c,'Harbor',DIR_X,Y,SZ,'FFF2C8',alpha)
def running(c,f):
    syntax_background(c,f)
    if f<956:syntax_anchor(c,f)
    console_text(c,f)
    if f<HANDOVER:guide(c,f)
    train_on_test(c,f)

@cache
def stable_rail():
    s=sk.Surface(468,1080);c=s.getCanvas();c.clear(col('FFFFFF'))
    c.scale(SIDEBAR,SIDEBAR)
    U.draw_sidebar(c,height=1080/SIDEBAR)
    return s.makeImageSnapshot()
@cache
def split_result():
    s=sk.Surface(1920,1080);draw_split(s.getCanvas(),1182)
    return s.makeImageSnapshot()
def splitUI(c,f):
    if f<1180:draw_split(c,f)
    else:c.drawImage(split_result(),0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
def draw_split(c,f):
    c.clear(col('FFFFFF'))
    with save(c):
        clip(c,0,0,U.SIDE*SIDEBAR+2,1080)
        c.drawImage(stable_rail(),0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
    box(c,0,0,1920,APP_TITLE_H,U.RAIL)
    for i,(base,edge) in enumerate([('FA615A','DF564D'),('FCBF2D','E6AA20'),('29C443','24B739')]):
        circ(c,36+29*i,33,8.7,edge);circ(c,36+29*i,33,8.08,base)
    for i,name in enumerate(('back','forward')):U.stroke(c,name,133+38*i,33,23,'69696A' if not i else 'C1C1C1')
    txt(c,U.TAG,960,32,23.5,U.BODY,558,align=.5,k=-.022)
    U.stroke(c,'terminal',1823,33,24,'555556',1.45)
    U.stroke(c,'panel',1876,33,24,'555556',1.49)
    # The thread returns with the actual change count and a review affordance.
    x=521
    y=181
    right=1115
    with save(c):
        b=1-sm(f,1101,1143)
        c.translate(-144*b,0)
        msg='Add Harbor to Line 2.'
        w=tw(msg,31.8,431,k=-.023)+59
        box(c,right-w,y,w,124,'F1F1F1',32)
        txt(c,msg,right-w+29,y+36,31.8,U.BODY,431,k=-.023)
        txt(c,'Test the replay.',right-w+29,y+84,31.8,U.BODY,431,k=-.023)
        pill=tw('1 comment',26.3,475,k=-.019)+65.
        box(c,right-pill,109,pill,53,WHITE,25)
        box(c,right-pill,109,pill,53,'E0E2E4',25,1,1.65)
        U.stroke(c,'comment',right-pill+28,135,25,U.SECOND,1.49)
        txt(c,'1 comment',right-pill+49,134,26.3,U.BODY,475,k=-.019)
    with save(c):
        q=sm(f,1113,1164)
        c.translate(0,51*(1-q))
        txt(c,'Line 2 stops at Harbor.',x,438,34.8,U.BLACK,461,k=-.023)
        txt(c,'The replay test passed.',x,493,34.8,U.BLACK,439,k=-.023)
    with save(c):
        q=land(f,1128,1179,.025,.78)
        c.translate(0,135*(1-q))
        U.changed_files(c,514,577,1.)
    line(c,APP_X,APP_TITLE_H,APP_X,1080,'E2E3E4',1.6)

def lay(f):
    k=sm(f,RESTORE,FILLED)
    ax=lerp(APP_X,0.,k)
    cx=(1920.+ax)*.5
    cy=lerp(659.,540.,k)
    z=lerp(2.62,3.,k)
    return ax,cx,cy,z
def route_depth(f):
    return glide(f,[(1181,0),(1224,.082,.00497),(1265,.504,.0132),(1304,.949,.0051),(1323,1.)])
def waiting_train(f):
    return glide(f,[(LEAVE,0),(1398,43.,3.01),(1454,296.,5.03),(1498,501.,4.57),(1509,544.,3.2)])
def map_layer(c,f,train=True,rail=True):
    ax,cx,cy,z=lay(f)
    d=route_depth(f)
    wake=pulse(f,1291,32,71)
    halo=sm(f,1294,1379)
    with save(c):
        clip(c,ax,-1,1921-ax,1082)
        with save(c,cx,cy,z):
            bay.mapview(c,(f-1384)/60,d,0,wake,halo,ui=0,show_train=False,rail=rail)
            if train:
                _,ms,_=bay.measures(d);center=bay.pts(d)
                if f<1505:bay.metro(c,ms,center+waiting_train(f))
                if f>1440:bay.metro(c,ms,center+V.distance(f))
def proof(c,f):
    if f>=FILLED:
        map_layer(c,f,True)
        return
    ax,cx,cy,k=lay(f)
    with save(c):
        clip(c,0,0,ax+1,1080)
        c.translate(ax-APP_X,0)
        splitUI(c,f)
    with save(c):
        map_layer(c,f,True)
    with save(c,ax,0):
        v=1-sm(f,1270,1325)
        height=APP_TITLE_H*v
        box(c,0,0,1920,height,U.RAIL)
        if v>0:
            with save(c,0,height-(1-v)*140):U.tabs(c,1920-ax,.742,False)
            U.stroke(c,'terminal',1823-ax,height-32,24,'555556',1.45,v)
            U.stroke(c,'panel',1876-ax,height-32,24,'555556',1.49,v)
            line(c,0,height,0,1080,U.RULE,1.41,v)
@cache
def edge_geography():
    # The full chart slides under the passing terminal rail. On the left of the
    # final browser division, taper only the street detail into the former shell.
    s=sk.Surface(int(APP_X),1080);c=s.getCanvas();c.clear(col(TERMINAL))
    _,cx,cy,z=lay(1164)
    with save(c,cx,cy,z):
        c.drawImageRect(bay.geography(),R(-485,-270,970,540),sk.SamplingOptions(sk.FilterMode.kLinear))
        bay.northern_line(c)
        for x,y in [(-302,-157),(-229,-104)]:bay.station(c,x,y,1,5)
    box(c,0,0,APP_X,1080,grad(302,0,APP_X,0,[(TERMINAL,1.),(TERMINAL,.65),(TERMINAL,.16),(TERMINAL,0.)],[0,.24,.63,1]))
    return s.makeImageSnapshot()
def transition(c,f,land=True):
    # Turn the test train into a train in the actual replay.
    t=sm(f,1098,1161)
    y0=glide(f,[(1097,TARGET_Y),(1108,TARGET_Y),(1139,561.,-3.54),(1162,659.-48*2.62)])
    x0=glide(f,[(1097,TARGET_X),(1108,TARGET_X),(1140,1471.,6.1),(1162,(APP_X+1920)*.5)])
    running(c,f)
    if land and 1114<f<1154:
        p=sk.Paint(Alphaf=sm(f,1114,1141))
        c.drawImage(edge_geography(),0,0,sk.SamplingOptions(sk.FilterMode.kLinear),p)
    # Terminal dark meets the dark background of the local map first.
    if f>1100:
        with save(c):
            clip(c,APP_X,0,1920-APP_X,1080)
            with layer(c,sm(f,1114,1141)):
                map_layer(c,f,False,False)
    # Keep one continuous rail as its terminal baseline becomes a piece of the browser route.
    h=57*(1-sm(f,1097,1159))
    y=y0-h
    right=lerp(1627.,2217.,sm(f,1097,1142))
    line_route=poly([(-246,y),(x0-243,y),(x0-166,y,x0-186,y0,x0-108,y0),
                     (x0+108,y0),(x0+186,y0,x0+166,y,x0+243,y),(right,y)])
    t0=sm(f,1103,1151)
    path(c,line_route,'0B1018',13*2.62,.9*t0)
    path(c,line_route,'651E18',10*2.62,t0)
    path(c,line_route,blend(TRACK,'FF7046',t0),lerp(12.2,8.4*2.62,t0))
    path(c,line_route,'FFA380',3.1*2.62,.34*t0)
    circ(c,x0,y0,23,'0D1C2A',1-sm(f,1097,1122))
    circ(c,x0,y0,15,BRIGHT,1-sm(f,1097,1122))
    front=glide(f,[(1106,0),(1128,683,44.3),(1153,APP_X)])
    if front>0:
        with save(c):
            clip(c,0,0,front,1080)
            c.translate(front-APP_X,0)
            splitUI(c,f)
    if f>1124:
        v=sm(f,1124,1164)
        with save(c):
            clip(c,APP_X,0,1920-APP_X,412)
            box(c,APP_X,0,1920-APP_X,APP_TITLE_H*v,U.RAIL)
            with save(c,APP_X,APP_TITLE_H*v-(1-v)*140):
                U.tabs(c,1920-APP_X,.742,False)
            U.stroke(c,'terminal',1823,APP_TITLE_H*v-32,24,'555556',1.45,v)
            U.stroke(c,'panel',1876,APP_TITLE_H*v-32,24,'555556',1.49,v)
    cart(c,x0,y0,lerp(2.79,2.62,t))
def resolve(c,f):
    if f<PUNCT:C.before_result(c,f)
    elif f<HANDOVER:running(c,f)
    elif f<ARRIVED:transition(c,f)
    elif f<SWAP:proof(c,f)
    else:V.prior_chart(c,f)
def sheets():
    ff=[909,921,930,940,956,985,1012,1054,1113,1128,1138,1154,1205,1275,1313,1365,1409,1490]
    contact([(f,resolve) for f in ff],'trial',432)
    for n in [1051,1219,1333]:still(lambda c:resolve(c,n),f'proof{n}')
if __name__=='__main__':sheets()

