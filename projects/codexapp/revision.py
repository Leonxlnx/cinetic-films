"""The receipt opens where the edited JS actually lives.
The twelve lines in frame are also the print on the developing identity.
"""
from paper import *
def splitview(scene,f):
    # Rebuild the exact proof coordinates for the two regions beside the seam.
    q=scene.ui
    cam=status_camera(q,f)
    edge=point(cam,STATUSX,STATUSY+89.)[1]
    erase=coast(f,700.,725.)
    upper=-ease(f,707.,733.,1.84)*(edge+31.)
    lower=snap(f,704.,726.)*(1103.-edge)
    for n,shift in enumerate((upper,lower)):
        if not n:
            y=edge+shift
            if y<-1.:continue
            ledge=(.0,.0,1920.,y)
            bottom=y
            if erase>.0:
                q.tile(-12.,y-74.,1944.,78.,0.,NIGHT,.188*erase,blur=29.)
                q.tile(-12.,y-21.,1944.,23.,0.,NIGHT,.059*erase,blur=5.)
        else:
            y=edge+shift
            if y>1081.:continue
            ledge=(.0,y,1920.,1080.)
            bottom=1080.
            if erase>.0:q.tile(-15.,y+18.,1950.,90.,.0,NIGHT,.142*erase,blur=26.)
        q.tile(0.,ledge[1],1920.,bottom-ledge[1],.0,SURFACE)
        view=(cam[0],cam[1]+shift,cam[2])
        g=scene.draw.group(view,ledge)
        changebar(g,STATUSX,STATUSY,689.)
        if not n:
            q.tile(.0,y-3.,1920.,3.,.0,0x878da1,.34*erase)
        else:
            q.tile(.0,y,1920.,2.2,.0,0xedeffa,.8*erase)
    scene.flush()

def prepare(scene):
    if 'paragraph' not in scene.programs:
        scene.compile('paragraph',source('files.glsl'),source('files.vert'),scene.geo,scene.idx)
def curve(scene,view,tension):
    prepare(scene)
    scene.clear()
    options=[(.875,.719,.74,.0),(.72,.55,.44,.0),(1.15,.85,1.,.0)]
    option=options[getattr(scene,'unit',0)%3]
    scene.ui.sky(-.3+tension[1]*.37,.23)
    scene.ui.tile(-100.,-40.,2200.,213.,.0,0x293d81,tension[0]*.15,blur=132.)
    scene.ui.tile(-100.,843.,2200.,327.,.0,0x293d81,tension[0]*.19,blur=124.)
    scene.flush()
    g=scene.gl
    g.enable(gl.DEPTH_TEST)
    g.enable(gl.BLEND)
    g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    scene.use('paragraph',scene.image,(('code',page_plate(scene)),),printView=view,tension=tension,treatment=option).render(gl.TRIANGLES,instances=6)
    g.disable(gl.BLEND)
    g.disable(gl.DEPTH_TEST)

def framing_text(f):
    open=1.-ease(f,802.,832.,2.08)
    x=coast(f,697.,836.)
    track=coast(f,815.,907.)
    z=1.234+.567*open+.311*track+.052*gauss(f,798.,27.)
    vx,vy=inkpos(CODE[4],'mark.onpointerenter = logo.open;'),495.
    cx=mix(vx,936.-64.*x,open)
    cy=mix(vy,450.,open)
    # Force enough overscan that all extreme folds cross out of frame.
    left=960.-z*cx
    left=min(-4.,left)
    if z<1.17:
        z=1.17
        left=960.-z*849.
    return (left,540.-z*cy,1920.*z,1080.*z)

def into_code(scene,f):
    if f<700.:
        tally(scene,f)
        return
    q=scene.ui
    amount=coast(f,794.,846.)
    prism_sheet(scene,.26+.74*amount)
    open=1.-ease(f,802.,832.,2.08)
    move=coast(f,697.,835.)
    focus=active(f,838.,892.,31.,13.)
    edge=align(f,837.,901.,-1.42,1.34)
    turn=align(f,698.,831.,-1.34,1.39)
    view=framing_text(f)
    curve(scene,view,(open,turn,focus,edge))
    if f<734.:splitview(scene,f)
    if 716.<f<820.:
        rise=snap(f,718.,736.)
        out=smooth(f,807.,817.)
        message(q,ONE,h=74.,alpha=smooth(f,719.,726.)*(1.-out),offset=48.*(1.-rise)-12.*out,ink=0x151932)
        scene.flush()
    return view

ROLL=(.582,.182)
def pour_time(f):
    u=ramp(f,906.,1022.)
    t=mix(u,smooth(f,906.,1022.),.27)
    # A shorter speed-up on each side creates time at the center of the fold.
    depth,rad=ROLL
    v=t-.5
    rim=exp(-(.5/rad)**2)
    k=(exp(-(v/rad)**2)-rim)/(1.-rim)
    return t-depth*v*k
def unspool(scene,f,variant=0):
    if f<906.:
        return into_code(scene,f)
    q=scene.ui
    prism_sheet(scene,1.)
    u=ramp(f,906.,1022.)
    t=pour_time(f)
    hot=coast(f,900.,982.)
    wing=coast(f,917.,991.)
    hold=coast(f,989.,1040.)
    lean=sin(u*pi)
    if variant==1:
        target=(866.,620.)
        angle=pair((-13.,-23.,-2.),(13.,-17.,16.),hot)
        r=548.+83.*lean
        focus=.243
        finish=4
        sync=.853
    elif variant==2:
        target=(757.,612.)
        angle=pair((-44.,-24.,-16.),(-25.,17.,-3.),hot)
        r=1024.-84.*lean
        focus=.34
        finish=3
        sync=.39
    else:
        target=(873.,641.)
        angle=pair((-25.,8.,12.),(-20.,23.,-6.),hot)
        r=718.+52.*lean
        focus=.246
        finish=4
        sync=.395
    x,y=pair(target,(960.,540.),hold)
    angle=pair(angle,(-22.97,-4.85,-11.),hold)
    info=pose(mix(.99,1.,hold),mix(r,485.,hold),x,y,rot=angle,spin=mix(-.39+.72*wing,.2046,hold),focus=mix(focus,.253,hold),
             shine=align(f,943.,1020.,-.73,1.7),model=8,finish=finish,gesture=(mix(.51,.53,hold),.0,.246,.39),wave=mix(.4,.25,hold))
    paper(scene,info,t,sync,view=framing_text(906.))
def demo(scene,f):unspool(scene,f,scene.unit)
if __name__=='__main__':
    posebook(demo,'pour',[
        [645,648,650,689,706,711,714,717,721],
        [725,741,770,794,809,815,821,835,875],
        [916,925,937,943,948,954,961,968,974],
        [980,985,991,997,1004,1013,1022,1030,1040]])
