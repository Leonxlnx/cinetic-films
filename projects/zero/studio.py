"""Preview, selection, the directed change, and the sample publish workflow."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from stage import *
from interface import header,chat,press
from controls import selection,inspector,deploy
from site_art import View,hud
from pack import pose_for
from motion import curve
from construction import plate_pose

FULL=View(1120.,714.)
DETAIL=View(584.,544.)
SCALE=4./3.
DETAIL_Z=2.55
DETAIL_BOX=(320.*DETAIL_Z,1080.-DETAIL.h*DETAIL_Z,DETAIL.w*DETAIL_Z,DETAIL.h*DETAIL_Z)
FULL_BOX=(320.*SCALE,96.*SCALE,FULL.w*SCALE,FULL.h*SCALE)
PUBLISH_Z=2.46
PUBLISH_X=1920.-1440.*PUBLISH_Z
# Retain the pointer tip on the same display pixel through the change of scale.
PUBLISH_TOUCH=(1384.,30.)
POST=((PUBLISH_TOUCH[0]*SCALE-PUBLISH_X)/PUBLISH_Z,PUBLISH_TOUCH[1]*SCALE/PUBLISH_Z)
PUBLISH_BOX=(PUBLISH_X+320.*PUBLISH_Z,96.*PUBLISH_Z,FULL.w*PUBLISH_Z,FULL.h*PUBLISH_Z)
PLAY_DOWN=801
EDIT_DOWN=948
CHOOSE=994
DETAIL_AT=1009
APPLY=1182
TO_PLATE=1192
NEW_VERSION=1416
PUBLISH=1648
PREVIEW_CARD=1650
APPLY_PUBLISH=1710
GO=1855

def overlay(c,box,view,phase,version='play',show=1.,hot=0.,tap=0.,playing=False,chosen=0.,hover=0.,tools=0.,value=None):
    x,y,w,h=box
    with move(c,x,y,w/view.w):
        cut(c,0.,0.,view.w,view.h)
        hud(c,view,phase,version=version,spinning=True,amount=show,hot=hot,tap=tap,playing=playing,value=value,shading=False)
        if max(chosen,hover)>.001:selection(c,view,hover,chosen,tools)

def first_growth(f):
    return curve(f,(709.,.21),(801.,.21),(816.,.262),(851.,.598),(888.,.823),(928.,1.))

def before_edit(f,view=FULL):
    t=(f-610.)/60.
    yaw=.16+.16*(f-713.)/60.
    return pose_for(first_growth(f),t,yaw,view.w/view.h)

def revised_phase(f):
    return curve(f,(1365.,0.),(1381.,.049),(1407.,.195),(1416.,.21),
                 (1431.,.232),(1459.,.619),(1483.,.858),
                 (1498.,.907),(1514.,.893),(1547.,.518),(1564.,.451),(1582.,.466))

def edited_pose(f):
    t=(f-1110.)/60.
    return pose_for(revised_phase(f-3.),t,.16+.16*t,FULL.w/FULL.h)

def reveal_preview(stage):
    f=stage.f;c=stage.c
    from_pose=plate_pose(f)
    to_pose=before_edit(f)
    outer=curve(f,(643.,0.),(657.,.196),(680.,.863),(699.,1.))
    show=curve(f,(679.,0.),(691.,.38),(711.,1.))
    x=outer*FULL_BOX[0]
    y=curve(f,(648.,0.),(677.,103.),(697.,FULL_BOX[1]))
    area=(x,y,1920.-x,1080.-y)
    # The toolbar and conversation settle at their actual edges. Nothing
    # is peeping through the paper at the start of the impression.
    top=smooth(660.,682.,f)
    side=smooth(665.,684.,f)
    if top>.001:
        with move(c,0.,y-FULL_BOX[1],SCALE,alpha=top,bounds=rect(0.,0.,1920.,133.)):
            header(c)
    if side>.001:
        with move(c,x-FULL_BOX[0],0.,SCALE,alpha=side,bounds=rect(0.,0.,443.,1080.)):
            chat(c,stage=0,fade=show)
    kwargs={k:interp(getattr(from_pose,k),getattr(to_pose,k),outer) for k in ('open','yaw','elev','field','target','cx','cy','focal','aperture')}
    p=Pose(time=interp(from_pose.time,to_pose.time,outer),**kwargs)
    if f<699.:
        if stage.variant=='B':
            region=curve(f,(643.,.001),(655.,.043),(672.,.273),(694.,.573),(699.,.622))
            p.paper=1.-smooth(643.,658.,f)
            p.window=(region,.394*bell(677.,14.,f),f*.094,.00138*bell(674.,16.,f))
        else:
            def pressure(t):
                return curve(t,(643.,-.014),(652.,.089),(663.,.368),(678.,.749),(691.,.996),(699.,1.053))
            p.develop=(pressure(f),pressure(f+.5)-pressure(f-.5),1.,0.)
            p.ink=(0.,0.,1.,0.)
    p.dusk=show
    stage.specimen(p,area)
    if show>.001:
        overlay(c,area,View(area[2]/SCALE,area[3]/SCALE),p.open,show=show)

def wide(stage):
    f=stage.f;c=stage.c
    latest=stage.frame>=NEW_VERSION
    p=edited_pose(f) if latest else before_edit(f)
    p.dusk=1.
    stage.specimen(p,FULL_BOX,path=edited_pose if latest else before_edit)
    edit=0. if latest else smooth(946.,951.,f)
    with move(c,0.,0.,SCALE):
        header(c,edit=edit,editTouch=press(f,EDIT_DOWN),edHover=smooth(931.,945.,f),
               pubTouch=press(f,PUBLISH),pubHover=smooth(1624.,1637.,f) if latest else 0.)
        chat(c,stage=int(latest))
    if not latest:
        overlay(c,FULL_BOX,FULL,p.open,hot=smooth(784.,797.,f)*(1.-smooth(810.,827.,f)),
                tap=press(f,PLAY_DOWN),playing=PLAY_DOWN+2<=stage.frame<928,
                hover=smooth(975.,986.,f),chosen=smooth(993.,998.,f),tools=smooth(996.,1009.,f))
    else:
        from site_art import intro,slider
        x,y,w,h=FULL_BOX
        with move(c,x,y,SCALE):
            cut(c,0.,0.,FULL.w,FULL.h)
            intro(c,FULL)
            def rail_at(t):
                slider(c,FULL,revised_phase(t),1.-smooth(1570.,1597.,t),1.-smooth(1564.,1577.,t),
                       value=revised_phase(stage.frame))
            stage.layer(rect(310.,549.,500.,164.),rail_at)
    def cursor_at(f):
        if 750.<=f<825.:
            x=curve(f,(750.,1008.,-1.),(768.,948.),(785.,893.),(801.,888.),(825.,892.))
            y=curve(f,(750.,824.,-1.),(768.,787.),(785.,751.),(800.,745.),(825.,750.))
            return x,y,1.35,'hand' if stage.frame>=780 else 'arrow',smooth(750.,766.,f)*(1.-smooth(808.,825.,f)),press(f,PLAY_DOWN)
        elif 913.<=f<961.:
            x=curve(f,(913.,460.),(928.,394.),(944.,371.),(961.,365.))
            y=curve(f,(913.,134.),(928.,83.),(940.,74.),(961.,70.))
            return x,y,1.31,'hand' if stage.frame>=928 else 'arrow',smooth(913.,930.,f)*(1.-smooth(951.,961.,f)),press(f,EDIT_DOWN)
        elif 962.<=f<DETAIL_AT:
            x=curve(f,(962.,925.),(979.,900.),(994.,885.),(1010.,883.))
            y=curve(f,(962.,688.),(979.,733.),(994.,747.),(1010.,746.))
            return x,y,1.2,'select',smooth(962.,977.,f),press(f,CHOOSE)
        elif NEW_VERSION<=f<1608.:
            x=320.+FULL.dot(revised_phase(f))
            y=96.+FULL.base+curve(f,(1416.,1.),(1459.,-1.),(1494.,3.),(1562.,-.75),(1589.,3.),(1608.,11.))
            return x,y,1.33,'hand',1.-smooth(1577.,1600.,f),1.-smooth(1564.,1577.,f)
        elif 1608.<=f<PREVIEW_CARD:
            x=curve(f,(1608.,1330.),(1621.,1369.),(1635.,1381.),(1648.,PUBLISH_TOUCH[0]))
            y=curve(f,(1608.,73.),(1622.,41.),(1637.,31.),(1648.,PUBLISH_TOUCH[1]))
            return x,y,1.27,'hand' if stage.frame>=1621 else 'arrow',smooth(1608.,1624.,f),press(f,PUBLISH)

    with move(c,0.,0.,SCALE):stage.cursor(cursor_at)

def detail(stage):
    f=stage.f;c=stage.c
    p=before_edit(f,DETAIL)
    p.dusk=1.
    stage.specimen(p,DETAIL_BOX)
    with move(c,0.,0.,DETAIL_Z):
        inspector(c,f,1080./DETAIL_Z)
    overlay(c,DETAIL_BOX,DETAIL,1.,chosen=1.,tools=1.)
    def cursor_at(f):
        if f<=1047.:
            return 615.-.68*(f-DETAIL_AT),373.+.06*(f-DETAIL_AT),1.18,'select',1.-smooth(1028.,1047.,f)
        if f>=1129.:
            x=curve(f,(1129.,305.),(1149.,271.),(1172.,261.),(1192.,259.))
            y=curve(f,(1129.,337.),(1149.,362.),(1172.,382.),(1192.,381.))
            return x,y,1.08,'hand' if stage.frame>=1152 else 'arrow',smooth(1129.,1143.,f)*(1.-smooth(1184.,1192.,f)),press(f,APPLY)

    with move(c,0.,0.,DETAIL_Z):stage.cursor(cursor_at)

def site_thumbnail(stage):
    if getattr(stage,'thumbnail',None) is None:
        w=312;h=207
        pose=pose_for(.21,.16,.17,w/h)
        f=stage.garden.show(pose,(0,0,w,h))
        raw=np.frombuffer(f.read(viewport=(0,stage.height-h,w,h),components=4,alignment=1),np.uint8).reshape((h,w,4))
        image=sk.Image.fromarray(np.ascontiguousarray(raw[::-1]),colorType=sk.ColorType.kRGBA_8888_ColorType)
        surface=sk.Surface(w,h)
        c=surface.getCanvas();c.drawImage(image,0,0)
        v=View(1040.,690.)
        with move(c,0.,0.,.3):hud(c,v,.21)
        stage.thumbnail=surface.makeImageSnapshot()
    return stage.thumbnail

def publish_controls(stage):
    c=stage.c;f=stage.f
    p=edited_pose(f)
    p.dusk=1.
    stage.specimen(p,PUBLISH_BOX)
    overlay(c,PUBLISH_BOX,FULL,p.open,'slider')
    thumb=site_thumbnail(stage)
    busy=1710<=stage.frame<1796
    with move(c,PUBLISH_X,0.,PUBLISH_Z):
        header(c,pub=(f-1707.)/67. if busy else 0.,pubTouch=press(f,PUBLISH),changes=stage.frame<1796)
        deploy(c,f,thumb)
    def cursor_at(f):
        if f<1730.:
            x=curve(f,(1650.,POST[0]),(1664.,1400.),(1687.,1355.),(1706.,1326.),(1729.,1321.))
            y=curve(f,(1650.,POST[1]),(1664.,58.),(1687.,313.),(1706.,359.),(1729.,366.))
            hand=stage.frame<1656 or stage.frame>=1695
            return x,y,.997,'hand' if hand else 'arrow',1.-smooth(1715.,1730.,f),press(f,APPLY_PUBLISH)
        elif 1801.<=f<1870.:
            x=curve(f,(1801.,1228.),(1819.,1198.),(1847.,1144.),(1870.,1142.))
            y=curve(f,(1801.,259.),(1821.,330.),(1847.,361.),(1870.,361.))
            return x,y,.997,'hand' if stage.frame>=1829 else 'arrow',smooth(1801.,1814.,f)*(1.-smooth(1858.,1870.,f)),press(f,GO)
    with move(c,PUBLISH_X,0.,PUBLISH_Z):stage.cursor(cursor_at)


def published_window(f):
    """The actual 104 by 69 thumbnail becoming a new 390 by 844 view."""
    from experience import MOBILE_W
    startw=104.*PUBLISH_Z
    starth=69.*PUBLISH_Z
    x=PUBLISH_X+(1042.+15.+52.)*PUBLISH_Z
    y=(44.+45.+34.5)*PUBLISH_Z
    field=curve(f,(1859.,0.),(1866.,.129),(1876.,.828),(1884.,1.))
    travel=curve(f,(1859.,0.),(1868.,.101),(1878.,.916),(1884.,1.))
    widen=curve(f,(1859.,0.),(1864.,.013),(1871.,.51),(1879.,.978),(1884.,1.))
    rise=curve(f,(1859.,0.),(1865.,.077),(1875.,.736),(1881.,.966),(1884.,1.))
    w=interp(startw,MOBILE_W,widen)
    h=interp(starth,1080.,rise)
    x=interp(x,960.,travel)-11.2*bell(1874.,5.2,f)*travel*(1.-travel)
    y=interp(y,540.,rise)
    start=pose_for(.21,.16,.17,104./69.)
    end=pose_for(.21,0.,.16,MOBILE_W/1080.)
    # Match the projected size of the flower, independent of the unequal
    # changes in width and height. The environment is exposed as it grows.
    p=end
    p.time=interp(start.time,0.,field)
    p.yaw=interp(start.yaw,.16,field)
    p.cy=interp(start.cy,.442,field)
    p.field=h/interp(starth/start.field,1080./end.field,field)
    p.dusk=1.
    return (x-.5*w,y-.5*h,w,h),p

def moving_slab(points,left,right,aa):
    """Arrival and departure time within one sampled screen coordinate."""
    first=np.zeros_like(points,dtype=np.float32)
    last=np.ones_like(points,dtype=np.float32)
    for side,(a,b) in ((1.,left),(-1.,right)):
        span=abs(b-a)+2.*aa
        if side*(b-a)>=0.:
            np.minimum(last,(side*(points-a)+aa)/span,out=last)
        else:
            np.maximum(first,(side*(a-points)+aa)/span,out=first)
    return first,last

def edge_coverage(room,left,right,top,bottom,aa,radius,origin,pixels,ratio):
    """Integrate all advancing edges together, including the corners.

    The interval between slab intersections has the exposure of the
    moving viewport. At an expanding or sliding corner both axes share
    a time, so two independently blurred masks would have the wrong tail.
    """
    x,y,w,h=room
    sx=(np.arange(pixels.shape[1],dtype=np.float32)+origin[0]+.5)/ratio
    sy=(np.arange(pixels.shape[0],dtype=np.float32)+origin[1]+.5)/ratio
    enter_x,exit_x=moving_slab(sx,left,right,aa)
    enter_y,exit_y=moving_slab(sy,top,bottom,aa)
    matte=np.minimum(exit_y[:,None],exit_x[None,:])-np.maximum(enter_y[:,None],enter_x[None,:])
    np.maximum(matte,0.,out=matte)
    # Round off the corners of the small production thumbnail. Its radius
    # is already zero by the time the large viewport reaches the frame.
    if radius>.01:
        radius=max(radius,.5/ratio)
        dx=np.maximum(0.,np.abs(sx-x-.5*w)-.5*w+radius)
        dy=np.maximum(0.,np.abs(sy-y-.5*h)-.5*h+radius)
        corner=1.-np.maximum(0.,np.hypot(dx[None,:],dy[:,None])-radius)*ratio
        np.minimum(matte,np.maximum(0.,corner),out=matte)
    return matte

def extend_site(stage):
    c=stage.c;f=stage.f
    left,top,right,bottom=[],[],[],[]
    half=.5*.261 if stage.surface_times else 0.
    for t in (f-half,f+half):
        (u,v,a,b),_=published_window(t)
        left.append(u);right.append(u+a)
        top.append(v);bottom.append(v+b)
    aa=.51/stage.ratio
    x=min(left)-aa;y=min(top)-aa
    w=max(right)+aa-x;h=max(bottom)+aa-y
    room=(x,y,w,h)
    def fitted(t):
        (u,v,a,b),p=published_window(t)
        p.cx=(u+a*p.cx-x)/w
        p.cy=(v+b*p.cy-y)/h
        p.field*=h/b
        return p
    def lettering(t):
        (u,v,a,b),_=published_window(t)
        small=1.-smooth(1859.,1865.,t)
        wide=smooth(1873.,1884.,t)
        if small>.001:
            with move(c,u,v,a/1040.):
                hud(c,View(1040.,1040.*b/a),.21,amount=small,shading=False)
        if wide>.001:
            with move(c,u,v,a/390.):
                hud(c,View(390.,390.*b/a),.21,amount=wide,shading=False)
    radius=4.*PUBLISH_Z*(1.-smooth(1859.,1876.,f))
    s=stage.ratio
    x0=max(0,math.floor(x*s));x1=min(stage.width,math.ceil((x+w)*s))
    y0=max(0,math.floor(y*s));y1=min(stage.height,math.ceil((y+h)*s))
    patch=stage.buf[y0:y1,x0:x1]
    clean=patch.copy()
    stage.specimen(fitted(f),room,path=fitted)
    if f<1865.5 or f>1872.5:stage.layer(rect(*room),lettering,9)
    matte=edge_coverage(room,left,right,top,bottom,aa,radius,(x0,y0),patch,s)
    cv.blendLinear(patch,clean,matte,1.-matte,dst=patch)

def publish(stage):
    f=stage.f
    alt=stage.variant=='B'
    lift=smooth(1863.,1885.,f) if alt else smooth(1858.,1871.,f)
    if lift<.99999:
        publish_controls(stage)
        if lift>.001:panel(stage.c,0.,0.,1920.,1080.,WHITE,a=lift)
    if not alt and f>=1858.5:extend_site(stage)

def workshop(stage):
    k=stage.frame
    if k<713:return reveal_preview(stage)
    if k<DETAIL_AT:return wide(stage)
    if k<TO_PLATE:return detail(stage)
    if k<NEW_VERSION:
        from transport import draw
        return draw(stage)
    if k<PREVIEW_CARD:return wide(stage)
    return publish(stage)
