"""The selected parts become an actual animation.

Dial throw, focus, extension, the shutter, and the iris share the 5.2
evaluation cache in source/native-motion.json. Aperture runs 45 s.
Inside its screen the separate P28 action is 96 frames, also at 60 fps.
"""
from direction import *
import actions as A
import curve_editor as G

IRIS='Iris.01'
def lit(**kw):
    p=replace(LIT,key=1.,fill=.41,rim=.89,swing=-19.,leafLight=1.69,glow=.006,
              vignette=.01,grain=.0055)
    return replace(p,**kw)

@cut(1312,'Turn the selector by one detent')
def turn(f,t):
    # The upper mechanical pitch arrives on the first beat of the break.
    a=1.+progress(t,1306,1331)*21.
    value=native('dial',a)
    q=progress(t,1312,1332)
    p=lit(az=-9.+2.5*q,el=73.+4.*q,aim=KNOB,dest=(967.,573.),span=51.-2.*q,
          dist=149.,dial=value,chosen=7,ui=1.93,edge=1.10,swing=-13.+44.*q)
    def gui(c):
        center=p.project(KNOB)
        theta=math.radians(-18.-value)
        pt=center+vec(math.cos(theta),math.sin(theta))*442.
        A.live(c,p,f"Rotation: {native('dial',1.+progress(f,1306,1331)*21.):.2f}° along global Z")
        A.angular(c,center,pt,1.98)
    return Plan(p,gui,n=8,shutter=.38,graphics=2)

@cut(1332,'Seat the engraved aperture mark')
def detent(f,t):
    q=progress(t,1332,1352)
    p=lit(az=-38.+21.*q,el=41.+5.*q,roll=-8.+5.*q,
          aim=(22.4,-1.1,37.7),span=26.+4.*q,dist=128.,
          dial=45.,swing=31.+28.*q).focus_on((21.1,.1,37.6),22.)
    return Plan(p,n=8,shutter=.42)

@cut(1352,'Rotate the focus ring')
def rack(f,t):
    q=progress(t,1352,1393)
    a=follow(t,1352,1393,.24)
    frame=1.+46.*q
    delta=native('focus',frame)
    p=lit(az=12.-17.*q,el=22.-8.*a,roll=3.-9.*q,
          aim=(8.5-6.*a,-24.,25.7),dest=(966.,560.-54.*q),
          span=57.-12.*q,dist=142.,dial=45.,focus=delta,swing=42.-91.*q)
    return Plan(p,n=8,shutter=.38)

def timeline_position(frame,z,top,end=96,summary=False):
    w=1916./z
    start=18. if summary else 208.
    x=2.+z*(start+frame*(w-start-30.)/end)
    return vec(x,top+z*35.)
def play_xy(z,top):
    w=1916./z
    anchor=w*.50-78. if w>=825. else max(185.,w*.50-97.)
    return vec(2.+z*(anchor+108.5),top+z*12.7)
@cut(1393,'Scrub the position of the front cell')
def extend(f,t):
    def scene(moment):return 1.+36.*smooth(moment,1395,1433)
    q=progress(t,1393,1455)
    u=scene(t)
    frame=round(scene(f))
    outer=native('outer',u)
    p=lit(az=62.-18.*q,el=15.-3.*q,aim=(5.,-14.,.3),span=267.-23.*q,
          dest=(891.+24.*q,368.),dist=288.,dial=45.,focus=24.,
          slide=outer,cell=native('cell',u)-outer,chosen=6,edge=1.05,ui=1.7)
    def gui(c):
        z=2.14;top=769.
        E.filmstrip(c,2.,top,1916.,z,frame,keys=(1,24,37),active=2,name='Front cell')
        pt=timeline_position(u,z,top)
        xy=curved(t,1434,1458,pt,pt+vec(168.,-13.),(1267.,724.),(1194.,590.),smooth)
        E.pointer(c,*xy,2.03,contact(t,1394,38))
    return Plan(p,gui,n=8,shutter=.38,graphics=1)
@cut(1455,'Find the diaphragm behind the front element')
def close_in(f,t):
    a=follow(t,1455,1497,.39)
    p=lit(az=31.-28.*a,el=12.-8.*a,aim=center_at(37),dist=228.-47.*a,
          span=139.-55.*a,dest=(939.+16.*a,547.),dial=45.,focus=24.,
          slide=cam.SLIDE_A,cell=cam.SLIDE_B,leafLight=1.87+.47*a,
          swing=-18.+39.*a)
    return Plan(p,n=8,shutter=.43)

KEY_PANEL_X=1063.
KEY_PANEL_Z=2.535
KEY_PANEL_Y=1.
TIME_TOP=763.
TIME_Z=2.16
def angle_at(f):
    return 31.5*soft(f,1531,1562)
def scene_key(f):
    return 47.+9.*soft(f,1496,1513)
