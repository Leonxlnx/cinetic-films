"""A resolved arrival, the original mark and an alternate editorial identity."""
from blocking import *
import express as X, opener as O, signature as S, dusk as D
K=O.K
Y=O.YY
TRACK=O.TRACK
DARK=O.COAL
ORANGE=O.ACCENT
PAPER=O.PAPER
BRANCH=2520
CLOSE=2443
NOSE=960+(501-160)*K
def steel(c,x,y,k,light=True):
    with save(c,x,y,k):
        line(c,0,0,0,166,'273E4C',6)
        line(c,1,1,1,165,'CBD9DA',2.2)
        line(c,0,0,0,166,'FFF2C8',.8,.72)
def view_beyond(c,f,number):
    # A matched postcard through the open vestibule.
    t=(f-2362)/60.
    box(c,-71,-119,142,201,'142D3B')
    box(c,-59,-102,118,162,grad(0,-99,0,68,['72628A','FE9D69','FFD682','1988A1','27516C'],[0,.23,.49,.59,1]),5)
    with save(c):
        clip(c,-59,-102,118,162,5)
        circle=29 if number==1 else 18
        cx=6+1.6*t if number==1 else 42+t
        circ(c,cx,-49,circle,'FFF7C6')
        glow(c,cx,-47,circle*1.67,'FFE98F',.38)
        for j in range(3):line(c,-63+j*17,-75+4*j,-4+j*7,-75+4*j,'FFCB84',1.48-j*.22,.92)
        path(c,[(-72,-19),(-47,-39),(-27,-27),(-14,-32),(12,-12),(37,-25),(64,-36),(67,2),(-69,2)],'A35556')
        path(c,[(-65,-11),(-55,-20),(-32,-13),(-22,-17),(0,-5),(17,-8),(43,-21),(62,-26),(63,4),(-67,5)],'5E4461')
        box(c,-60,5,120,56,grad(0,6,0,55,['E68B62','338AA0','136677']))
        for i in range(16):
            yy=8+i*3;u=6+8*sin(i*1.77+t*2.)
            line(c,cx-u,yy,cx+u+7,yy,'FFEB96',.83,.8)
        if number==1:
            D.beacon(c,-29,36,.192)
            D.boat(c,25+t*3.1,44+cos(t*3.)*.8,.142)
        else:
            D.boat(c,-9+2.6*t,34+cos(t*2.7),.36)
            D.boat(c,37+2*t,47+sin(t*2.),.19,True)
        box(c,-61,-104,122,16,grad(0,-101,0,-88,[('172437',.74),('172437',0)]))
        for x in (-48,48):steel(c,x,-109,1.04)
        for n in range(2):
            u=(21 if number==1 else -30)+n*11-6*t;v=(-73 if number==1 else -57)+n*5+cos(3*t+n)
            path(c,[(u-5,v-1),(u-2,v-1,u,v+2),(u+3,v-1,u+5,v)],'152D43',1.03)
    line(c,-48,60,48,60,'AAB8B6',3)
    box(c,-42,-110,84,5,'486070',2)
    line(c,-33,-108,33,-108,'FFFFDC',2.2)
    box(c,-62,61,124,10,'556874',1.6)
    for x in [-45,-28,-11,11,28,45]:
        line(c,x,63,x*1.18,70,'273B4E',.91)
def opening(c,f,x,n):
    p=glide(f,[(2341+n*2.9,0),(2349+n*2,.087,.033),(2369+n*1.9,1.0),(2413,1.0),(2432,.069,-.021),(CLOSE,0)])
    if p<=0:return
    with save(c,x,0):
        with save(c):
            clip(c,-64.7,-113.7,129.4,186.5,4.95)
            view_beyond(c,f,n)
            for s in (-1,1):
                with save(c):
                    shift=p*56.1*s
                    c.translate(shift,0)
                    clip(c,-65 if s<0 else -1.26,-119,66.26,198)
                    X.doors(c,0)
        box(c,-65.1,-114.3,130.2,186.8,'1C3445',5.3,.77,.89)
def arriving(f):
    return glide(f,[(2208,225,19.4),(2240,773,13.6),(2272,1129,8.35),(2304,1321,3.04),
        (2333,NOSE),(CLOSE,NOSE),(2464,1722.,35.2),(2496,3888.,83.7),(2520,5780.,67.)])
def settled_train(c,f):
    if f<2522:
        x=arriving(f)
        k=1-sm(f,2499,2521)
        if k>0:
            with layer(c,k):X.rail(c,TRACK,1.14,True)
        if f<=2518:
            tail=x-3052*K
            start=max(-300,tail-10);e=min(2220,x+36)
            if e>start:
                box(c,start,TRACK-6.1,e-start,22.4,grad(start,0,e,0,[('182E3E',0),('152638',.42),('112943',.39),('213B4A',0)],[0,.12,.87,1]),13,b=11.)
            tc=(f-2193)/60-((min(max(f-2321,0),122))/68.)
            X.train(c,x,Y,K,tc,'Harbor',True)
            if 2340<f<CLOSE:
                with save(c,x-501*K,Y,K):
                    opening(c,f,-318,0)
                    opening(c,f,160,1)
