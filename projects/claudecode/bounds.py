"""Two fixed edges, a movable pointer and the three real Node checks."""
from approval import *
import approval
import contours
RUN=1394
ORIGIN=(204.,276.)
CASE=('Stops at the start','Seeks halfway','Stops at the end')
CASE_TIMES=(1472,1543,1604)
START=1398

def bash_pose(t):
    # Mirror the line-height, dash lengths and x positions of the official dark
    # mode permission prompt. The command and its summary are original.
    slide=wind(1321.,1397.,t,.57,2.18)
    z=1.55+.308*slide
    return stage(954.,530.,z,ox=657.,oy=ORIGIN[1]+166.+79.*slide)
def bash_surface(c,t,x,y):
    """Unprojected surface. Keep these coordinates in source pixels."""
    field(c,x,y,1512.,528.)
    enter=wind(1313.,1337.,t,.38,2.37)
    head=ramp(1324.,1332.,t)
    ask=ramp(1320.,1331.,t)
    row=ramp(1324.,1335.,t)
    c.mono('Bash command',x+54.,y+64.,TEXT,LAV,head,align='baseline',weight=555,resolution=97)
    c.mono('Run the waveform tests',x+54.,y+102.,TEXT,QUIET,head,align='baseline',resolution=91)
    dash(c,x+38.,y+130.,alpha=enter)
    c.mono('npm test',x+54.+68.*(1.-enter),y+178.+7.*(1.-enter),TEXT,PALE,align='baseline',resolution=118,
           blur=(velocity(lambda f:-68.*wind(1313.,1337.,f,.38,2.37),t,.42),.0))
    dash(c,x+38.,y+206.,alpha=enter)
    c.mono('Do you want to proceed?',x+54.,y+254.,TEXT,PALE,ask,align='baseline',resolution=107)
    tap=crest(1387.,RUN,1402.,t)
    option(c,x+54.,y+292.,1,'Yes',True,alpha=ask,tap=tap,tint=mix(LAV,'EEF0FF',tap))
    option(c,x+54.,y+330.,2,'Yes, and don’t ask again for:',alpha=row,extra=' npm test *',extra_color=PALE)
    option(c,x+54.,y+368.,3,'Yes, and switch to auto mode',alpha=row)
    option(c,x+54.,y+406.,4,'No',alpha=row)
    c.mono('Tab to amend · Esc to cancel',x+54.,y+482.,TEXT,QUIET,row,align='baseline',resolution=83)
def bash(c,t):
    c.world(CLI_BG,shade=.0,grain=.0)
    c.use(bash_pose(t))
    bash_surface(c,t,*ORIGIN)
    c.use()
    view=StageExposure(bash_pose,t,.237,.119) if 1321.<t<1397. else None
    c.lens((.0,1.,455.,8.5),grain=.0015,path=view)
def command_window(t):
    old=approval.updated_pose(t)
    new=bash_pose(t)
    op=wind(1313.,1337.,t,.426,2.49)
    x,y=(lerp(u,v,op) for u,v in zip(old(207.,878.5),new(*ORIGIN)))
    w=lerp(1506.*old.a[0],1512.*new.a[0],op)
    h=lerp(163.*old.b[1],528.*new.b[1],op)
    return x+w*.5,y+h*.5,w*.5,h*.5

def submit(c,a,t):
    if t<=1313.:
        approval.updated(c,t)
        return
    if t<1339.:
        approval.updated(c,t)
        c.rect(X,Y,W+2,H+2,CLI_BG,ramp(1314.,1335.,t))
        c.store()
    bash(c,t)
    if t<1339.:
        # Expand the exact contour of the submitted prompt. The command appears
        # in place before the explanation and the permission rows are in view.
        old=approval.updated_pose(t)
        new=bash_pose(t)
        op=wind(1313.,1337.,t,.426,2.49)
        x,y,w,h=command_window(t)
        r=lerp(19.*old.a[0],20.*new.a[0],op)
        trail=movement(command_window,t,.397)
        c.join(kind=3.,origin=(x,y),distance=w,angle=.0,feather=1.2+4.*sin(pi*op),
               shadow=.0,lit=.0,refraction=.0,extra=(h,r,0.,0.),motion=trail)
        c.box(x-w,y-h,w*2.,h*2.,mix(CORAL,BORDER,op),(1.-op)*(1.-ramp(.5,11.,abs(trail[1]))),
              r=r,outline=2.7,blur=trail[:2])

