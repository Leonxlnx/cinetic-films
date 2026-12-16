"""Carry Pool through the listener's library into the two-track edit."""
from screens import *
import launch,splice,basin
from splice import energy,touch

SELECT=591
DONE=619
LIBRARY=675
MINE=731
MIX=872
TEMPO_IN=900
KEYS=928
TEMPO_OUT=956
EDIT=984
GRAB=1041
LAND=1125
SAVE_ORDER=1153
AUTO=1209
SLIP=1294
SNAP=1350

def checklists(c,f,raster=1920):
    """The same Night Swim cover remains identifiable in both the picker and the library."""
    if f<531:
        launch.pool(c,f,raster)
        box(c,0,0,1920,1080,0,smooth(509,525,f)*.36)
    elif f<618:bg(c,SURFACE)
    move=out(508,535,f,2.52)
    reveal=out(546,588,f,2.16)
    settle=out(SELECT,SELECT+15,f,2.56)
    footer=ease(592,612,f,1.94)
    dismiss=ease(620,642,f,1.8)
    y=540+1260*(1.-move)+1530*dismiss
    tilt=seq(516,601,f)
    with stage(c,195+7*(1.-move),67+79*footer,3.89+.08*reveal-.42*footer,960,y,1.06-.65*tilt,-7.2+4*tilt,-2.3+1.2*tilt):
        top=-66.
        box(c,-411,top,1118,850,SURFACE,r=12)
        centered(c,'Add to playlist',195,-28,17,WHITE,TITLE)
        label(c,'New playlist',374,-22.4,13.8,GREEN,LABEL,1,1.)
        for i in range(3):
            reveal=out(512+i*2,538+i*2,f,2.66)
            top0=(1.-reveal)*12+31+68*i
            press=scale_press(f,SELECT,.018,5,10) if i==1 else 1.
            with about(c,180,top0,press):
                saved_row(c,i,top0,1. if i==0 else settle if i==1 else 0.,reveal)
        touch(c,f,SELECT,361,99,19)
        if footer:
            y0=247.+18*(1.-footer)
            box(c,-362,167.,1000,201.,linear((0,181),(0,211),[(SURFACE,0.),(SURFACE,.7),(SURFACE,1.)],[0,.54,1.]),footer)
            with about(c,195,y0,scale_press(f,DONE,.085)):
                box(c,146,y0-20.5,98,41,WHITE,footer,20.5)
                centered(c,'Done',195,y0,14.4,INK,TITLE,footer)
            touch(c,f,DONE,195,y0,19)
def tabs(c,f):
    bg(c,INK)
    q=out(630,659,f,3.)
    t=out(675,687,f,2.76)
    with stage(c,195,32,4.52-.21*q,960,567-18*q,1.45-2.71*q,-1.+5*q,7.-4*q):
        launch.compact(c,0,f,elapsed=launch.seconds(f),checked=1.)
        launch.navigation(c,68,1.+t,scale_press(f,LIBRARY,.10))
        touch(c,f,LIBRARY,243.75,62.2,22)
def library_body(c,f,show=True):
    x=35.
    dot(c,x,0,16.75,0xff884e)
    centered(c,'S',x,0,14.8,0x43192a,550)
    label(c,'Your Library',63,7.5,22.4,WHITE,TITLE,track=-.035)
    glyph(c,'search',311,0,23,WHITE)
    glyph(c,'plus',361,0,23,WHITE)
    x=16
    for name in ['Playlists','Artists','Albums','Podcasts']:
        width=measure(name,13.14,LABEL)+28.
        box(c,x,32,width,32,PILL,r=16.)
        centered(c,name,x+width/2.,48,13.14,WHITE,LABEL)
        x+=width+7.
    y0=91
    line(c,19,y0+5,19,y0-5,WHITE,1.28)
    poly(c,[(15.7,y0-1.6),(19,y0-5),(22.3,y0-1.6)],WHITE,1.,1.28)
    line(c,26,y0+5,26,y0-5,WHITE,1.28)
    poly(c,[(22.7,y0+1.6),(26,y0+5),(29.3,y0+1.6)],WHITE,1.,1.28)
    label(c,'Recents',36,y0+4.4,12.6,WHITE,LABEL)
    for x in [358.,366.]:
        for y in [y0-6,y0+2]:box(c,x,y,5.,5.,WHITE,1.,.55,1.06)
    for i,ix in enumerate([1,0,2,4,3]):
        q=out(684+i*2,699+i*2,f,2.25)
        press=scale_press(f,MINE,.022) if not i else 1.
        with about(c,65,136,press):
            if show or i:saved_row(c,ix,136+68*i+9*(1-q),a=q,is_library=True)
            else:
                label(c,PLAYLIST,76,132.9,16.3,WHITE,BODY,q)
                label(c,'Playlist • Sol',76,150.5,13.45,GRAY,BODY,q)
    touch(c,f,MINE,104,135,22)
