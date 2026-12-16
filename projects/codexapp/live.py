"""Back to the actual in-app browser. Every change of pose comes from cursor coordinates.
The keyboard/touch version gets its own change request after this demonstration.
"""
from revision import *
SCRIPT='Try it right here.'
FOCUS=fit(MX,MY,.978,1538.,541.)
LEAVE=fit(MX,MY,485./282.)
THROUGH=fit(MX,MY,1.061,1411.,552.)
PRESENT=fit(MX,MY,1.493,1136.,551.)
TOUCH_SEND=fit(SEND[0]-374.,SEND[1],8.35,962.,537.)
def view_at(f,variant):
    # The perspective mark and the browser page are attached to the same optical anchor.
    if f<1154.:
        w=coast(f,1040.,1089.)
        return lenslock(LEAVE,FOCUS,w,MX,MY,.0,18.)
    v=ease(f,1154.,1184.,2.05)
    if f<1185.:return lenslock(FOCUS,THROUGH,v,MX,MY)
    k=coast(f,1185.,1314.)
    if variant==0:
        q=lenslock(THROUGH,PRESENT,k,MX,MY,-24.,-16.)
    elif variant==1:
        target=fit(MX,MY,1.516,1005.,553.)
        q=lenslock(THROUGH,target,coast(f,1185.,1268.),MX,MY,-41.,6.)
    else:
        q=lenslock(THROUGH,FULL,k,MX,MY,.0,-3.)
    leave=coast(f,1330.,1398.)
    return lenslock(q,FULL,leave,MX,MY)

def exit_tip(f):
    v=coast(f,1040.,1071.)
    return arc((.246,.39),(-1.41,.03),v,-.18,.06)
def tilt_uv(u,v,k=1.):
    return ((-14.-23*v)*k,(-11.+25.*u)*k,8.-19.*k+5.*(u-.246)*k)
def live_pose(u,v,k,cam,glow=.0,highlight=1.7):
    return Session(cam=cam,chat=3,tilt=tilt_uv(u,v,k),hover=k,pointer=(u,v),glow=glow,
                   sky=.723,phase=.23,flash=highlight,finish=4)
def site_cursor(cam,uv):
    z=282.*cam[2]
    p=point(cam,MX,MY)
    return p[0]+uv[0]*z,p[1]+uv[1]*z

def restore(scene,f,variant=0):
    q=scene.ui
    cam=view_at(f,variant)
    if f<1040.:
        unspool(scene,f)
        if f>1012.:
            x,y=site_cursor(LEAVE,(.246,.39))
            t=coast(f,1012.,1040.)
            q.pointer(x+43.*(1.-t),y+17.*(1.-t),83.,False,.0,smooth(f,1019.,1036.))
            scene.flush()
        return
    u,v=exit_tip(f)
    # Exact hit-test half width 236/282 in the working demonstration.
    k=1.-snap(f,1056.,1084.)
    follow=coast(f,1056.,1081.)
    session=live_pose(u*(1.-follow),v*(1.-follow),k,cam)
    x,y=site_cursor(cam,(u,v))
    unlock=coast(f,1049.,1086.)
    g=scene.draw.group(cam)
    scene.clear()
    q.sky(session.phase,session.sky)
    shell(g,session)
    browser(g,session)
    transcript(g,session)
    scene.flush()
    box0=box(cam,CUT,WEB,PW,PH)
    b=pair((-30.,-30.,1950.,1110.),box0,coast(f,1045.,1064.))
    scene.window=(mix(-30.,box0[0],unlock),*b[1:])
    cx,cy=point(cam,MX,MY)
    info=pose(k,282.*cam[2],cx,cy,rot=session.tilt,n=6,
              spin=-.31+.46*k+.14*session.pointer[1],focus=.253,shine=1.7,
              gesture=(.53*k,.0,*session.pointer),model=8,finish=4,wave=.25*k)
    scene.crystal(info)
    scene.window=REGION
    nav(g.group(CUT,WEB,clip=(CUT,WEB,PW,PH)),PW,smooth(f,1062.,1087.))
    scene.flush()
    return cam,x,y