def line_center(f):
    return glide(f,[(2205,285),(2274,285),(2296,328,2.17),(2313,343),(2329,338),(2416,338),(2456,345)])
SIZE=77
WEIGHT=511
SPACING=-.039
PART1='Next stop,'
PART2='Harbor'
W1=tw(PART1,SIZE,WEIGHT,k=SPACING)
W2=tw(PART2,SIZE,WEIGHT,k=SPACING)
SPACE=.237*SIZE
X0=960-(W1+W2+SPACE+.2*SIZE)*.5
X1=X0+W1+SPACE
END_X=X1+W2+10
END_Y=540+SIZE*.283
def station_head(f):
    a=699-44*sm(f,2266,2311)
    y=line_center(f)
    left=poly([(a,285),(795,285),(894,285,865,y,960,y)])
    return onpath(left,out(f,2252,2304,1.65))[:2]
def line_handle(f):
    if f<2304:return station_head(f)
    if f<2412:return 960.,line_center(f)
    center=glide(f,[(2412,960),(2431,1166.,11.9),(2443,END_X+3.),(2453,END_X)])
    y=glide(f,[(2414,338),(2436,334.,-.72),(2454,307.2),(2497,307.2),
               (2518,555.31,4.16),(2526,END_Y)])
    return center,y
def station_names(c,f):
    if f>2457:return
    sx=sm(f,2266,2311)
    exit=sweep(f,2414,2450,.05,.43)
    sep=44*sx+731*exit
    a=699-sep;b=1329+sep
    y=285;dy=line_center(f)-y
    txt(c,O.FROM,a-47,y-2,64,DARK,499,align=1,k=-.038)
    txt(c,O.TO,b+47,y-2,64,DARK,499,k=-.038)
    p=poly([(a,y),(795,y),(894,y,865,y+dy,960,y+dy),(1055,y+dy,1026,y,1125,y),(b,y)])
    r=sm(f,2411,2437)
    path(c,reveal(p,0,.50*(1.-r)+.06*(1-r)),ORANGE,10,1-r**3)
    path(c,reveal(p,.5+.5*r,1),ORANGE,10,1-r**3)
    for point in (a,b):
        circ(c,point,y,17.1,DARK)
        circ(c,point,y,10.8,PAPER)
    if f<2305:
        x,y=station_head(f)
        with save(c,x,y,sm(f,2245,2257)*(1-sm(f,2297,2306))):
            circ(c,0,0,14.4,ORANGE)
            path(c,[(-2,-4.8),(2.4,0),(-2,4.8)],PAPER,2.65)

def answer_y(f):
    return glide(f,[(2291,246),(2310,231),(2324,234),(2412,234),(2453,285.4),
                    (2497,285.4),(2518,533.52,4.45),(2526,540)])
def station_phrase(c,f):
    if f<=2282:return
    # The answer is phrased using the same baseline as the opening question.
    x=glide(f,[(2280,960-W2*.5),(2412,960-W2*.5),(2453,X1)])
    y=answer_y(f)
    if f<2317:
        # A small shutter above the rail opens up as the station sinks into place.
        u=land(f,2283,2316,.048,.70)
        with save(c):
            clip(c,957-W2*.58,154,W2*1.24,117)
            txt(c,PART2,x,y+92*(1-u),SIZE,DARK,WEIGHT,k=SPACING)
    else:
        txt(c,PART2,x,y,SIZE,DARK,WEIGHT,k=SPACING)
    if f>=2453:
        txt(c,PART1,X0,y,SIZE,DARK,WEIGHT,k=SPACING)
    elif f>2426:
        # A separate lift for each word, using the final spacing throughout.
        split=(tw('Next',SIZE,WEIGHT,k=SPACING)+tw('Next ',SIZE,WEIGHT,k=SPACING))*.5
        start=x-SPACE-W1
        for i,(a,b) in enumerate([(-2,split),(split,W1+3)]):
            at=2431-5*i
            p=out(f,at,at+22,2.01)
            with save(c):
                clip(c,start+a,y-65,b-a,111)
                txt(c,PART1,start,y+76*(1-p),SIZE,DARK,WEIGHT,sm(f,at,at+13),k=SPACING)
def moving_stop(c,f):
    px,py=line_handle(f)
    k=sm(f,2412,2452)
    r=glide(f,[(2294,0),(2307,24),(2318,20.8),(2414,20.8),(2456,6.26)])
    if r>0:
        circ(c,px,py,r,blend(DARK,ORANGE,k))
        circ(c,px,py,max(0.,r-6.12)*(1-k),PAPER)
        circ(c,px,py,min(r,8.6)*(1-k),ORANGE)
        t=sm(f,2301,2326)
        if 0<t<1:circ(c,px,py,12+29*out(t,0,1,1.76),ORANGE,.71*(1-t),2.01)
def answer(c,f):
    if f<=2282:return
    station_phrase(c,f)
    moving_stop(c,f)
def station(c,f):
    c.clear(col(blend(PAPER,'FFFFFF',sm(f,2498,2520))))
    settled_train(c,f)
    station_names(c,f)
    answer(c,f)