def library(c,f,show=True):
    bg(c,INK)
    q=out(686,725,f,2.45)
    with stage(c,195,105,3.56+.09*q,960,546+14*(1-q),-.94+.84*q,5+1.*q,2.-2.*q):
        library_body(c,f,show)
def coastal(c,q=1.,y=0.):
    box(c,-455,-730+y,1360,746,linear((0,-480+y),(0,14+y),[0x166184,0x0d354a,0x101923,INK],[0,.37,.69,1]),q)
    if q<1.:box(c,-455,14+y,1360,607,INK,q)
def title(c,f,mixed=0.,show_art=True,a=1.,y=0.):
    if show_art:
        rounded_shadow(c,71,y-365,248,248,7,.33*a,8,19)
        art(c,'swim',71,y-365,248,7,a)
    glyph(c,'back',26,y-354,20,WHITE,a)
    label(c,PLAYLIST,16,y-84,23.2,WHITE,TITLE,a,track=-.038)
    owner(c,y-57,mixed,a)
    label(c,'Private • 4m',16,y-28,13,GRAY,BODY,a)
def sleeve(c,f,magnify=True,raster=1920):
    fly=ease(732,768,f,1.86)
    tint=out(732,750,f,1.95)
    detail=out(775,785,f,2.1) if magnify else out(745,767,f,2.1)
    settled=seq(759,794,f)
    field=2.43+.06*settled
    mid=-194+3*settled
    if tint<1:library(c,f,False)
    else:bg(c)
    angle=-.2-.5*settled
    with stage(c,195,mid,field,960,511.,angle):
        if not (magnify and 747<=f<759):coastal(c,tint)
        if detail>0.:
            title(c,f,0.,False,detail)
            playlist_tools(c,0,0.,detail)
            row(c,'arena',116,0.,a=detail)
            row(c,'pool',180,0.,a=detail)
    dx=960.+(-241-mid)*field*-sin(angle*pi/180)
    dy=511.+(-241-mid)*field*cos(angle*pi/180)
    # Exact center of the compressed row in library_body one frame earlier.
    start=(385.547,662.886,178.3)
    px=lerp(start[0],dx,fly)
    py=lerp(start[1],dy,fly)
    width=lerp(start[2],248.*field,fly)
    t=sin(fly*pi)
    tx=6.*(1.-fly)
    if magnify:
        if f<747:
            p=ease(732,750,f,1.7)
            px=lerp(start[0],936.,p)
            py=lerp(start[1],592.,p)
            width=lerp(start[2],465.,p)
            t=sin(p*pi)
            tx=6.*(1.-p)
        else:
            p=ease(754,780,f,2.04)
            catch=out(747,762,f,1.8)
            width=lerp(2164.-101.*catch,248.*field,p)
            px=lerp(926.+32.*catch,dx,p)
            py=lerp(579.-18.*catch,dy,p)
            t=(1.-p)*.34
            tx=2.15*(1.-p)
    # From the actual row in the library into the artwork at the top of the playlist.
    tilting=smooth(758.,776.,f) if magnify and f>=747 else 1.
    with stage(c,124,124,width/248,px+33*t,py-67*t,(angle-3*t)*tilting,tx*tilting,-2*t*tilting):
        rounded_shadow(c,0,0,248,248,7,.33*fly*(1.-smooth(725.,1024.,width)),8,19)
        art(c,basin.texture(f,raster),0,0,248,lerp(20.,7.,fly))
