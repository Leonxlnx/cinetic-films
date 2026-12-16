"""A direct result on a narrow touch surface. The two touches operate the same
state toggler that runs in the companion example, independent of the app shell.
"""
from path import *
T1,T2=1937.,2211.
INSET,EXPANDED=1846.,1997.
PORTRAIT=724.
TOUCH_LOOK=3
def contact_position(hit):
    if not TOUCH_LOOK:return (.369,.196)if hit==T1 else(.344,.218)
    if TOUCH_LOOK>=3:return (.409,.339)if hit==T1 else (.487,.389)
    return (.335,.269)if hit==T1 else (.441,.38)
def indent(f,hit):
    return punch(f,hit-1.,10.,10.)-.17*punch(f,hit+8.,6.,11.)
def pressure_state(f,hit):
    if not TOUCH_LOOK:return NEUTRAL
    amount=indent(f,hit)*(.724 if TOUCH_LOOK==1 else 1.038)
    return (*contact_position(hit),amount,float(abs(amount)>.0001))
def lens_state(x,y,f,hit):
    if not TOUCH_LOOK:return NEUTRAL
    t=f-hit
    if t< -28. or t>17.:return NEUTRAL
    push=punch(t,-1.,10.,10.)
    drop=coast(t,-26.,-8.)
    lift=coast(t,-1.,15.)
    alpha=smooth(t,-24.,-13.)*(1.-smooth(t,2.,14.))
    if TOUCH_LOOK>=3:
        alpha=smooth(t,-22.,-12.)*(1.-smooth(t,2.,13.))
        expand=coast(t,-23.,-12.)
        s=72.*(.61+.39*expand-.272*push+.11*lift)
        d=1.-drop
        return (x+32.*d+lift*9.,y+37.*d+lift*18.,s,alpha)
    size=77. if TOUCH_LOOK==1 else 88.
    r=size*(.81+.19*drop-.238*push+.11*lift)
    drift=1.-drop+lift*.48
    return (x+28.*drift,y+47.*drift,r,alpha)
def tactile(q,x,y,f,hit,variant=0):
    t=f-hit
    if t< -19. or t>15.:return
    amount=smooth(t,-16.,-8.)*(1.-smooth(t,1.,11.))
    press=punch(t,-.85,9.,8.)
    z=snap(t,-19.,-6.)
    radius=(73.-15.*press+11.*snap(t,1.,15.))*z
    v=amount
    # A single translucent contact puck. The shadow meets the page on press.
    q.disc(x,y+15.-12.*press,radius*.98,0x0b1957,.51*v,blur=14.-8.*press)
    q.disc(x,y,radius,0xf5fbff,.69*v,fx=(.0,-.8,.0,.22))
    q.disc(x,y,radius,0x254588,.51*v,1.73)
    q.disc(x,y-1.42,radius-3.63,0xffffff,.94*v,2.1)
def position_touch(f):
    cam,split,width,mark,radius=mobile_camera(INSET)
    start=point(cam,*mark)
    t=ease(f,INSET,1911.,2.14)
    fine=coast(f,1865.,1938.)
    center,ym=arc(start,(960.,540.+7.*PORTRAIT/390.),t,-3.,-37.)
    wp=mix(cam[2]*width,PORTRAIT-36.,t)+36.*fine
    z=wp/390.
    radius=z*390.*282./PW
    top=mix(point(cam,split,WEB)[1],.0,t)
    span=snap(f,1980.,2005.)
    spot=ease(f,2154.,2189.,1.72)
    wide=span*(1.-spot)
    return center,ym,wp,z,radius,top,wide