def candidate(t):
    a=wind(1443.,1483.,t,.57,2.32)
    b=wind(1507.,1543.,t,.435,2.47)
    c=wind(1563.,1613.,t,.670,2.20)
    return .25-.3*a+.55*b+.55*c
def event_position(t):
    v=candidate(t)
    x=160.+1600.*v
    y=438.+33.*sin(4.5*v)+14.*sin(9.2*v)
    return x,y
def overshoot(t):
    x=candidate(t)
    return max(0.,-x,x-1.)/.05
def test_grip(t):
    return visible(t,1437.,1443.,1619.,1626.)
def test_cursor(t):
    x,y=event_position(t)
    arrive=1.-fall(1417.,1443.,t)
    depart=wind(1621.,1644.,t,.61,2.31)
    return x+72.*arrive-65.*depart,y+232.*arrive+39.*depart

def receipt(t):
    scroll=wind(1630.,1698.,t,.41,2.76)
    return stage(958.,548.,1.148,ox=565.,oy=387.+207.*scroll)

def push(t,i):
    when=CASE_TIMES[i]
    return wind(when-1.,when+13.,t,.43,2.43)

def row_placement(t,i):
    later=sum(push(t,j) for j in range(i+1,3))
    y=879.-69.*later+(1.-push(t,i))*(69. if i else 35.)
    pl=receipt(t)
    move=wind(1629.+i*1.24,1663.+i*1.32,t,.452,2.495)
    final_x,final_y=pl(276.,260.+59.*i)
    tick_x=pl(231.,260.+59.*i)[0]
    return (lerp(266.,final_x,move),lerp(y,final_y,move),lerp(207.,tick_x,move),move,later)

def case_lines(c,t):
    for i,(name,arrival) in enumerate(zip(CASE,CASE_TIMES)):
        a=ramp(arrival-.5,arrival+8.,t)
        if a<.002:continue
        x,y,icon_x,move,later=row_placement(t,i)
        alpha=a*(1.-min(1.,later)*.24)
        vx=velocity(lambda f:row_placement(f,i)[0],t,.31)
        vy=velocity(lambda f:row_placement(f,i)[1],t,.31)
        c.icon('tick',icon_x,y,lerp(49.,40.*1.148,move),CLI_DONE,lerp(alpha,.94,move),blur=(vx,vy))
        c.mono(name,x,y,lerp(54.,45.*1.148,move),mix('EDECE6','CECFC8',move),
               lerp(alpha,.97,move),align='left',resolution=105,blur=(vx,vy))

def heading_at(t):
    merge=wind(1625.,1661.,t,.471,2.53)
    px,py=receipt(t)(166.,180.)
    return lerp(174.,px,merge),lerp(139.,py,merge),lerp(49.,47.*1.148,merge)

def collapse(t):
    fold=wind(1624.,1656.,t,.416,2.48)
    last_x,last_y=heading_at(t)[:2]
    cx=lerp(X,last_x+510.,fold)
    cy=lerp(446.,last_y+81.,fold)
    return fold,cx,cy,lerp(1600.,956.,fold),lerp(436.,6.,fold)

def enter_dash(t):
    pl=bash_pose(START-1.)
    x,y=pl(ORIGIN[0]+38.,ORIGIN[1]+206.+1.95*.5)
    return (x-160.,18.*pl.a[0],12.*pl.a[0],1.95*pl.a[0]),(wind(1398.,1428.,t,.427,2.48),y-460.064)

def pass_message(c,t):
    pl=receipt(t)
    c.use(pl)
    brightness=wind(1649.,1674.,t,.34,2.97)
    status(c,204.,594.,64.,brightness,brightness)
    c.mono('3 tests passed.',284.,594.,66.,CLI_COMMAND,brightness,align='left',resolution=121)
    if t<1728.:
        prompt(c,'',0,y=818.,x=157.,width=1578.,height=121.,size=45.,alpha=.48*ramp(1651.,1676.,t))
    c.use()

