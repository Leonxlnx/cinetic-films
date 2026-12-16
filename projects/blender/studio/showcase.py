"""Optical version of the studio finish.

The coordinates live on the object, the taking lens and the light rail.
The opening roll is caused by a narrow card that travels past real curved
surfaces. Macro focus uses a physically translated, off-axis entrance pupil.
"""
from direction import *
import animation as AN
import finish as F
from functools import partial

PAPER=cam.linear('EEEAE3')
CHARCOAL=1.
DAYLIGHT=0.

def stage(p,rail=.46,opening=1.,night=0.,laminate=0.,power=.37):
    return replace(p,tabletop=1.,lightRail=rail,opening=opening,
                   graphite=night,laminate=laminate,ground=PAPER,silkPower=power,
                   vignette=.028+.019*night,grain=.006,glow=.009,thinLens=True)

def rack(p,target,power,n=16,shutter=.38):
    # The per-ray blur is deliberately small. The pupil samples the occlusion
    # of each near surface from actual camera centers around the focus plane.
    p=replace(p,lensSamples=10).focus_on(target,power)
    return Plan(p,n=n,shutter=shutter)

def optical(f,t):
    # Update the angular view once the artist leaves playback. The engraved
    # front ring gives the next exposure its size and its principal point.
    q=follow(t,1885,1965,.57)
    p=AN.lit(az=-22.+5.*q,el=11.4-2.2*q,roll=-.3+1.6*q,
             aim=GLASS,dest=(1290.-83.*q,650.-60.*q),span=135.-37.*q,
             dist=237.-46.*q,key=.92-.16*q,fill=.38,rim=.78,swing=-37.+18.*q,
             leafLight=1.98)
    return p

def send(f,t):
    return AN.send(f,t,view=optical(f,t),scene_frame=1)

def highlight(f,t,night=DAYLIGHT):
    q=progress(t,1966,2048)
    a=.49*q+.51*smooth(t,1966,2055)
    y=follow(t,1966,2049,.62)
    edge=soft(t,1965,1995)
    incoming=optical(f,1965.)
    p=F.beauty(az=-17.+31.*a,el=9.2+5.9*q,roll=1.3-7.*a,
               aim=GLASS,dest=blend(incoming.dest,(919.,562.),y),
               span=98.-17.*q,dist=191.-17.*q,slide=0.,cell=0.,dial=0.,focus=0.,
               key=1.17,fill=.34,rim=1.15,swing=-19.+59.*a,
               leafLight=1.79+.41*edge,cavity=.79)
    rail=.29+.58*follow(t,1965,1997,.32)+.054*q
    p=stage(p,rail,edge,night,power=1.)
    point=blend((16.,-27.,20.),SLIT,smooth(t,1970,2020))
    return rack(p,point,97.-23.*q,16,.39)

def setting(f,t,night=DAYLIGHT):
    q=progress(t,2048,2089)
    frame=5.+19.*progress(t,2048,2084)
    angle=native('dial',frame)
    phi=math.radians(135.+angle)
    f_mark=(33.+7.63*math.cos(phi),7.63*math.sin(phi),39.25)
    p=F.beauty(az=-54.+31.*q,el=49.-24.*q,roll=-19.+15.*q,
               aim=blend((27.6,1.3,37.68),(24.5,-.74,37.9),q),dist=103.-12.*q,
               span=32.-7.*q,dial=angle,slide=0.,cell=0.,focus=0.,key=1.03,
               fill=.44,rim=1.07,swing=-42.+112.*q)
    p=stage(p,.35+.42*q,1.,night)
    point=blend((19.,.05,34.15),f_mark,soft(t,2052,2074))
    return rack(p,point,173.,22,.44)

def wake(f,t,night=DAYLIGHT):
    q=progress(t,2089,2110)
    p=F.beauty(az=40.-15.*q,el=9.-5.*q,roll=-11.+7.*q,aim=(44.,-16.5,8.2),
               dist=121.-15.*q,span=42.-8.*q,fill=.43,swing=-66.+41.*q,dial=45.)
    p=stage(replace(pose_at(p,F.on_frame(t)),dial=45.),.58-.27*q,1.,night,power=.54)
    point=blend((42.43,-17.32,7.2),F.STATUS,soft(t,2088,2103))
    return rack(p,point,156.,18,.41)

def sleeve(f,t,night=DAYLIGHT):
    q=progress(t,2110,2161)
    frame=F.on_frame(t)
    travel=native('cell',frame)
    land=(28.,-28.6-travel,11.)
    p=F.beauty(az=79.-14.*q,el=12.+8.*q,roll=8.+7.*q,
               aim=(14.5,-24.-.54*travel,4.2),dest=(980.-16.*q,550.),
               span=113.-27.*q,dist=260.-32.*q,fill=.49,rim=1.04,key=1.13,
               swing=-24.+71.*q,leafLight=1.82)
    p=stage(replace(pose_at(p,frame),dial=45.),.12+.32*q,1.,night,power=.51)
    point=blend(F.STATUS,land,soft(t,2114,2147))
    return rack(p,point,139.,20,.41)

