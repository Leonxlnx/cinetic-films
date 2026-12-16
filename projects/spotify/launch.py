"""Find a track, start playback and keep it. The soundtrack and miniature player share the same recording."""
from screens import *
import swell
from splice import energy,touch

LOOKUP=28
TYPE_K=42
TYPE_V=56
SONGS=84
PLAY=225
OPEN=253
PLUS=422
CHANGE=506

def seconds(f):
    # At full-screen playback we cut to the same part of Pool heard in the score.
    return .05+(54*240+f*128/60)/129

def navigation(c,y,selected=1.,libpress=1.):
    for i,(icon,title) in enumerate([('home','Home'),('search','Search'),('library','Your Library'),('plus','Create')]):
        x=48.75+i*97.5
        lit=clamp(1.-abs(selected-i))
        with about(c,x,y,libpress if i==2 else 1):
            glyph(c,icon,x,y-5.8,24,mix(0xababab,WHITE,lit))
            centered(c,title,x,y+14.9,10.05,mix(0xababab,WHITE,lit),BODY)
def compact(c,y,f,record='pool',elapsed=None,shown=True,playing=True,checked=0.,press=1.,a=1.):
    if elapsed is None:elapsed=(f-PLAY)/60.
    title,artist,_,_,clock,_=TRACK[record]
    total=sum(int(t)*v for t,v in zip(clock.split(':'),(60,1)))
    background=0x164653 if record=='pool' else 0x153871
    with about(c,195,y,press):
        box(c,8,y-28,374,56,background,a,6.)
        if shown:art(c,record,16,y-20,40,4.,a)
        label(c,title,66,y-2.7,13.86,WHITE,LABEL,a)
        label(c,artist,66,y+14.,12.32,0xcacdd0,BODY,a)
        glyph(c,'devices',265,y,19.5,0xd8d9da,a)
        mark(c,311,y,21,checked,a)
        if playing:pause(c,356,y,19,WHITE,a)
        else:triangle(c,356,y,18,WHITE,a)
        box(c,16,y+26,358,2,WHITE,.26*a,1.)
        w=358*clamp(elapsed/total)
        if w>0:box(c,16,y+26,max(.8,w),2,WHITE,a,1.)

def enter(c,f):
    """Open the app and then the search field."""
    if f<20:
        bg(c,0)
        logo(c,960,540,184.,icon=True)
        return
    bg(c)
    focus=out(LOOKUP,40,f,3.)
    t=ease(37,76,f,2.1)
    h=ease(58,111,f,1.94)
    w=lerp(358.,296.,focus)
    # First the active field, then songs are returned from the same left margin.
    u=lerp(192.,170.,t)+25*h
    v=lerp(-17.,23.,t)+86*h
    z=lerp(4.44,4.14,t)-1.04*h
    z*=1.+.006*(f-72.)/60.
    with stage(c,u,v,z,960,528-12*h,-1.7*h,3+5*h,1+h):
        if focus<1.:
            label(c,'Search',16,-48-38*focus,22.4,WHITE,TITLE,1.-focus,track=-.035)
        query='KV' if f>=TYPE_V else 'K' if f>=TYPE_K else ''
        search_box(c,query,y=0,w=w,focused=focus,cursor=1.)
        if not query and focus:
            line(c,51,-8.7,51,8.7,GREEN,1.5,focus)
        touch(c,f,LOOKUP,97,0,20)
        tabs=out(57,78,f,2.62)
        if tabs:
            q=out(SONGS,SONGS+16,f,2.7)
            y=52+9*(1.-tabs)
            # The Songs label rides its own shrinking row instead of being redrawn twice.
            if q<1.:
                alpha=(1.-q)*tabs
                x=141.
                for txt,width in [('Artists',69),('Albums',75),('Playlists',80)]:
                    box(c,x,y-16,width,32,PILL,alpha,16.)
                    centered(c,txt,x+width/2.,y,13.55,WHITE,LABEL,alpha)
                    x+=width+7.
            width=lerp(45.,31.4,q)
            box(c,16,y-16,width,32,mix(GREEN,PILL,q),tabs,16.)
            centered(c,'All',16+width*.5,y,13.55,0,LABEL,tabs*(1.-smooth(0,.52,q)))
            glyph(c,'x',16+width*.5,y,16,WHITE,tabs*smooth(.5,1.,q))
            left=lerp(68.,54.,q)
            width=66.-q
            with about(c,left+width*.5,y,scale_press(f,84,.058)):
                box(c,left,y-16,width,32,mix(PILL,GREEN,q),tabs,16.)
                centered(c,'Songs',left+width*.5,y,13.55,0x050505 if q>.35 else WHITE,LABEL,tabs)
            touch(c,f,SONGS,98,y,19)
        if f>=88:results(c,f)
def results(c,f,extra=0.):
    for i,n in enumerate(['pool','jam','breath']):
        q=out(91+i*6,117+i*6,f,2.48)
        if not q:continue
        y=113+66*i+(1.-q)*15
        playing=out(PLAY,PLAY+12,f,2.48) if not i else 0.
        press=scale_press(f,PLAY,.038,7,10) if not i else 1.
        with about(c,75.,y,press):
            row(c,n,y,mixed=0.,a=q*(1.-extra*.87),mode='songs',playing=playing,t=f)
    touch(c,f,PLAY,78,111,22)
def choose(c,f):
    bg(c)
    t=seq(111,PLAY,f)
    # Lift the search field smoothly out of the picture as focus passes to the results.
    h=ease(146,198,f,2.18)
    z=3.10-.09*t+1.03*h
    with stage(c,195.-3*t,109.+2*t+42*h,z,960,516+16*t,-1.7+1.35*t,8.-6.*t,2.-1.*t):
        search_box(c,'KV',cursor=1.-smooth(122,126,f))
        songs_filter(c,52)
        results(c,f)