def iris_pointer(t):
    x=KEY_PANEL_X;z=KEY_PANEL_Z
    y=KEY_PANEL_Y+(143.+3*19.45+5.5+19.45)*z
    play=timeline_position(scene_key(t),TIME_Z,TIME_TOP)
    start=vec(x+183.*z,y)
    stop=vec(x+144.*z,y)
    diamond=vec(x+317.*z,y)
    if t<1513:return play
    if t<1531:return curved(t,1513,1530,play,(1479.,767.),(1752.,655.),start,smooth)
    if t<1563:return bridge(t,1531,1562,start,stop,soft)
    if t<1576:return curved(t,1563,1576,stop,(1661.,491.),(1810.,531.),diamond,soft)
    return curved(t,1587,1619,diamond,(1792.,667.),(1521.,692.),(1438.,777.),smooth)

def key_iris(f,t):
    q=progress(t,1496,1618)
    angle=angle_at(t)
    frame=round(scene_key(f))
    p=lit(az=4.-7.*q,el=3.1-1.6*q,aim=center_at(37),
          span=80.5-3.1*q,dest=(527.,394.),dist=180.-7.*q,iris=angle,
          slide=cam.SLIDE_A,cell=cam.SLIDE_B,dial=45.,focus=24.,
          leafLight=2.44,swing=19.-53.*q,grain=.005)
    def gui(c):
        state='key' if frame==47 or f>=1577 else 'changed' if f>1531 else 'anim'
        E.box(c,KEY_PANEL_X-4.,0.,4.,TIME_TOP+2.,'181818')
        E.start(c,KEY_PANEL_X,KEY_PANEL_Y,KEY_PANEL_Z)
        E.transform(c,0.,0.,339.,483.,name=IRIS,values=(.461,-.594,0),
                     angle=-angle_at(f),key_state=state,is_dragging=1531<=f<1563,
                     over_key=1573<=f<1593)
        E.finish(c)
        keys=(1,47) if f<1577 else (1,47,56)
        E.filmstrip(c,2.,TIME_TOP,1916.,TIME_Z,frame,keys=keys,active=len(keys)-1,name=IRIS)
        press=contact(t,1496,16)+contact(t,1531,29)+contact(t,1577)
        E.pointer(c,*iris_pointer(t),2.20,press,'slide' if 1531<=f<1563 else 'arrow')
    return Plan(p,gui,n=7,shutter=.4,graphics=1)
cut(1496,'Set scene frame 56 with the aperture open')(key_iris)
cut(1531,'Rotate the diaphragm control')(key_iris)
cut(1577,'Key the closed iris at −31.5°')(key_iris)

@cut(1618,'Bring the reopening key to frame 72 in the Graph Editor')
def graph(f,t):
    def end(moment):return 80.-8.*soft(moment,1663,1693)
    def play(moment):return 56.+10.*smooth(moment,1619,1639)+6.*smooth(moment,1698,1720)
    q=progress(t,1618,1721)
    # Nearest Frame is enabled. The blade always answers the exact scene
    # pose printed on the playhead and the snapped position of the key.
    angle=G.sample(round(play(f)),round(end(f)))
    p=lit(az=-4.+11.*q,el=3.+2.*q,aim=center_at(37),span=114.-5.*q,
          dist=177.-7.*q,dest=(938.+18.*q,261.),swing=-21.+41.*q,
          slide=cam.SLIDE_A,cell=cam.SLIDE_B,dial=45.,focus=24.,iris=angle,leafLight=2.53)
    def gui(c):
        G.graphic(c,round(play(f)),round(end(f)),1656<=f<=1696,1663<=f<1694)
        head=G.time_xy(play(t))
        last=G.key_xy(end(t))
        if t<1639:point=head
        elif t<1663:point=curved(t,1639,1661,head,head+vec(160.,-42.),last+vec(-91.,-54.),last,smooth)
        elif t<1693:point=last
        else:point=curved(t,1693,1702,last,last+vec(-33.,-58.),head+vec(5.,33.),head,smooth)
        if 1664<=f<1694:A.moving(c,point,2.06,contact(t,1663,28))
        else:E.pointer(c,*point,2.08,contact(t,1620,16)+contact(t,1663)+contact(t,1701,17))
    return Plan(p,gui,n=7,shutter=.38,graphics=1)


@lru_cache(maxsize=1)
def take():
    path=PROJECT/'source'/'native-camera.json'
    rows=np.asarray(json.loads(path.read_text(encoding='utf-8-sig')),float)
    if rows.shape!=(761,8):raise ValueError((path,rows.shape))
    return rows

def camera_at(frame,rect):
    frames=take()
    x=max(0.,min(760.-1e-8,8.*(frame-1.)))
    i=int(x);q=x-i
    az,el,bank,u,v,w,dist,span=blend(frames[i],frames[i+1],q)
    left,top,width_=rect
    p=lit(az=az,el=el,roll=bank,aim=(u,v,w),dist=dist,span=span*1920./width_,
          dest=(left+.5*width_,top+.28125*width_),leafLight=2.28,grain=.0055)
    return pose_at(p,frame)