def track(f,t,night=DAYLIGHT):
    q=progress(t,2161,2212)
    a=follow(t,2161,2212,.43)
    frame=F.on_frame(t)
    x=17.-19.*a
    y=-29.-.45*native('cell',frame)
    p=F.beauty(az=48.-42.*q,el=37.-23.*q,roll=16.-7.*q,
               aim=(x,y,22.9),span=62.-15.*a,dist=145.-17.*q,
               fill=.4,rim=1.06,key=1.11,swing=43.-96.*q)
    p=stage(replace(pose_at(p,frame),dial=45.),.57-.3*q,1.,night,power=.52)
    point=blend((16.,-23.,26.5),center_at(frame,F.RIM),soft(t,2170,2200))
    return rack(p,point,133.,22,.41)

def glance(f,t,night=DAYLIGHT):
    q=progress(t,2212,2293)
    a=follow(t,2212,2293,.44)
    p=F.beauty(az=9.-31.*a,el=6.+6.*q,roll=11.-8.*a,
               aim=center_at(37),dest=(891.+82.*q,564.-21.*q),
               span=41.+20.*a,dist=141.+35.*q,slide=cam.SLIDE_A,cell=cam.SLIDE_B,
               fill=.40,swing=35.-85.*q,key=1.07,leafLight=2.41)
    p=stage(p,.16,1.,night,power=.08)
    point=blend(F.FRONT_GLASS,center_at(37),soft(t,2219,2260))
    return rack(p,point,73.-31.*q,15,.41)

def portrait(f,t,night=DAYLIGHT):
    # A two-bar unbroken glide with actual soft contact in the satin table.
    q=progress(t,2293,2457)
    a=.52*q+.48*smooth(t,2292,2458)
    p=F.beauty(az=-38.+21.3*a,el=19.9-10.9*a,aim=(0.,-7.9,1.9),
            dest=(994.-20.*a,516.+11.*a),span=213.-20.5*a,
            dist=321.-34.*a,key=1.18,fill=.51,rim=1.15,
            slide=cam.SLIDE_A,cell=cam.SLIDE_B,swing=-59.+57.*a,
            leafLight=2.37,cavity=.82)
    p=stage(p,.78+.068*a,1.,night,.91 if not night else 1.36,power=.21)
    point=blend((-29.,-17.,8.),F.FRONT_GLASS,follow(t,2293,2411,.37))
    return rack(p,point,15.-7.*a,10,.39)

def front(f,t,night=DAYLIGHT):
    # The approach resolves on a centered, front-on take. Keep a little
    # visible table below the feet for the soft reflection and cast shadow.
    q=progress(t,2457,2539)
    a=follow(t,2457,2539,.73)
    p=F.beauty(az=-1.87+1.88*a,el=3.1-1.6*a,aim=(-.5,-7.3,1.65),
               dest=(951.+10.*a,521.+4.*a),span=170.-6.3*q,dist=357.+37.*a,
               slide=cam.SLIDE_A,cell=cam.SLIDE_B,key=1.18,fill=.59,rim=.86,
               leafLight=2.28,swing=-13.+44.*a)
    p=stage(p,.85,1.,night,.71 if not night else 1.19,power=.10)
    return Plan(p,n=8,shutter=.39)

def release(f,t,night=DAYLIGHT):
    p=replace(F.release(f,t).p,focus=24.)
    p=stage(p,.29+.43*progress(t,2539,2598),1.,night)
    center=BUTTON-vec(0.,2.8,p.press)
    return rack(p,center,80.,16,.38)

def fire(f,t,night=DAYLIGHT):
    plan=F.fire(f,t)
    # Hold the button while the diaphragm closes. The collar springs back
    # on the second physical contact, even though it is outside this macro.
    press=native('trigger',54.+3.*progress(t,2598,2613)+9.*progress(t,2613,2621))
    p=stage(replace(plan.p,press=press),.90,1.,night,power=0.)
    return replace(plan,p=replace(p,leafLight=2.86,glow=.006))

PROGRAM={
    1885:send,1905:send,1966:highlight,2048:setting,2089:wake,2110:sleeve,
    2161:track,2212:glance,2293:portrait,2457:front,2539:release,2598:fire}
def install():
    instructions={1885:'Frame the glass in the rendered viewport',
                  1905:'Open the Render menu',
                  1966:'Carry the optical axis into the studio light',
                  2048:'Pull focus from the index to the aperture setting',
                  2293:'The complete P28 on graphite'}
    for frame,fn in PROGRAM.items():
        scene=REGISTRY[frame]
        if frame>=1966: fn=partial(fn,night=CHARCOAL)
        REGISTRY[frame]=replace(scene,fn=fn,action=instructions.get(frame,scene.action))