def stationary(c,t):
    x,y,size=heading_at(t)
    tool(c,'Bash','npm test',x,y,size=size,active=ramp(1611.,1634.,t))
    case_lines(c,t)
    if t>=1648.:pass_message(c,t)
    if t>=1653.:c.lens((.0,1.,573.,5.3*ramp(1653.,1670.,t)),grain=.001)

def probe_underlay(c,a,t,interval=.34,legacy=False):
    p=clamp(candidate(t))
    fold,cx,centre,width,h=collapse(t)
    x=cx+width*(p-.5)
    impact=crest(1465.,1472.,1488.,t)+crest(1598.,1604.,1622.,t)
    centre_stop=crest(1537.,1543.,1558.,t)
    stay=1.-ramp(1640.,1656.,t)
    deposit=wind(1622.,1662.,t,.45,2.53)
    c.world(mix('181817',CLI_BG,deposit),mix('352925',CLI_BG,deposit),
            lamp=(x,454.,670.,470.),grain=.011-.009*deposit,shade=.061*(1.-deposit))
    on=wind(1401.,1449.,t,.425,2.47)
    register=visible(t,1404.,1429.,1622.,1641.)
    for sign in (-1.,1.):
        edge=cx+.5*width*sign
        near=1.-ramp(0.,133.,abs(edge-x))
        c.rect(edge,centre,2.4+near*2.9,h+52.*(1.-fold),mix('6A605F','FF9162',near),register*.9)
        if near>.001:
            c.rect(edge,centre,31.,h+29.,'EE784A',register*near*(.11+.18*impact),soft=28.)
            c.rect(edge,centre,8.,h+6.,'FFF0B4',register*near*impact*.22,soft=8.)
    grow=2810.*on
    ticks=(0.,0.,0.,0.)
    lineup=(1.,0.)
    if t<1436.:ticks,lineup=enter_dash(t)
    if legacy:
        trail=(velocity(lambda f:collapse(f)[1],t,.29),velocity(lambda f:collapse(f)[2],t,.29))
    else:trail=(.0,.0)
    advance=width*velocity(lambda f:clamp(candidate(f)),t,interval)
    a.ui(p,x=cx,y=centre,width=width,height=h,amplitude=158.*(1.-fold),ruler=register,line=register,
         done='EE8054',ahead='756C65',scale='82756D',pin='F5E5D2',
         drag=test_grip(t),strike=.073+.17*impact+.126*centre_stop,polish=.412,
         grow=(grow,412.,.14,0.),pen=4.8,alpha=stay,flag=14.*(1.-fold),trail=trail,ticks=ticks,lineup=lineup,
         pin_motion=(advance,0.,0.,0.))

def probes(c,a,t,study=None):
    if study is not None:
        window,n=study
    elif 1400.<=t<=1442.:
        window,n=.282,9
    elif 1625.<=t<=1655.:
        window,n=.301,9
    else:
        window,n=.34,1
    if n==1:probe_underlay(c,a,t,window,legacy=study is not None)
    else:c.shutter(lambda q,dt:probe_underlay(c,a,q,dt),t,window,n=n)
    # Keep the clock and its checked assertions on the exact sample. Only the
    # cells below them are changing pitch, amplitude and signed position.
    p=clamp(candidate(t))
    pushed=overshoot(t)
    centre_stop=crest(1537.,1543.,1558.,t)
    register=visible(t,1404.,1429.,1622.,1641.)
    clock(c,p*BEAT*LENGTH,1754.,137.,42.,mix('D8D5CC',CLI_DONE,max(pushed,centre_stop*.73)),alpha=register)
    if 1417.<t<1638.:
        px,py=test_cursor(t)
        fade=visible(t,1418.,1443.,1624.,1638.)
        vx=velocity(lambda f:test_cursor(f)[0],t,.31)
        vy=velocity(lambda f:test_cursor(f)[1],t,.31)
        cursor(c,px,py,72.,fade,press=test_grip(t),blur=(vx,vy))
    stationary(c,t)
    if t<1448.:
        d=1.-ramp(1412.,1448.,t)
        c.lens((0.,1.,151.+307.*(1.-ramp(1398.,1413.,t)),d*7.6),grain=.002)

