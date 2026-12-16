"""Rotate an actual signed audio plot into the existing source of the plot."""
from files import *
from engrave import inset
import opening

def load_peak():
    doc=readjson(ROOT/'wave'/'record.json')
    return doc['peaks']
PEAKS=load_peak()
M=opening.KEY_BAR
N=len(PEAKS)
assert N==320
CENTER=(M+.5)/N
# A desktop rendered at 1920 units. Coordinates agree with the CSS container.
CY=553.6
PITCH=1600./N
MARK=160.+1600.*CENTER

class Ease(NamedTuple):
    pointer: float
    reach: float
    focal: float
    roll: float

EASE=Ease(5.,3.,3.5,2.9)
def frac(t):return opening.fraction(t)
def zoom(t):return 1.+7.78*rounded(391.,437.,t,.411,2.38,EASE.focal)
def rotation(t):return 90.*rounded(402.,436.,t,.463,2.46,EASE.roll)
def zoom_x(t):return lerp(160.+1600.*frac(t),X,rounded(390.,420.,t,.431,2.15,EASE.reach))
def zoom_y(t):return lerp(CY,539.,rounded(393.,423.,t,.45,2.26,EASE.reach))
def player_pose(t):
    return stage(zoom_x(t),zoom_y(t),zoom(t),roll=rotation(t),ox=160.+1600.*frac(t),oy=CY)
def hover_xy(t):
    cross=rounded(363.,396.,t,.59,2.36,EASE.pointer)
    x=lerp(1519.,MARK,cross)
    y=lerp(1127.,CY,cross)-115.*sin(cross*pi)
    return x,y
def cursor_xy(t):return player_pose(t)(*hover_xy(t))
def player_macro(c,a,t):
    p=player_pose(t)
    x,y=hover_xy(t)
    over=clamp((x-160.)/1600.)
    info=ramp(785.6,670.,y)
    player(c,a,frac(t),pl=p,hover=over if info>.001 else None,info=info,tagRise=-5.*(1.-info))
    if 363.<t<412.:
        x,y=cursor_xy(t)
        alpha=visible(t,363.,371.,395.,409.)
        vx=velocity(lambda f:cursor_xy(f)[0],t,.41)
        vy=velocity(lambda f:cursor_xy(f)[1],t,.41)
        cursor(c,x,y,66.,alpha,crest(392.,397.,406.,t),(vx,vy))

def code_slot(t,j):
    return wind(420.+abs(j)*.51,458.+abs(j)*.29,t,.403,2.68)

def reveal_line(m,left,length):
    return lerp(-185.,max(1810.,left+length+130.),wind(.34,.935,m,.46,1.96))

@lru_cache(maxsize=384)
def moving_paper(t):
    return player_pose(t),zoom(t),rotation(t)-90.,ramp(513.,546.,t)

def caption(t,j,total,mid,length,spacing):
    p,h,turn,leave=moving_paper(t)
    m=code_slot(t,j)
    left=186.+.45*abs(j)*ramp(452.,512.,t)
    centre_x,centre_y=p(160.+PITCH*(M+j+.5),mid)
    side=1. if j>0 else -1.
    target_y=537.+j*60.+side*(68.+21.*ramp(448.,517.,t))-88.*leave
    y=lerp(centre_y,target_y,m)
    x=lerp(centre_x,left+length*.5,m)
    width=lerp(total*h,length,m)
    phi=turn*(1.-m)
    front=reveal_line(m,left,length)
    # Leave one full cell plus a sliver of paper, without ever
    # snapping the rounded stroke to a glyph boundary.
    bar_front=front+spacing
    start=.0
    if m>.32:
        start=max(.0,(bar_front-x)/max(.04,cos(radians(phi)))+width*.5)
    return x,y,width,start,phi,front,left