def arrival(c,f,bg=None,fg=None):
    if f>=2255:
        station(c,f)
        return
    if bg is None:D.poster(c,f)
    else:bg(c,1.)
    if f<=2218:return
    # Foreground face of one platform post. The direction is the real direction
    # the waiting platform would move in the traveling poster.
    u=sweep(f,2218,2255,.68,.67)
    x=lerp(2105,-254,u)
    with save(c):
        clip(c,x,0,2430,1080)
        # Clear respects Skia clip boundaries on the CPU surface.
        if fg is None:station(c,f)
        else:fg(c,1.)
    with save(c,x,0):
        box(c,-115,-12,225,1111,grad(-115,0,110,0,['143250','24465D','647B80','DFB783','C47145'],[0,.28,.7,.84,1]))
        box(c,-95,0,14,1080,'365B6A')
        box(c,64,0,5,1080,'F9D29A')
        box(c,103,0,9,1080,'7C4F43')
        for y in [75,786]:
            box(c,-123,y,247,83,'173047',4)
            box(c,-122,y+5,245,69,grad(-115,0,109,0,['1D3D51','657878','E0914E']),4)
            for x0 in [-89,-48,76]:
                circ(c,x0,y+42,11,'293E48')
                circ(c,x0+1,y+38,10,'758483')
                ring(c,x0,y+40,11,300,65,'F9C17B',2.4)

def exit_words(c,f):
    p=sm(f,2534,2560)
    y=answer_y(f)
    if p<1:
        with save(c):
            clip(c,365,466,1104,124)
            tx=sm(f,2532,2557)
            txt(c,PART1,X0-184*tx,y-128*tx,SIZE,DARK,WEIGHT,(1-tx)**1.17,k=SPACING)
            txt(c,PART2,X1-122*p,y+127*p,SIZE,DARK,WEIGHT,(1-p)**1.17,k=SPACING)
def terminal(c,f):
    # An editorial rail and an arrow. The actual application artwork enters on the cut, whole.
    if f<=2533:
        circ(c,*line_handle(f),6.26,ORANGE)
        return
    q=sm(f,2533,2592)
    a,b,d,u,v=S.datum()
    top=bezier((END_X,END_Y),(END_X+102,410),(816,363),a,q)
    low=bezier((END_X,END_Y),(END_X+102,642),(816,697),d,q)
    mid=bezier((END_X,END_Y),(END_X+161,544),(920,507),b,q)
    radius=glide(f,[(2520,6.26),(2533,6.26),(2559,11.31),(2592,8.14,-.103)])
    color=blend(ORANGE,'282F5B',q)
    path(c,[top,mid,low],color,2*radius)
    if f>2542:
        r=sm(f,2542,2592)
        left=(low[0]+lerp(34.,u[0]-d[0],r),low[1])
        right=(left[0]+lerp(193.,v[0]-u[0],r)*sm(f,2542,2561),left[1])
        line(c,*left,*right,blend(ORANGE,'282F5B',r),2*radius*sm(f,2542,2552))
def editorial(c,f):
    # For the independent editorial edition, assemble the original Harbor transit badge.
    if f<=2533:
        circ(c,*line_handle(f),6.26,ORANGE)
        return
    p=sm(f,2533,2592)
    sx,sy=bezier((END_X,END_Y),(END_X+55,369),(1010,351),(960.,540.-61*1.09),p)
    r=glide(f,[(2520,6.26),(2533,6.26),(2578,40.5),(2592,35.97)])
    width=glide(f,[(2549,27),(2579,232),(2592,218)])
    if f>2549:
        with save(c):
            clip(c,816,540-118*sm(f,2549,2579),288,242*sm(f,2549,2584))
            # The sunrise is a separate moving part up to contact.
            S.crest(c,960,540,width,ink=S.HARBOR_BLUE,sun='FFFFFF',sea=S.HARBOR_SEA)
    circ(c,sx,sy,r,blend(ORANGE,S.HARBOR_SUN,p))
def ending(c,f,public=False):
    if f<S.LOCK:
        c.clear(col('FFFFFF'))
        exit_words(c,f)
        if public:editorial(c,f)
        else:terminal(c,f)
    else:S.signature(c,public)
def end_scene(c,f,public=False):
    if f<BRANCH:arrival(c,f)
    else:ending(c,f,public)

def story():
    ff=[2219,2237,2258,2300,2332,2391,2434,2468,2506,2526,2554,2567,2581,2591,2592]
    contact([(f,lambda c,f:end_scene(c,f)) for f in ff],'signoff',432,3)
if __name__=='__main__':
    if 'story' in sys.argv:story()
    if 'public' in sys.argv:
        contact([(f,lambda c,f:end_scene(c,f,True)) for f in [2526,2556,2574,2583,2592,2671]],'independent',416)
    if 'details' in sys.argv:
        for i in [0,124,2390,2592]:
            still(lambda c:O.opening(c,i) if i<2200 else end_scene(c,i,True),f'full{i}')
        still(lambda c:D.poster(c,2148),'bayposter')

