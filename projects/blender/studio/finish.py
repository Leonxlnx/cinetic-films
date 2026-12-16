"""Aperture | the rendered image, motor and release."""
from direction import *

def beauty(**kw):
    p=replace(LIT,fill=.38,rim=.96,glow=.015,vignette=.032,grain=.007,
              leafLight=2.19,cavity=.72,dial=45.,focus=24.)
    return replace(p,**kw)

# Body and moving optical landmarks, in millimetres. Each matched pair is
# registered around a real surface in space, including the end of the throw.
STATUS=(49.52,-16.13,7.03)
RIM=(8.5,-29.17,20.8)
TOOTH=(8.5,-24.12,26.8)
FOCUS_MARK=(8.5,-26.5,26.6)
LEFT_CHEEK=(-41.,-21.15,12.)
A_MARK=(25.1,0.,39.25)
FRONT_GLASS=GLASS-vec(0.,15.,0.)

@cut(1966,'The first rendered frame')
def daylight(f,t):
    # The in-editor camera's first image has no matte at this size. Continue
    # its orbit, relighting the brushed surfaces and foreground in depth.
    q=progress(t,1966,2048)
    a=follow(t,1966,2048,.29)
    light=follow(t,1965.,2028.,.61)
    p=beauty(az=35.-23.*a,el=23.-9.*a,roll=0.,aim=(0.,-6.,0.),
             span=212.-28.*a,dist=320.-32.*q,slide=0.,cell=0.,
             dial=0.,focus=0.,key=.59+.53*light,fill=.31+.23*light,rim=1.10,
             swing=-96.+104.*light,leafLight=2.15,vignette=.045)
    p=p.focus_on(blend(KNOB,GLASS,a),22.-12.*a)
    return Plan(p,n=8,shutter=.43)

@cut(2048,'Cut to the aperture setting')
def setting(f,t):
    q=progress(t,2048,2089)
    frame=5.+19.*progress(t,2048,2084)
    a=native('dial',frame)
    phi=math.radians(135.+a)
    letter=(33.+7.63*math.cos(phi),7.63*math.sin(phi),39.25)
    p=beauty(az=-38.+31.*q,el=50.-12.*q,roll=-16.+11.*q,
             aim=blend((29.,2.,38.1),(26.5,-2.,38.),q),dist=102.-9.*q,
             span=32.-7.*q,dial=a,slide=0.,cell=0.,focus=0.,key=1.10,
             fill=.45,rim=.96,swing=-37.+121.*q,lensSamples=21)
    p=p.focus_on(letter,43.)
    return Plan(p,n=10,shutter=.43)

def on_frame(t):
    # Two effective travel rates and a small over-travel correction in the
    # ring. The shape of the move is evaluated directly from the native keys.
    return 1.+46.*progress(t,2089,2212)

@cut(2089,'The green signal comes on')
def wake(f,t):
    q=progress(t,2089,2110)
    p=beauty(az=24.-12.*q,el=3.3+6.*q,roll=-4.5+3.*q,aim=(44.,-16.5,8.2),
             dist=156.-20.*q,span=42.-7.*q,fill=.51,swing=-61.+47.*q,
             dial=45.,glow=.033)
    p=pose_at(p,on_frame(t))
    return Plan(p.focus_on(STATUS,33.),n=8,shutter=.42)

@cut(2110,'The first sleeve runs out')
def sleeve(f,t):
    q=progress(t,2110,2161)
    frame=on_frame(t)
    travel=native('cell',frame)
    land=(23.,-28.6-travel,13.)
    p=beauty(az=79.-16.*q,el=9.+9.*q,roll=8.+4.*q,
             aim=(14.5,-23.-.68*travel,4.2),dest=(966.+7.*q,540.),span=116.-18.*q,
             dist=277.-33.*q,fill=.62,rim=1.34,key=.99,
             swing=-35.+117.*q,leafLight=1.82)
    p=pose_at(p,frame)
    return Plan(p.focus_on(land,18.),n=9,shutter=.44)

@cut(2161,'Follow focus through the second sleeve')
def focus(f,t):
    q=progress(t,2161,2212)
    a=follow(t,2161,2212,.37)
    frame=on_frame(t)
    x=14.-14.*a
    y=-29.-.45*native('cell',frame)
    rack=blend((16.,-23.,26.5),center_at(frame,RIM),smooth(t,2170,2201))
    p=beauty(az=45.-38.*q,el=29.-15.*q,roll=10.-1.*q,
             aim=(x,y,22.9),span=63.-13.*a,dist=147.-19.*q,fill=.45,
             rim=1.40,key=.95,swing=38.-93.*q,lensSamples=21)
    p=pose_at(p,frame)
    return Plan(p.focus_on(rack,51.),n=9,shutter=.41)