def play(c,f):
    bg(c)
    # In the view of a short list the player enters directly underneath the results.
    t=ease(225,243,f,1.73)
    hide=1.-smooth(251,268,f)
    pressed=scale_press(f,253,.026,5,8)
    q=out(225,242,f,2.33)
    u=lerp(192,195,t)
    v=lerp(153,327,t)
    z=lerp(4.04,4.37,t)
    w=seq(243,272,f)
    with stage(c,u,v,z,960,532+23*t,-.35+1.85*t,2.-6.*t,1.-6.4*t):
        search_box(c,'KV',cursor=0.)
        songs_filter(c,52)
        results(c,f,smooth(226,247,f)*.36)
        if q:
            compact(c,321+69*(1.-q),f,shown=f<254,press=pressed,a=q)
            navigation(c,389)
            touch(c,f,OPEN,96,321,19)
def open_art(c,f):
    """Carry the one playing thumbnail into the moving Canvas. No floating device or extra stack."""
    transition=ease(253,281,f,2.15)
    p=smooth(253,279,f)
    if f<281:play(c,f)
    else:bg(c)
    box(c,-80,-80,2080,1260,linear((400,47),(1100,1132),[0x00485a,0x082b35,0x0b161b]),p)
    # Projected center and span of the pressed 40-point sleeve at frame 253.
    start=(297.485,511.998)
    through=seq(281,294,f)
    width=lerp(169.1,872.,transition)+178.*through**1.62
    x=lerp(start[0],960.,transition)+57*sin(pi*transition)
    y=lerp(start[1],529.,transition)-97*sin(pi*transition)+11.*through
    z=width/1000.
    with stage(c,500,500,z,x,y,1.5-3.1*sin(pi*transition)-1.5*through,lerp(-4.,4.,transition)*(1.-through),-5.4*(1.-transition)):
        rounded_shadow(c,0,0,1000,1000,18,.4*p,10,57)
        art(c,'pool',0,0,1000,lerp(100,19,transition))
        if f>=283:
            # Reflection detail is picked up by the correspondingly placed motion canvas.
            bridge=out(283,307,f,2.7)
            haze(c,665,372,206,0xffffbf,bridge*.17,113)

def art_to_pool(c,f,raster):
    if f<294:open_art(c,f);return
    # Match the custom sleeve, repeating the horizon, then reveal both sides of the world.
    bg(c,0x0a202b)
    q=ease(294,339,f,1.92)
    x=lerp(960,930,q)
    z=lerp(1.05,1.191,q)
    h=lerp(606.15,579,q)
    swell.scenery(c,0,f,z,x,h,energy(f),raster=raster,railx=275.*q)
    if q<1.:
        w=lerp(1050,2022,q);e=(1920.-w)*.5
        dark=linear((400,47),(1100,1132),[0x00485a,0x082b35,0x0b161b])
        if e>0:
            box(c,-2,0,e+2,1080,dark)
            box(c,1920-e,0,e+2,1080,dark)
        if f<311:
            h0=lerp(1050,1082,smooth(294,311,f))
            t=(1080-h0)*.5
            box(c,0,-1,1920,t+1,dark)
            box(c,0,1080-t,1920,t+1,dark)
    ctrls=out(309,353,f,2.9)
    swell.shade(c,ctrls,648)
    with stage(c,195,0,1.97,960,648+143*(1.-ctrls)):
        player_controls(c,'pool',seconds(f),a=ctrls)
def toast(c,y,shown):
    if shown<=0:return
    y+=27*(1.-shown)
    rounded_shadow(c,12.5,y-23.,365,46.,4.,.23*shown,3.8,6.)
    box(c,12.5,y-23.,365,46.,WHITE,shown,4.2)
    label(c,'Added to Liked Songs.',28.,y+4.4,13.4,0x151515,BODY,shown)
    label(c,'Change',362.,y+4.4,13.55,0x0a0a0a,TITLE,shown,1.)
def pool(c,f,raster=1920):
    bg(c,0x07121c)
    q=seq(339,527,f)
    x=930+42*q
    scale=1.191-.052*q
    h=579.-125*ease(362,407,f,2.04)-14.*ease(428,465,f,1.87)
    # Direct the eye to the enabled control, then leave room for the confirmation.
    focus=ease(362,407,f,2.04)
    result=ease(428,465,f,1.87)
    tap=scale_press(f,PLUS,.154,5,11)*scale_press(f,CHANGE,.094,5,10)
    lift=out(PLUS,PLUS+19,f,2.48)
    swab=out(442,461,f,2.76)*(1.-smooth(494,505,f))
    s=1.+.59*focus-.36*result
    y=648-115.*focus-26*result
    center=lerp(960,859,focus)+101*result
    # The scene also pushes in, with the control row in front of the light field.
    scenez=max(1.191-.052*q,1.181+.04*focus)
    x-=47*focus*(1-result)
    swell.scenery(c,0,f,scenez,x,h,energy(f),raster,railx=275.+97*focus)
    swell.shade(c,1.,y)
    haze(c,590.,y,352,0x010523,.34*focus,118)
    with stage(c,195,0,1.97*s,center,y,-.6*focus*(1-result),-7*focus*(1-result),1.):
        player_controls(c,'pool',seconds(f),check=lift,pulse=tap)
        touch(c,f,PLUS,350,0,18)
        touch(c,f,CHANGE,350,0,18)
        toast(c,190,swab)

def scene(c,f,version=0,raster=1920):
    if f<111:enter(c,f)
    elif f<225:choose(c,f)
    elif f<254:play(c,f)
    elif f<339:art_to_pool(c,f,raster)
    else:pool(c,f,raster)