def cap_motion(t,interval,args,phi):
    if interval<.0001:return (.0,.0)
    tangent=cos(radians(phi)),sin(radians(phi))
    def tips(f):
        x,y,length,start,angle,_,_=caption(f,*args)
        p=x*tangent[0]+y*tangent[1]
        q=cos(radians(angle-phi))
        return p+(min(start,length)-.5*length)*q,p+.5*length*q
    near,far=movement(tips,t,interval)
    return TipExposure(clamp(near,-36.,36.),clamp(far,-36.,36.))

def turn_bars(c,a,t,type_clock=None,interval=.0):
    # The slope of each bar and the exact positions of its two ends are
    # transformed before changing thickness. No card or independent rotation.
    c.world(PAPER_UI,shade=0.,grain=.002)
    size=44.
    h=zoom(t)
    turn=rotation(t)-90.
    clean=ramp(434.,464.,t)
    leave=ramp(513.,546.,t)
    # At the angle where the player is handed to the source there are still
    # 47 projected strokes in shot, including the two corners.
    for j in range(-27,28):
        if j==0:continue
        i=M+j
        upper,lower=PEAKS[i]
        raw_height=(upper+lower)*201.
        raw_mid=CY+100.5*(lower-upper)
        line_index=(7+j if j>0 else 8+j)
        text=BEFORE[line_index] if 0<=line_index<len(BEFORE) else ''
        number=str(line_index+1)
        outside=line_index<0 or line_index>=len(BEFORE)
        length=max(8.,cells(text,size))
        m=code_slot(t,j)
        spacing=14.
        if text and m>.32:
            cell=c.atlas.text(text,'mono',420,0.,83).metrics(size)[4]/len(text)
            spacing=cell+12.
        spec=j,raw_height,raw_mid,length,spacing
        x,y,width,start,phi,front,left=caption(t,*spec)
        opacity=1.-ramp(.79,.957,m)
        reveal=front if type_clock is None else reveal_line(code_slot(type_clock,j),left,length)
        tint=UI_RED if j<0 else '343330'
        ink=mix(tint,'655D54',.36*clean)
        # The playhead lays a very small contact shadow across adjacent
        # samples. At this scale its two edges have independent exposures.
        glint=1.-ramp(422.,432.,t)
        if glint>.001:
            def covered(xx):
                reach=2.**(-abs(PITCH*j+xx-3.)*.124)
                return mix(ink,'000000',.15*reach*glint)
            lit=covered(.36*PITCH)
            ink=covered(-.36*PITCH)
        else:lit=None
        offset=(1.-m)*54.
        origin=left+offset
        if text and m>.32:
            readHead=clamp((reveal-origin)/cell,0.,len(text))
            count=int(readHead)
            partial=readHead-count
            boundary=origin+count*cell
        if opacity>.005 and start<width:
            d=lerp(PITCH*.72*h,2.5,m)
            travel=cap_motion(t,interval,spec,phi)
            c.rect(start*.5,0.,width-start,d,ink,opacity,plane=flat.shift(x,y).rotate(phi),
                   r=d*.5,gradient=lit,blur=travel)
        if m>.32 and not outside:
            on=ramp(.34,.58,m)
            soft=3.5*(1.-m)
            alpha=on*(1.-.49*clean)*(1.-leave)
            shift=(velocity(lambda f:-54.*code_slot(f,j),t),0.)
            if text and count:
                paint_line(c,text,origin,y,size,ink,alpha,res=83,blur=shift,soft=soft,clip=(0.,0.,boundary,H))
            if text and partial>.001:
                paint_line(c,text,origin,y,size,ink,alpha*smooth(partial),res=83,blur=shift,soft=soft,
                           clip=(boundary,0.,boundary+cell,H))
            show_number=ramp(114.+offset,195.+offset,reveal)
            c.mono(number,126.+offset,y,size*.79,'9B938B',alpha*.78*show_number,align='right',resolution=68)
    collapsed=wind(426.,450.,t,.468,2.88)
    if collapsed<.999:
        w=lerp(496.*h,580.,collapsed)
        m=lerp(4.*h,.45,collapsed)
        sep=910.*wind(430.,454.,t,.52,2.65)
        pl=flat.shift(zoom_x(t),zoom_y(t)).rotate(turn)
        if sep<.3:
            c.rect(0.,0.,w,m,UI_PIN,1.-ramp(.61,1.,collapsed),r=m*.5,plane=pl)
        else:
            for side in (-1.,1.):
                c.rect(side*(sep+w*.25),0.,w*.5,m,UI_PIN,1.-ramp(.61,1.,collapsed),r=m*.5,plane=pl)
    if 442.<t<530.:
        lift=fall(440.,466.,t,3.8)
        out=wind(512.,530.,t,.68,2.17)
        alpha=visible(t,442.,451.,518.,530.)
        thought(c,READ,x=X+13.*(1.-lift),y=532.+10.*(1.-lift)-72.*out,
                color=INK,alpha=alpha,soft=2.7*(1.-alpha),
                shift=(0.,velocity(lambda f:-72*wind(512.,530.,f,.68,2.17),t)))