APPROACH=.224
BOW=.076
TRACE=(134.,41.)
def seek(f,x,y):
    # The tip lifts beneath the final word, then meets the browser's real hit box.
    a=coast(f,1081.,1107.)
    if f<1108.:
        x,y=arc((x,y),(684.,706.),a,-27.,107.)
    else:
        end=site_cursor(THROUGH,(-.84,APPROACH))
        phase=ramp(f,1108.,1183.)
        x,y=arc((684.,706.),end,phase*phase*(1.68-.68*phase),-7.,-17.)
        x+=TRACE[0]*punch(f,1149.,38.,34.)
        y-=TRACE[1]*punch(f,1151.,35.,32.)
    return x,y,mix(83.,76.,a)

def enter(scene,f,variant=0):
    q=scene.ui
    if f<1040.:return restore(scene,f,variant)
    if f<1091.:
        cam,x,y=restore(scene,f,variant)
    else:
        cam=view_at(f,variant)
        x,y=site_cursor(FOCUS,(-1.41,.03))
        desktop(scene,live_pose(.0,.0,.0,cam))
    fringe=active(f,1093.,1158.,18.,23.)
    if fringe>0.:
        sharp=point(cam,MX,MY)
        # Shift focus to the preview and frost the underlying workspace around the phrase.
        scene.near((*sharp,533.,714.),fringe,64.,147.,rad=18.,fog=.59,wash=.09)
        if variant==1:
            q.tile(101.,343.,1204.,386.,140.,0xffffff,.82*fringe,blur=151.)
        if variant==2:
            q.tile(-671.,-211.,1908.,1491.,0.,0xfbfcff,.95*fringe,blur=155.)
    x,y,z=seek(f,x,y)
    ink=active(f,1100.,1162.,6.,7.)
    if ink>0.:
        message(q,SCRIPT,h=72.,alpha=ink,offset=28.*(1.-snap(f,1093.,1112.)))
    q.pointer(x,y,z)
    scene.flush()

def sweep(f):
    if f<1243.:
        t=1.-(1.-ramp(f,1183.,1243.))**1.83
        return arc((-.84,APPROACH),(.378,-.29),t,-.036,BOW)
    if f<1300.:
        t=coast(f,1243.,1300.)
        return arc((.378,-.29),(.216,.537),t,.296,.039)
    if f<1336.:
        t=coast(f,1300.,1336.)
        return arc((.216,.537),(-.443,.242),t,-.036,.091)
    t=coast(f,1336.,1385.)
    return arc((-.443,.242),(-1.619,.133),t,-.113,-.086)
def hover(scene,f,variant=0):
    if f<1183.:return enter(scene,f,variant)
    cam=view_at(f,variant)
    u,v=sweep(f)
    decay=coast(f,1352.,1376.)
    k=snap(f,1184.,1217.)*(1.-snap(f,1352.,1380.))
    x,y=site_cursor(cam,(u,v))
    u*=1.-decay;v*=1.-decay
    glow=sin(pi*ramp(f,1184.,1217.))*.81+sin(pi*ramp(f,1352.,1380.))*.327
    shine=align(f,1184.,1217.,-.65,1.7)
    session=live_pose(u,v,k,cam,glow,shine)
    desktop(scene,session)
    scene.ui.pointer(x,y,mix(76.,98.,sin(pi*ramp(f,1183.,1385.))))
    scene.flush()
def study_live(scene,f):hover(scene,f,scene.unit)
if __name__=='__main__':
    posebook(study_live,'play',[
        [1016,1038,1040,1048,1055,1060,1064,1071,1084],
        [1090,1098,1112,1138,1155,1168,1175,1183,1192],
        [1200,1218,1241,1268,1287,1300,1338,1355,1386]])