def reveal_metadata(c,rec,y,f,opacity=1.):
    """Tempo and length have separate text baselines. Both key tags dock to the duration."""
    i=1 if rec=='pool' else 0
    title,artist,bpm,key,duration,tint=TRACK[rec]
    tempo=out(883+6*i,902+6*i,f,2.1)
    span=out(889+6*i,905+6*i,f,2.4)
    end=KEYS-14+14*i
    step=out(end-11,end,f,1.74)
    ex=341.
    # Keep one physical right margin throughout the move.
    label(c,f'{bpm} bpm',ex+8*(1.-tempo),y-3.,13.12,WHITE,BODY,opacity*tempo,1.)
    label(c,duration,ex+8*(1.-span),y+14.9,12.9,GRAY,BODY,opacity*span,1.)
    if step<=0:return
    ax=ex-measure(duration,12.9)-16.
    w=22.9*(.38+.62*step)
    h=13.8*step
    right=ax+11.45
    top=y+10.1-.5*h
    if step:
        box(c,right-w,top,w,h,tint,opacity*step,3.5)
        amount=smooth(.52,1.,step)
        centered(c,key,ax,y+10.2+1.6*(1.-amount),10.45,0x090909,550,opacity*amount)
    shine=smooth(end-5,end+11,f)
    if 0.<shine<1.:
        xx=lerp(ax-19,ax+19,shine)
        grad=linear((xx-6.,y+11.),(xx+6.,y+9.),[(WHITE,0.),(WHITE,.52),(WHITE,0.)])
        box(c,right-w,top,w,h,grad,opacity*.48*sin(shine*pi),3.5)
def tempo_insert(c,f,edge=False):
    """The two readouts in their exact slots. The covers recede as the tags meet their margins."""
    bg(c)
    q=out(900,928,f,1.68)
    hold=seq(928,956,f)
    v=172.-1.4*hold
    z=5.77+.22*q+.11*hold
    spec=(305.+9.*q+2*hold,v,z,960,540.,-1.6*(1.-q),-16.5*(1.-q)+2.*hold,5.1*(1.-q)) if edge else (
          325.,v,z*.947,1382.+79*q+12*hold,540.,-.92*(1.-q),-29.+6.*q+1.6*hold,2.4*(1.-q),2470.)
    with stage(c,*spec):
        for i,rec in enumerate(['arena','pool']):
            y=116.+i*112.
            row(c,rec,y,mixed=0.)
            reveal_metadata(c,rec,y,f)
        transition_row(c,172.)
def playlist_body(c,f,amount=1.,ordered=False,custom=False,active=False,rolling=0.,press=1.,incl_title=True,play_scale=1.,current=0.,space=0.):
    q=amount
    order=['pool','arena'] if ordered else ['arena','pool']
    m=1. if ordered else out(MIX+3,MIX+28,f,2.67)
    if incl_title:
        title(c,f,m,not ordered,q)
    playlist_tools(c,0,m,q,spin=rolling,play=active,click=scale_press(f,MIX,.085),shine=seq(MIX+3,MIX+41,f),turn=play_scale,
                   edit_click=scale_press(f,EDIT,.068),first=order[0])
    touch(c,f,MIX,139.6,56,20,q)
    touch(c,f,EDIT,224.6,56,20,q)
    for i,rec in enumerate(order):
        y=116+i*(64+48*m)
        y+=space*(1. if i else -1.)
        delay=4+i*8
        k=1. if ordered else out(MIX+delay,MIX+24+delay,f,2.5)
        unfolding=not ordered and MIX<=f<TEMPO_OUT
        row(c,rec,y,0. if unfolding else k,a=q,playing=current if rec=='arena' else 0.,t=f)
        if unfolding:reveal_metadata(c,rec,y,f,amount)
    if m:transition_row(c,172,m,name='Rise' if custom else 'Auto',press=press,a=q)