def optics(c,t,aperture=1.):
    if t<391.:return
    ang=radians(velocity(rotation,t,.346))
    slope=velocity(zoom,t,.35)/zoom(t)
    vx=velocity(zoom_x,t,.31)
    vy=velocity(zoom_y,t,.31)
    tilt=visible(t,410.,432.,454.,477.)
    dof=14.*wind(426.,476.,t,.36,2.65)
    dof+=11.*ramp(507.,548.,t)
    c.lens((.0,1.,536.,dof),(vx*aperture,vy*aperture,slope*aperture*(1.-ramp(428.,451.,t)),ang*aperture),
           (zoom_x(t),zoom_y(t),.0,410.),grain=.002)

def exposed_roll(c,a,t,span=.282,lag=.464,steps=11,attack=17):
    # The global axis stops before the last cell passes. Follow each actual
    # line, then subdivide its unequal ends in the projected print shader.
    window=lerp(.351,span,ramp(431.,439.,t))
    n=steps if t>=430. else attack
    set_at=t-window*lag
    c.shutter(lambda q,dt:turn_bars(c,a,q,set_at,dt),t,window,n=n)
    optics(c,t,.081)

class Approach(NamedTuple):
    base: float
    roll: float
    core: float
    tail: float
    taps: int

APPROACH=Approach(.193,.351,394.,86.,1)

def exposed_player(c,a,t,curve=APPROACH,brightness=1.):
    # Keep the pointer legible while it is moving in its own coordinate
    # system. Follow the actual projection into the still-mounted source.
    if curve is None or t<391.:
        player_macro(c,a,t)
        optics(c,t)
        return
    rotate=ramp(398.,416.,t)
    span=lerp(curve.base,curve.roll,rotate)
    outer=lerp(curve.core,curve.tail,rotate)
    # The following print is exposed in squared light. Approach that same
    # response here, ahead of the change in representation.
    energy=lerp(.13,brightness,ramp(403.,419.,t))
    def inside(f,dt):
        player_macro(c,a,f)
        c.lens(path=StageExposure(player_pose,f,dt,energy),
               spot=(zoom_x(f),zoom_y(f),.0,outer),grain=.002)
    # In the last part of the roll the corners can travel by over forty
    # pixels per exposure. Keep fresh image support entering those corners.
    if t<410. or curve.taps<=1:inside(t,span)
    else:c.shutter(inside,t,span,n=curve.taps)

class ReadLight(NamedTuple):
    former: float
    settle: float
    print_from: float
    ready: float
    shoulder: float

READ_LIGHT=ReadLight(.27,555.,587.,596.,5.5)

def reader(t):
    lift=rounded(551.,620.,t,.58,2.78,READ_LIGHT.shoulder)
    return stage(954.,572.-134.*lift,1.08+.105*lift,ox=920.,oy=562.)

def reading_page(t):
    return reader(t).shift(.0,-91.*wind(608.,629.,t,.51,2.43))

def baseline(t):
    # Pick up the file under the last receipt with a small amount of space
    # below the actual tool output. The code at that location is the same file.
    return reader(t)(258.+(1.14-.63)*62.,733.+(.335+1.21)*62.+19.)

