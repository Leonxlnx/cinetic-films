"""Save the edit and play the finished mix. The miniature playback strip becomes Now Playing."""
from screens import *
import route,launch,splice,swell
from splice import energy,touch
SAVE=2110
LISTEN=2194
FULL=2250
RELEASE=2475
TAIL=2556
def seconds(f):
    return .05+4.*240/128.+(f-1575)/60.
def right_edge(c,f):
    """Two cuts around the common edge of the overlap preserve the final playhead."""
    bg(c,SURFACE)
    if f<2081:
        t=seq(2067,2081,f)
        with stage(c,214.,112.-4*t,3.58-.04*t,960,526.,-.96+1.*t,3.5,-1.7):
            splice.editor_body(c,f,1.)
        return
    q=seq(2081,2142,f)
    tilt=out(2081,2123,f,1.56)
    with stage(c,194.,-194.-12*tilt,3.42+.42*tilt,960,519,-.68,4.6-.81*tilt,-2.14):
        splice.editor_body(c,f,1.)
        touch(c,f,SAVE,357.,-294.,21.)

def finished(c,f,mini=True):
    bg(c)
    # The committed order and its chosen transition are now visible simultaneously.
    k=out(2111,2151,f,2.12)
    z=2.68+.13*seq(2127,2207,f)
    pan=ease(2201,2241,f,1.83)
    z=lerp(z,3.90,pan)
    u=lerp(195.,195.,pan)
    v=lerp(82.,333.,pan)
    brightness=out(2194,2208,f,2.51)
    tilt=seq(2124,2200,f)
    angle=(.66-.82*tilt)*(1.-pan)
    active=f>=LISTEN
    spin=125.+(f-2110)*.62+max(0,f-LISTEN)*1.75
    with stage(c,u,v,z,960,540.,angle,-4.3*(1.-pan),2.52*(1.-pan)):
        route.coastal(c)
        route.playlist_body(c,f,1.,True,True,active,spin,play_scale=scale_press(f,LISTEN+5,.06),current=brightness)
        touch(c,f,LISTEN,89,228,20)
        if mini:
            playback(c,f)
        launch.navigation(c,401,2.)
def playback(c,f):
    s=scale_press(f,FULL,.022,6,9)
    launch.compact(c,333,f,'arena',seconds(f),checked=1.,press=s)
    touch(c,f,FULL,104.,333,20.)
def keep(c,f):
    if f<=2110:
        right_edge(c,f)
        return
    amount=ease(2111,2143,f,1.92)
    finished(c,f)
    if amount<1.:
        box(c,0,0,1920,1080,0,.34*(1.-amount))
        with save(c):
            top=-92.+1188*amount
            c.clipRRect(sk.RRect.MakeRectXY(R(-150,top,2220,1560),26.,26.),doAntiAlias=True)
            c.translate(0,top+92)
            # drawColor respects clip
            right_edge(c,f)

def arena(c,f,raster):
    bg(c,0x06122a)
    q=seq(2306,2492,f)
    pred=smooth(2251,2306,f)
    release=smooth(RELEASE,2533,f)
    scale=1.145-.103*pred+.034*q
    x=898.+71*pred-39*q
    h=644.-51.*pred+9*q
    hz=h+28*release
    sun=(809.+14.*q,184.+8.*q+21.*release,151.+1.8*q,1.)
    swell.scenery(c,1,f,scale,x,hz,energy(f)*(1.-release),raster,glass=.26*(1.-q),disc=sun)
    y=648.+6.*q
    swell.shade(c,1.,y)
def open_player(c,f,raster=1920):
    """Carry the real selected check, sleeve, artist name and pause glyph across the crop."""
    phase=ease(FULL,2304,f,1.96)
    q=phase
    left=1.-q
    z0=3.90*scale_press(f,FULL,.022,6,9)
    z=1.97
    spread=out(FULL+3,2302,f,2.3)
    y0=540.
    y1=648.
    controls=out(2292,2311,f,2.41)
    spinner=153.+(f-2250)*1.98
    if q<1.:
        finished(c,f,mini=False)
        with save(c):
            w=lerp(374*z0,2000.,q)
            height=lerp(56.*z0,1135.,q)
            my=y0-28.*sin(q*pi)
            c.clipRRect(sk.RRect.MakeRectXY(R(960-w/2.,my-height/2.,w,height),6*z0*left,6*z0*left),doAntiAlias=True)
            if q>0:arena(c,f,raster)
            box(c,-10.,-10.,1940.,1100.,0x153871,1.-spread)
    else:arena(c,f,raster)
    # Typesetting interpolates between the small player metadata and Now Playing.
    y=lerp(y0,y1,q)+6.*seq(2306,2492,f)
    full=out(2266,2305,f,2.1)
    if left:
        u=lambda x,x1:960.+lerp((x-195)*z0,(x1-195)*z,q)
        d=lerp(40.*z0,48.*z,q)
        art(c,'arena',u(16,24),y-d*.5,d,lerp(4.*z0,4.7*z,q))
        label(c,'Arena',u(66,84),y-lerp(2.7*z0,2.4*z,q),lerp(13.86*z0,23.5*z,q),WHITE,TITLE,track=-.035)
        label(c,'KV',u(66,84),y+lerp(14*z0,17.6*z,q),lerp(12.32*z0,16.3*z,q),mix(0xcacdd0,0xeaeaea,q),BODY)
        mark(c,u(311,350),y,lerp(21*z0,29*z,q),1.)
        glyph(c,'devices',u(265,265),y,19.5*z0,0xd8d9da,1.-smooth(0.,.26,q))
        with stage(c,195,0,z0,960,540):
            a=1.-smooth(0.,.36,q)
            box(c,16,26,358,2,WHITE,.26*a,1.)
            box(c,16,26,358*seconds(f)/108.,2,WHITE,a,1.)
            touch(c,f,FULL,104,0,20,a)
        pz=lerp(19.*z0,16.7*78*z/48.,q)
        px=u(356,195)+57.*sin(q*pi)
        py=lerp(y0,y1+125.*z,q)+69.*sin(q*pi)
        if full:mixplay(c,px,py,78*z*(.72+.28*full),1.,True,spinner,full)
        pause(c,px,py,pz,WHITE,1.-full)
    with stage(c,195,0,z,960,y+(8 if not left else 48)*(1.-controls)):
        player_controls(c,'arena',seconds(f),mixed=1.,check=1.,spin=spinner,a=controls,metadata=not left,transport=not left)
def resolve(c,f,raster):
    """The actual decay in Arena is left intact under the end mark."""
    bg(c,0)
    shut=ease(2506,TAIL,f,1.8)
    if shut<1.:
        open_player(c,f,raster)
        box(c,0,0,1920,1080,0,shut)
    appear=out(2544,2578,f,2.24)
    if appear:
        logo(c,960,472.+12.*(1.-appear),452.,appear)
    type_in=out(2557,2590,f,2.24)
    if type_in:
        centered(c,'Mix on Premium',960,655.+9.*(1.-type_in),50.2,WHITE,LABEL,type_in,track=-.023)
def scene(c,f,version=0,raster=1920):
    if f<2067:splice.scene(c,f,version,raster)
    elif f<2143:keep(c,f)
    elif f<2250:finished(c,f)
    elif f<2506:open_player(c,f,raster)
    else:resolve(c,f,raster)