def apply_mix(c,f):
    bg(c)
    h=ease(781,850,f,1.99)
    result=ease(875,900,f,1.86)
    q=seq(783,991,f)
    angle=lerp(-.67,-.62,h)+.8*result
    field=lerp(2.47,4.09,h)-.44*result
    x=195.-4*h+4*result
    y=lerp(-191.,19.,h)+97*result
    with stage(c,x,y,field,960.,511+21*h,angle,-3.4*h+6.6*result,2.35*h-3.*result):
        coastal(c)
        m=out(MIX+3,MIX+28,f,2.67)
        if result<1:
            title(c,f,m,True,1.-smooth(.34,.79,result))
        playlist_body(c,f,rolling=16+out(877,931,f,1.91)*127.,incl_title=False)
def order_header(c,f,y=0.,a=1.):
    green=smooth(1087,1125,f)
    label(c,'Cancel',16,y+5.,14.1,WHITE,LABEL,a)
    centered(c,'Edit playlist',195,y,16.4,WHITE,TITLE,a)
    with about(c,359,y,scale_press(f,SAVE_ORDER,.11)):
        label(c,'Save',374,y+5.,14.2,GREEN,TITLE,a*(.34+.66*green),1.)
    touch(c,f,SAVE_ORDER,359,y,18,a)
def holder(c,f,y=0.,a=1.):
    """The selected row, its cover and the touch indicator all move together."""
    h=out(GRAB,GRAB+15,f,2.35)*(1.-seq(1111,LAND,f)**2)
    h=clamp(h)
    p=.90*ease(1062,1114,f,1.97)+.10*seq(1097,LAND,f)**2
    displacement=112.*p
    first=74+y
    second=186+y-displacement
    x=-7*sin(pi*p)*h
    d=ease(1076,1105,f,1.84)
    transition_a=1.-smooth(1052,1070,f)+out(1100,1125,f,2.17)
    lift=out(GRAB-5,GRAB+7,f,2.)*(1.-smooth(1121,1134,f))
    # The unselected item steps down behind Pool only as its old midpoint is crossed.
    with about(c,195,first+112*d,1.-.025*sin(pi*d)):
        row(c,'arena',first+112*d,1.,1.,a)
    transition_row(c,130+y,1.,1.,a=a*transition_a)
    with about(c,195,second,1.+.025*h,-.45*h):
        if h>0:
            rounded_shadow(c,x+3,second-31,384,62,7.,.42*h,6.*h,8.)
            box(c,x+3,second-31,384,62,mix(SURFACE,0x333333,h),a,7.)
            box(c,x+3,second-31,384,62,WHITE,.072*h*a,7.,.45)
        row(c,'pool',second,1.,1.,a,x=x)
        swipehint(c,366+x,second,lift*a,18.3+2.7*h)
def edit_order(c,f):
    if f<1014:apply_mix(c,f)
    else:bg(c,SURFACE)
    rise=out(985,1015,f,2.45)
    z=4.09+.14*seq(1013,1125,f)
    tilt=seq(1013,1125,f)
    y=540.+1242*(1.-rise)
    with stage(c,195,96,z,960,y,.2-1.24*tilt,5.-6.*tilt,-.45+1.*tilt):
        box(c,-260,-36-274*smooth(995,1014,f),930,848,SURFACE,r=14)
        order_header(c,f)
        holder(c,f)
def make_contact(c,f):
    """A punch-in on the tempo, key and grip as the row comes forward."""
    bg(c,SURFACE)
    q=seq(1028,1069,f)
    v=186.-112.*.90*ease(1062,1114,f,1.97)
    with stage(c,316.-13*q,v,6.96+.34*q,960,545.,-1.47+.73*q,-7.2+5.7*q,3.8-2.9*q):
        holder(c,f)