def signet(scene,f,p,s,variant):
    cx,cy,w,z,r,top,wide=p
    k,opening,hit,pressure,cycle=s
    # Expand the exact working page into the editorial cutaway after the first tap.
    tilt=tilt_uv(.0,.0,k)
    wave=.25*k
    shine=-.65+2.35*opening if f<T2 else -2.
    spin=-.31+.46*k
    distance=.253
    pin=.53*k
    r*=1.-(.007 if TOUCH_LOOK else .023)*pressure
    if 1985.<f<2189.:
        start=(cx,cy,r,*tilt,spin,distance,pin)
        cx,cy,r,tx,ty,tz,spin,distance,pin=reach_path(f,start)
        tilt=(tx,ty,tz)
    info=pose(k,r,cx,cy,rot=tilt,n=6,spin=spin,focus=distance,shine=shine,night=k,
              gesture=(pin,.0,.0,.0),model=8,finish=4,wave=wave,bump=cycle,contact=pressure_state(f,hit))
    enable=coast(f,2006.,2024.)*(1.-coast(f,2129.,2154.))
    if enable>0.:
        panel=lamp(f,variant)
        if panel[0]>.0001:environment(scene)
        optical(scene,info,.263,.583,enable,.244,panel)
        focus_plane(scene,f,distance,variant)
    else:scene.crystal(info)
def portrait(scene,f,variant=0):
    if f<INSET:return arrange(scene,f,variant)
    page=position_touch(f)
    cx,cy,w,z,r,top,wide=page
    enter=coast(f,INSET,1906.)
    roll=coast(f,INSET,1914.)
    q=scene.ui
    if enter<1.:
        # A true focus pull through the working session behind the page.
        arrange(scene,f,variant)
        scene.keep('back')
    prior=scene.window
    if f<INSET+3.33:
        # Keep the sharp diff underneath the narrow plate as its edge first takes focus.
        scene.window=(cx-w*.5,.0,cx+w*.5,1080.)
        # The mark is already drawn at this distance. Its static, closed face has zero depth, so
        # render the current position into a fresh depth plane without replacing the desktop.
        scene.image.color_mask=(False,)*4
        scene.image.clear(depth=1.)
        scene.image.color_mask=(True,)*4
    else:scene.clear()
    opening=ramp(f,T1,T1+32.7)
    closing=ramp(f,T2,T2+27.6)
    press=punch(f,T1-1.,9.,8.)+punch(f,T2-1.,9.,8.)
    k=snap(f,T1,T1+32.7)*(1.-snap(f,T2,T2+27.6))
    cycle=sin(pi*opening)+sin(pi*closing)
    hit=T2 if f>T2-100. else T1
    signet(scene,f,page,(k,opening,hit,press,cycle),variant)
    scene.window=prior
    header=1.-smooth(f,1981.,2000.)*(1.-smooth(f,2156.,2188.))
    if header>.0:
        nav(q.group(cx-w*.5,top,z),390.,header,k)
        scene.flush()
    if wide<1.:
        band=mix(w,2090.,wide)
        dim=coast(f,T1-4.,T1+18.)*(1.-coast(f,T2-2.,T2+21.))
        charge=roll*(1.-wide)
        ripple=pow(sin(pi*opening),2.)+sin(pi*closing)*.4
        u,v=contact_position(hit)
        lens=lens_state(cx+r*u,cy+r*v,f,hit)
        scene.optics(8,(cx,cy,band,1530.),(press,float(TOUCH_LOOK),charge,.0),
                     (enter,36.*enter,134.*enter,dim),
                     (sin(pi*enter),ripple,.0,.0),lens,
                     strength=smooth(f,INSET,INSET+3.33)*(1.-smooth(f,1997.,2005.)*(1.-smooth(f,2154.,2159.))))
    if not TOUCH_LOOK:
        u,v=contact_position(hit)
        tactile(q,cx+r*u,cy+r*v,f,hit,variant)
    scene.flush()
def study_touch(scene,f):portrait(scene,f,scene.unit)
if __name__=='__main__':
    posebook(study_touch,'press',[
       [1821,1842,1857,1869,1883,1906,1927,1936,1945],
       [1949,1959,1969,1979,1989,2008,2030,2061,2138],
       [2154,2165,2175,2187,2201,2211,2221,2231,2240]])