def read_line(c,t):
    pl=reader(t)
    c.world('C45A40','E7916B',lamp=(986,336,1130,878),grain=.021,shade=.063)
    c.use(pl)
    chrome(c,y=85.,h=1100.,grace=.018)
    c.use(reading_page(t))
    last=1.-ramp(618.,626.,t)
    c.box(205.,269.,1496.,97.,'2B2B2B',last,r=1.4)
    c.mono('> '+ASK,242.,318.,42.,'C6C4BE',last,align='left',resolution=102)
    # Give the first file a full read, then let its line recede behind the
    # event handler. Finish printing its line count as the status resolves.
    light=READ_LIGHT
    prior=1.-light.former*wind(568.,596.,t,.52,2.46)
    tool(c,'Read','player.js',258.,515.,size=62.,alpha=prior*(1.-ramp(613.,622.,t)),active=ramp(537.,552.,t),
        child=f'Read {len(PLAYER)} lines',show=ramp(light.settle-13.,light.settle,t))
    a=wind(567.,585.,t,.354,2.7)
    if a>.001:
        tool(c,'Read','waveform.js',258.,733.+43.*(1.-a),size=62.,alpha=a*(1.-ramp(611.,619.,t)),active=ramp(579.,596.,t),
            child=f'Read {len(BEFORE)} lines',show=visible(t,light.print_from,light.ready,610.,616.))
    if t<599.:
        c.box(220.,920.,1460.,2.2,'62615D',1.-ramp(579.,598.,t))
    c.use()
    if 551.<t<629.:
        c.lens(grain=.001,path=StageExposure(reading_page,t,.232,.119))

def read_receipt(c,a,t):
    if t<546.:
        turn_bars(c,a,t)
        optics(c,t)
        c.store()
    read_line(c,t)
    if t<546.:
        def distance(f):return -630.+1270.*wind(517.,546.,f,.50,2.31)
        c.join(kind=1.,origin=(X,Y),distance=distance(t),feather=11.,angle=-90.,
               shadow=.46,lit=.16,refraction=6.7,motion=(.0,.0,velocity(distance,t,.386),.0))

def scroll_top(t):return wind(601.,648.,t,.522,2.37)
def code_camera(t):
    # Begin almost square to the monitor. Lean in until the file's line spacing
    # and the width of the open insertion point create the perspective.
    glide=wind(611.,684.,t,.425,2.38)
    level=wind(698.,782.,t,.438,2.8)
    shift=wind(784.,844.,t,.535,2.12)
    prog=glide*(1.-level)
    x=lerp(1052.,962.,glide)+83.*prog
    y=lerp(baseline(t)[1],536.,scroll_top(t))-31.*prog
    focal=1740.+290.*prog
    z=.94+.493*prog+.126*shift
    yaw=10.4*prog-3.1*level*(1.-shift)
    roll=-6.7*prog+1.81*level*(1.-shift)
    pitch=-56.5*prog+6.84*level*(1.-shift)
    ox=lerp(930.,658.,glide)+210.*level
    return x,y,z,yaw,pitch,roll,focal,ox,0.

def code_plane(t):return stage(*code_camera(t))

def slit(t):
    first=wind(675.,728.,t,.32,2.77)
    second=wind(723.,774.,t,.447,2.43)
    close=wind(808.,846.,t,.59,2.38)
    return 1.7+84.*first+272.*second-308.6*close

def source_gap(t):
    return 4.*visible(t,628.,675.,747.,789.)

def readable_in_source(t,pl,relative):
    if t>=641.:return 1.
    center,row,half,height=source_extent(t)
    if half<max(center,W-center)-18.:return .0
    margin=height-max(abs(pl(x,relative)[1]-row) for x in (94.,1778.))
    return ramp(28.,67.,margin)