def saved(c,f):
    """Come out of the editor through its rows, without a second sheet animation."""
    p=out(SAVE_ORDER+1,1185,f,2.81)
    with save(c):
        bg(c,mix(SURFACE,INK,p))
        z=4.23-.85*p
        v=96+70*p
        yaw=-1.+6.*p
        with stage(c,195,v,z,960,540.,-1.04+.72*p,yaw,.55-1.35*p):
            y=42*p
            with save(c):
                c.translate(0,0)
                if p:coastal(c,p)
                order_header(c,f,-56*p,1.-p)
                with save(c):
                    c.clipRect(R(0,30,390,56))
                    playlist_tools(c,0,1.,p,spin=148.+9*p,first='pool')
            row(c,'pool',74+y,1.,1.-p)
            row(c,'arena',186+y,1.,1.-p)
            transition_row(c,130+y,1.,1.-p,press=scale_press(f,AUTO,.123))
            touch(c,f,AUTO,68,130+y,20)
def expand(c,f):
    q=ease(AUTO+2,1256,f,1.81)
    h=out(AUTO+6,1250,f,2.57)
    t=out(AUTO+3,1230,f,2.7)
    a=1.-t
    bg(c,mix(INK,SURFACE,t))
    with stage(c,195,-6.+6*q,3.38-1.27*q,960,540.,-.32*(1.-q),5.*(1.-q),-.8+1.45*q):
        if a:
            with save(c):
                c.clipRect(R(0,-142,390,56))
                playlist_tools(c,-172-225*q,1.,a,spin=157.,first='pool')
            transition_row(c,0.,a=a,press=scale_press(f,AUTO,.123))
            touch(c,f,AUTO,68,0,20,a)
        for i,(name,y,y2) in enumerate([('pool',-56,-206),('arena',56,224)]):
            y=lerp(y,y2,q)
            row(c,name,y,1.,extra_width=33*t,icon_opacity=a)
        if q:
            with save(c):
                c.scale(1.,q)
                mixer_wave(c,-1,dx=(0,67.5),prog=0.,rise=False,a=h,controls=False)
            wave_controls(c,-1,smooth(.74,1.,q))
def align(c,f):
    bg(c,SURFACE)
    # One bar of recorded incoming sound is moved under the grid. The final two
    # positions of the beat are snapped to the exact start of bar 4.
    push=ease(1265,1301,f,1.91)
    release=ease(1358,1408,f,1.77)
    slip=.94*ease(1297,1345,f,1.81)+.06*seq(1341,SNAP,f)**2
    x=lerp(249.5,182.,slip)
    v=lerp(0,109,push)+172*release
    u=lerp(195.,215.,push)-15*slip+16*release
    z=2.11+1.17*push+.02*release
    angle=.92*push-.42*release
    with stage(c,u,v,z,960,540.-1.*release,angle,-7.4*push-.6*release,.65-2.*push-2.65*release):
        mixer_header(c,'pool',-206.)
        mixer_wave(c,-1,dx=(0.,67.5*(1.-slip)),prog=0.,rise=False)
        mixer_header(c,'arena',224.)
        mixer_options(c,294,0.,auto=0.)
        message=out(1286,1299,f,2.3)*(1.-smooth(1344,1358,f))
        swipehint(c,x,79.+2.7*sin(slip*pi),message,22.-2.*slip)

def scene(c,f,version=0,raster=1920):
    if f<508:launch.scene(c,f,version,raster)
    elif f<618:checklists(c,f,raster)
    elif f<686:
        tabs(c,f)
        if f<642:checklists(c,f)
    elif f<733:library(c,f)
    elif f<783:sleeve(c,f,version!=1,raster)
    elif TEMPO_IN<=f<TEMPO_OUT:tempo_insert(c,f,edge=version==1)
    elif f<986:apply_mix(c,f)
    elif 1028<=f<1069 and not version:make_contact(c,f)
    elif f<1155:edit_order(c,f)
    elif f<1211:saved(c,f)
    elif f<1256:expand(c,f)
    elif f<1410:align(c,f)
    else:splice.scene(c,f,version,raster)
