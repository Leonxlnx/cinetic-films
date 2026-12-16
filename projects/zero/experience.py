"""The active page, its crossing of a viewport boundary, and the signature."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from stage import *
from motion import curve,STILL
from site_art import View,slider,shade,intro
from opening import final_plate
from pack import pose_for

MOBILE=View(390.,844.)
DESKTOP=View(1440.,810.)
MOBILE_W=1080.*MOBILE.w/MOBILE.h
BLOOM=1884
DESKTOP_AT=2118
PRESS=2353
CUT=2470

def live_phase(f):
    return curve(f,(1884.,.21),(1930.,.21),(1956.,.317),(1980.,.586),(2001.,.731),(2018.,.817),(2027.,.829),(2035.,.831),(2058.,.831),
                 (2122.,.831),(2136.,.797),(2160.,.482),(2182.,.271),(2193.,.253),
                 (2207.,.448),(2228.,.825),(2247.,.973),(2258.,1.))

def layout(f):
    width=curve(f,(2041.,MOBILE_W),(2057.,548.),(2072.,799.),(2085.,1431.),(2102.,1855.),(2118.,1920.))
    factor=curve(f,(2041.,1080./844.),(2071.,1.282),(2098.,1.327),(2118.,4./3.))
    growth=(width-MOBILE_W)/(1920.-MOBILE_W)
    view=View(width/factor,1080./factor,growth)
    return width,factor,view

def pointer_orbit(f):
    x=curve(f,(2262.,1369.),(2272.,1355.),(2281.,1302.),(2294.,1138.),(2312.,857.),(2325.,724.),(2337.,698.))
    y=curve(f,(2262.,388.),(2272.,409.),(2281.,445.),(2296.,553.),(2315.,688.),(2335.,721.))
    return x,y

def finished_pose(f,variant='A'):
    t=(f-BLOOM)/60.
    angle=.16+.16*min(t,(2272.-BLOOM)/60.)
    lift=.0
    if f>2272.:
        start=pointer_orbit(2272.)
        end=pointer_orbit(f)
        angle+=(start[0]-end[0])*4./1920.
        lift=min(.58,(end[1]-start[1])*2./1080.)
        angle+=max(0.,f-2335.)*.16/60.
    value=live_phase(f-3.8)
    width,_,v=layout(f)
    pose=pose_for(value,t,angle,v.w/v.h)
    pose.elev+=lift
    if f<DESKTOP_AT:
        burst=curve(f,(1930.,0.),(1955.,.17),(1984.,.739),(2003.,.976),(2030.,1.),
                    (2057.,1.),(2070.,.921),(2085.,.265),(2114.,0.))
        if variant=="B":
            burst=1.-smooth(2053.,2104.,f) if f>=1972. else .0
        # The real phone and desktop endpoints are joined by an editorial
        # overgrowth. The page itself keeps the specimen inside its bounds.
        # The editorial reflow keeps one continuous camera while the CSS
        # switches layout. Its endpoint values match the working browser.
        target=pose_for(value,t,angle,16./9.).field if f>=2030. else pose.field
        pose.field=interp(target,1.042,burst)
        pose.elev-=.087*burst
        pose.cy=interp(.442,.433,v.widening)-.008*burst
        pose.window=(width/(2.*1920.),.328*bell(2076.,12.,f),f*.281,.00091*bell(2078.,16.,f))
    return pose

def activity(t):
    hover=(smooth(1908.,1929.,t)*(1.-smooth(2025.,2038.,t))+
           smooth(2103.,2124.,t)*(1.-smooth(2254.,2262.,t)))
    tap=(smooth(1927.,1931.,t)*(1.-smooth(2018.,2026.,t))+
         smooth(2119.,2124.,t)*(1.-smooth(2254.,2263.,t)))
    return hover,tap

def cursor_at(k,t):
    y=live_phase(t)
    if 1895<=k<2038 or 2098<=k<2265:
        w,factor,v=layout(t)
        x=960.-.5*w+factor*v.dot(y)
        y=factor*v.base
        if k<2098:
            x+=curve(t,(1895.,115.),(1912.,32.),(1928.,.7),(2019.,1.),(2038.,47.))
            y+=curve(t,(1895.,35.),(1928.,-.6),(1960.,1.4),(2018.,1.),(2038.,18.))
            opacity=smooth(1895.,1912.,t)*(1.-smooth(2022.,2038.,t))
            hand=1918<=k<2029
        else:
            x+=curve(t,(2098.,89.),(2122.,0.),(2190.,-.5),(2256.,.3),(2266.,6.))
            y+=curve(t,(2098.,-13.),(2122.,1.),(2183.,-2.),(2252.,1.5),(2265.,4.))
            opacity=smooth(2098.,2117.,t)*(1.-smooth(2255.,2265.,t))
            hand=2113<=k<2260
        return x,y,1.85,'hand' if hand else 'arrow',opacity,activity(t)[1]
    if 2265<=k<2347:
        x,y=pointer_orbit(t)
        opacity=smooth(2265.,2273.,t)*(1.-smooth(2334.,2346.,t))
        down=smooth(2271.,2278.,t)*(1.-smooth(2328.,2338.,t))
        return x,y,1.68,'hand',opacity,down

def page(stage):
    f=stage.f;c=stage.c;k=stage.frame
    path=lambda t:finished_pose(t,stage.variant)
    p=path(f)
    p.dusk=1.-.78*bell(2018.,60.,f)
    stage.specimen(p,path=path)
    def draw_title(t):
        width,factor,v=layout(t)
        with move(c,960.-width*.5,0.,factor):intro(c,v,True)
    def draw_rail(t):
        width,factor,v=layout(t)
        with move(c,960.-width*.5,0.,factor):
            hot,press=activity(t)
            slider(c,v,live_phase(t),hot,press,value=live_phase(k))
    if 2041<=k<2118:stage.layer(rect(0.,13.,1920.,154.),draw_title,12 if 2064<=k<2102 else 6,.812)
    else:draw_title(f)
    if k<2265:stage.layer(rect(554.,833.,812.,210.),draw_rail,7 if 2064<=k<2102 else 4)
    else:draw_rail(f)
    stage.cursor(lambda t:cursor_at(k,t))

def collected_pose(f):
    p=finished_pose(2353.)
    p.time+=(f-2353.)/60.
    p.paper=1.
    fold=curve(f,(2353.,0.),(2371.,.036),(2393.,.279),(2417.,.654),(2449.,.951),(2470.,1.))
    p.exhibit=(3.,fold,-.054*smooth(2418.,2470.,f),math.pi*.25)
    p.ink=(0.,0.,1.-smooth(2401.,2463.,f),0.)
    p.aperture=1.34+.42*(1.-fold)
    p.cx=interp(.5,.534375,smooth(2391.,2469.,f))
    p.cy=interp(.433,.5,smooth(2353.,2405.,f))
    p.field=curve(f,(2353.,p.field),(2378.,1.354),(2417.,1.194),(2447.,.918),(2470.,.718,-.0031))
    return p

def extract(stage):
    f=stage.f;c=stage.c
    p=collected_pose(f)
    if stage.variant=="B":
        p.exhibit=(0.,0.,0.,0.)
        p.yaw+=smooth(2353.,2470.,f)*1.424
    stage.specimen(p,path=collected_pose if stage.variant!='B' else None)

def closeup_pose(f):
    gap=curve(f,(2470.,-.052,.00028),(2494.,-.026),(2516.,.0),(2526.,.019),(2533.,.034),(2546.,.163),
              (2557.,.42),(2571.,1.127),(2587.,2.032,.034))
    texture=curve(f,(2470.,-.573,.0058),(2504.,-.295),(2548.,.216),(2587.,.462))
    tilt=curve(f,(2470.,.749,.00061),(2535.,math.pi/4.),(2587.,math.pi/4.))
    light=curve(f,(2470.,-.228),(2522.,.112),(2574.,-.228))
    return mount(True,tilt,texture,gap,time=(f-2403.)/60.,cx=.534375,cy=.5,
                 focal=curve(f,(2470.,.288),(2520.,.124),(2587.,.03)),aperture=6.4,sun=light)

def signature(stage):
    f=stage.f;c=stage.c
    # The unmodified symbol sits underneath the two blades. The line of
    # sight between them coincides with the 45 degree stroke of the zero.
    p=closeup_pose(f)
    if 2505<=stage.frame<2558:
        final_plate(c)
        stage.specimen(p,path=closeup_pose)
    else:
        p.matte=0.
        if stage.frame<STILL:stage.specimen(p,path=closeup_pose)
        if stage.frame>=2558:final_plate(c)

def edition(stage):
    if stage.frame<PRESS:return page(stage)
    if stage.frame<CUT:return extract(stage)
    return signature(stage)