def frame_border(c,rect):
    # Camera view with the scene passepartout at full opacity.
    left,top,w=rect
    right=left+w;bottom=top+w*.5625;fill='181818'
    E.box(c,0.,0.,1920.,top,fill)
    E.box(c,0.,bottom,1920.,1080.-bottom,fill)
    E.box(c,0.,top,left,bottom-top,fill)
    E.box(c,right,top,1920.-right,bottom-top,fill)
    E.box(c,left,top,w,w*.5625,None,0.,'141414',2.2)
    for a,b in [((left,top),(right,top)),((right,top),(right,bottom)),
                ((right,bottom),(left,bottom)),((left,bottom),(left,top))]:
        A.dotted(c,a,b,1.3,7.,('141414','868686'))

VIEW_Z=1.555
VIEW_RECT=(332.,45.5,1256.)
def camera_gui(c,p,frame):
    frame_border(c,VIEW_RECT)
    E.start(c,0.,0.,VIEW_Z)
    E.viewport(c,p,1920./VIEW_Z,TIME_TOP/VIEW_Z,overlays=False,tools=False,frm=frame)
    E.finish(c)

def play_cursor(t):
    play=play_xy(TIME_Z,TIME_TOP)
    rew=play-vec(57.*TIME_Z,0.)
    pause=play-vec(9.5*TIME_Z,0.)
    if t<1732:return curved(t,1718,1731,(1389.,812.),(989.,737.),(865.,762.),rew,soft)
    if t<1762:return curved(t,1736,1758,rew,rew+vec(20.,-22.),play+vec(-11.,5.),play,smooth)
    if t<1858:return curved(t,1829,1854,play,play+vec(14.,6.),pause+vec(5.,-7.),pause,smooth)
    return curved(t,1860,1885,pause,(826.,744.),(562.,499.),(465.,348.),soft)

def play(f,t):
    # Jump to First Frame, Play and Pause. During playback the frame counter,
    # intrinsic camera path and all six transform channels run at 1:1 speed.
    frame=72. if f<1731 else max(1.,min(96.,1.+t-1762.))
    if f>=1858:frame=1. # The playback range loops, then the pointer stops it.
    playing=1762<=f<1858
    p=camera_at(frame,VIEW_RECT)
    def gui(c):
        camera_gui(c,p,round(frame))
        E.filmstrip(c,2.,TIME_TOP,1916.,TIME_Z,round(frame),
                    keys=(1,47,56,59,72),name=IRIS,active=4,play=playing,hover='rew' if 1728<=f<=1738 else 1756<=f<=1860)
        press=contact(t,1731)+contact(t,1762)+contact(t,1858)
        E.pointer(c,*play_cursor(t),2.02,press)
    return Plan(p,gui,n=7 if playing else 6,shutter=.38,graphics=1)
cut(1721,'Rewind the keyed scene')(play)
cut(1762,'Play all 96 scene frames')(play)
cut(1858,'Pause on frame 1 of the next loop')(play)

RENDER_MENU=[
 ('Render Image','render_still','F12'),('Render Animation','render_animation','Ctrl F12'),None,
 ('Render Audio...','',0),None,('View Render','','F11'),('View Animation','','Ctrl F11'),None,
 ('Lock Interface','checkbox_dehlt',0)]
RENDER_X=34.+width('File',11.7)+width('Edit',11.7)+32.
RENDER_POP=RENDER_X-7.
RENDER_PITCH=21.4
RENDER_TO=A.menu_geometry(RENDER_MENU,RENDER_PITCH)[1]['Render Animation']+24.5

def send(f,t,view=None,scene_frame=96):
    # A match on the ray through the lens as the application menu enters.
    q=follow(t,1885,1934,.68)
    z=2.22+.24*q
    rc=VIEW_RECT
    width_=1380.+144.*q
    rect=(453.-91.*q,139.+z*4.,width_)
    p=camera_at(96.,rect) if view is None else view
    def gui(c):
        E.start(c,0.,0.,z)
        w=1920./z
        E.topbar(c,w,highlight='Render' if f>=1898 else '')
        E.start(c,0.,25.)
        E.viewport(c,p,w,1080./z,overlays=False,tools=False,frm=scene_frame)
        E.finish(c)
        title=vec(RENDER_X+23.,13.)
        target=vec(RENDER_POP+122.,RENDER_TO)
        point=curved(t,1884,1901,(206.,157.),(171.,119.),(119.,78.),title,follow)
        if f>=1905:
            point=curved(t,1908,1939,title,(132.,51.),(180.,53.),target,soft)
            sel='Render Animation' if point[1]>=RENDER_TO-RENDER_PITCH*.5 else ''
            A.menu(c,RENDER_POP,24.5,RENDER_MENU,236.,sel,RENDER_PITCH)
        E.pointer(c,*point,.912,contact(t,1905)+contact(t,1963))
        E.finish(c)
    return Plan(p,gui,n=7,shutter=.4,graphics=2)
cut(1885,'Return to the Render menu')(send)
cut(1905,'Choose Render Animation')(send)