def start_tests(c,a,t):
    # Direct cut on the actual dash rule, whose segments separate into the
    # signed plot. It is the same command in the tool receipt above the plot.
    probes(c,a,t)

def passed(c,a,t):
    # Shift from the test diagram back into the real transcript. The output
    # names printed here come directly from the test receipt above.
    c.world(CLI_BG,shade=.0,grain=.002)
    stationary(c,t)
def result(c,a,t):
    if t<1663.:probes(c,a,t)
    else:passed(c,a,t)

def play_ridge(t):
    crest_in=wind(1696.,1751.,t,.364,2.83)
    drop=wind(1790.,1854.,t,.58,2.91)
    return dict(y=1216.-232.*crest_in+690.*drop,width=1620.,height=392.,gap=0.,fade=.01,
                depth=376.,pitch=-13.,yaw=-13.+2.7*crest_in,fan=0.,
                drift=-.059,tint=.44,count=10,offset=.543+.00063*(t-1700.),reach=.59,
                blur=.107,soften=.41,edge=2.7,dark='882D21',mid='DF5938',
                hot='FB8057',lip='FFE2C1',fiber=.16,highlight=1940.-1250.*crest_in,spread=379.)

def on_play(t):
    p=wind(1830.,1853.,t,.47,2.77)
    return lerp(1196.,X,p),lerp(1135.,881.6,p)-58.*sin(pi*p)

def play_line(c,a,t):
    drop=wind(1790.,1854.,t,.58,2.91)
    title=visible(t,1723.,1741.,1824.,1835.)
    level=wind(1824.,1860.,t,.35,2.61)
    c.world(mix('F0EDE6',PAPER_UI,level),mix('FFFEF9',PAPER_UI,level),
            lamp=(1050.,415.,1380.,965.),grain=lerp(.008,.002,level),shade=.009*(1.-level))
    if title>.003:
        thought(c,PLAY,x=953.+7.*fall(1724.,1750.,t),y=504.+17.*drop,
                color=UI_BLACK,alpha=title,size=76.8,soft=1.4*(1.-title))
    if t<1852.:
        contours.expose(a,play_ridge,t,stock=.72,pigment=.23,shutter=.357)
    if t>1820.:
        head=ramp(1820.,1838.,t)
        keys=ramp(1828.,1841.,t)
        bars=wind(1829.,1856.,t,.37,2.60)
        p=position_at(frame(64))
        tap=crest(1855.,1861.,1872.,t)
        player(c,a,p,head=head,buttons=keys,panel=False,pause=ramp(1858.,1866.,t),
               transport_press=tap,transport_hover=ramp(1843.,1849.,t),
               headerY=-44.*(1.-head),footerY=93.*(1.-keys),
               options={'grow':(2220.*bars,min(536.,86.+1420.*bars),.11,0.),
                        'line':ramp(1827.,1835.,t),'ruler':ramp(1832.,1849.,t)})
        if t>=1830.:
            cursor(c,*on_play(t),size=65.,alpha=level,press=tap,
                   blur=(velocity(lambda f:on_play(f)[0],t),
                         velocity(lambda f:on_play(f)[1],t)))

def transition(c,a,t):
    if t<1739.:
        passed(c,a,t)
        c.store()
    play_line(c,a,t)
    if t<1739.:
        def travel(f):return -695.+1425.*wind(1704.,1739.,f,.477,2.31)
        c.join(kind=1.,origin=(X,Y),distance=travel(t),angle=-90.,
               feather=11.,shadow=.36,lit=.12,refraction=5.1,motion=(.0,.0,velocity(travel,t,.391),.0))

def show(c,a,t):
    if t<1308.:approval.show(c,a,t)
    elif t<START:submit(c,a,t)
    elif t<1625.:start_tests(c,a,t)
    elif t<1705.:result(c,a,t)
    else:transition(c,a,t)