@cut(2212,'Land on the curved front element')
def glass(f,t):
    q=progress(t,2212,2293)
    a=follow(t,2212,2293,.51)
    p=beauty(az=12.-36.*a,el=5.+5.*q,roll=11.-13.*a,aim=center_at(37),
             dest=(892.+77.*q,555.-15.*q),span=42.+19.*a,dist=147.+32.*q,
             slide=cam.SLIDE_A,cell=cam.SLIDE_B,fill=.46,swing=35.-85.*q,
             key=1.,leafLight=2.79,glow=.009,lensSamples=22)
    return Plan(p.focus_on(blend(FRONT_GLASS,center_at(37),q),25.),n=9,shutter=.43)

@cut(2293,'The complete P28')
def portrait(f,t):
    # Leave a long unbroken view for the instrument. The shutter is held
    # open and the movement travels across the light, not through scale.
    q=progress(t,2293,2457)
    a=.53*q+.47*smooth(t,2292,2458)
    p=beauty(az=-39.+25.7*a,el=18.9-10.2*a,aim=(0.,-7.9,1.9),
             dest=(994.-20.*a,522.+9.*a),span=208.-17.5*a,
             dist=316.-34.*a,key=1.08,fill=.52,rim=.96,
             slide=cam.SLIDE_A,cell=cam.SLIDE_B,swing=-74.+89.*a,
             leafLight=2.26,glow=.014,grain=.007,vignette=.042)
    p=p.focus_on(blend((-22.,-18.,8.),FRONT_GLASS,q),8.4)
    return Plan(p,n=8,shutter=.38)

@cut(2457,'Look directly into the lens')
def look(f,t):
    q=progress(t,2457,2539)
    a=follow(t,2457,2539,.74)
    p=beauty(az=-7.6+7.61*a,el=5.5-3.1*a,aim=(-.5,-7.3,1.65),
             dest=(950.+14.*a,529.+4.*a),span=184.-7.7*q,
             dist=319.+27.*a,slide=cam.SLIDE_A,cell=cam.SLIDE_B,
             key=1.18,fill=.58,rim=.79,leafLight=2.32,swing=-28.+65.*a)
    return Plan(p,n=8,shutter=.38)

def trigger_frame(t):
    return 45.+5.*progress(t,2570,2588)+4.*progress(t,2588,2597)
def aperture_frame(t):
    # Overlap the two macro angles to see both sides of the 9-frame event.
    # Closure and flash are scored to the two attacks of one field recording.
    return 47.+9.*progress(t,2598,2613)+3.*progress(t,2613,2621)
@cut(2539,'Drop the ceramic release')
def release(f,t):
    q=progress(t,2539,2598)
    a=.59*smooth(t,2536,2600)+.41*q
    frame=trigger_frame(t)
    press=native('trigger',frame)
    center=BUTTON-vec(0.,0.,press)
    p=beauty(az=-40.+17.*a,el=34.-17.*a,roll=-7.+6.*q,aim=BUTTON,
             dest=(934.+21.*q,503.+7.*q),span=40.-14.*a,dist=124.-18.*q,
             slide=cam.SLIDE_A,cell=cam.SLIDE_B,fill=.48,rim=.91,
             key=1.08,swing=-86.+94.*q,lensSamples=24)
    p=pose_at(p,frame)
    return Plan(p.focus_on(center-vec(0.,2.8,0.),36.),n=9,shutter=.4)

@cut(2598,'The diaphragm closes')
def fire(f,t):
    q=progress(t,2598,2621)
    impact=soft(t,2618,2621)
    p=beauty(az=-1.38+2.64*q,el=1.57-.56*q,roll=-2.3+4.*q,
             aim=center_at(37),span=40.-8.*q,dist=170.-19.*q,
             fill=.38,key=1.12,rim=1.17,swing=-16.+51.*q,
             leafLight=2.97,glow=.006,flash=impact,exposure=.48*impact,
             slide=cam.SLIDE_A,cell=cam.SLIDE_B)
    p=pose_at(p,aperture_frame(t))
    return Plan(p,n=10,shutter=.48)

@cut(2621,'Made with Blender 5.2 LTS')
def credit(f,t):
    def gui(c):
        bg=E.hexcol(blend(srgb('FFFFFF'),srgb('F5F4F1'),smooth(t,2621,2636)))
        E.box(c,0.,0.,1920.,1080.,bg)
        value=out(t,2623,2636,2.1)
        fg=E.hexcol(blend(srgb(bg),srgb('202123'),value))
        txt(c,'Made with Blender 5.2 LTS',960.,540.+3.6*(1.-value),56.,fg,510,.5,-.017)
    return Plan(None,gui,n=1,shutter=0.)