def print_file(c,a,t):
    pl=code_plane(t)
    expose=wind(728.,766.,t,.43,2.66)
    leave=ramp(814.,850.,t)
    gap=slit(t)
    insert=236.+c.atlas.text(BEFORE[11],'mono',420,0.,82).metrics(46.)[4]+4.
    inset(c,a,t,pl,code_camera(t),gap,insert)
    # Place the existing handler above the cut and let the next four source
    # rows make physical room for the probable addition.
    focus=wind(623.,681.,t,.58,2.32)
    selected=-3.*(1.-focus)
    for i,line in enumerate(BEFORE):
        j=i-11
        side=-1. if j<=0 else 1.
        relative=(j-.5)*79.+side*(gap+source_gap(t))
        f=exp(-.31*(j-selected)**2)
        hot=f*visible(t,622.,662.,708.,753.)
        light=.16+.72*f+.05*sin(.033*t+j)
        soft=(1.-f)*lerp(.4,2.2,ramp(654.,722.,t))
        reveal=readable_in_source(t,pl,relative)
        if reveal<.001:continue
        projected(c,pl,line,relative,46.,236.,i+1,alpha=(.89-.51*expose)*(1.-leave)*reveal,focus=light,
                  accent=hot*.70,soft=soft,res=82)
    # Bring the caret down at the true end of the preview line.
    key=visible(t,648.,661.,681.,689.)
    if key>.001:
        draw=wind(666.,683.,t,.48,2.21)
        cy=-gap-(39.5+source_gap(t))*(1.-draw)
        c.rect(insert,cy,3.7,lerp(47.,3.,draw),'FFBA86',key,plane=pl)

def file_space(c,a,t):
    # Expose only the code plane during its fastest changes in perspective.
    # The editorial line stays in its own quiet, registered reading position.
    if c.keep is None and (641.<=t<=664. or 675.<=t<=777. or 810.<=t<846.):
        c.shutter(lambda f,dt:print_file(c,a,f),t,.353,n=3)
    else:print_file(c,a,t)
    if t<750.:
        steam=visible(t,627.,662.,707.,741.)
        dof=steam*21.
        c.lens((.118,1.,599.,dof),shift=(0.,velocity(lambda f:340.*(1.-scroll_top(f)),t,.34),0.,0.),
               spot=(1020.,528.,30.,651.),grain=.003)
    if 725.<t<848.:
        enter=fall(727.,755.,t,3.74)
        exit=rise(821.,846.,t,2.9)
        alpha=visible(t,736.,748.,828.,838.)
        thought(c,REVIEW,x=X+12.*(1.-enter),y=533.+18.*(1.-enter)+68.*exit,
                color='2C1C16',alpha=alpha,size=80.,soft=1.77*(1.-alpha),
                shift=(0.,velocity(lambda f:68.*rise(821.,846.,f,2.9),t,.45)))

def source_extent(t):
    width=wind(605.,623.,t,.445,2.36)
    depth=wind(612.,641.,t,.414,2.53)
    xx,yy=baseline(t)
    row=code_plane(t)(930.,.0)[1]
    left=lerp(xx,-224.,width)
    right=lerp(xx+5.,2144.,width)
    centre=lerp(yy,row,width)
    return (left+right)*.5,centre,(right-left)*.5,2.3+909.*depth

def into_source(c,a,t):
    if t<641.:
        read_line(c,t)
        c.store()
    file_space(c,a,t)
    if t<641.:
        width=wind(605.,623.,t,.445,2.36)
        depth=wind(612.,641.,t,.414,2.53)
        x,y,w,h=source_extent(t)
        c.join(kind=3.,origin=(x,y),distance=w,
               angle=90.,feather=1.3+8.*sin(pi*depth),shadow=.29*width,lit=.058*width,refraction=.53,
               extra=(h,min(h*.6,5.),.0,.0),motion=movement(source_extent,t,.394))

def show(c,a,t):
    if t<365.:opening.show(c,a,t)
    elif t<421.:exposed_player(c,a,t)
    elif t<=448.:exposed_roll(c,a,t)
    elif t<520.:
        turn_bars(c,a,t)
        optics(c,t)
    elif t<605.:read_receipt(c,a,t)
    else:into_source(c,a,t)

