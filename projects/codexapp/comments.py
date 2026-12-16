"""Commenting, then asking for that change in chat. The saved number carries the cut."""
from select_ui import *
BADGE=(MX-236.,MY-218.)
DRAFT=fit(216.,763.,5.86,963.,549.)
SUBMIT=fit(*SEND,8.35,962.,537.)
KEY_NOTE=(431,432,433,434,436,438,439,441,443,444,446,448,450,453,455,456,459,461,462,463,465,466,467)
KEY_DRAFT=(549,551,552,553,555,556,558,560,561,562,564)
KEY_TAP=(0,2,4,5,7,9,10,12,14,16,17,19,21)
def typing(txt,taps,f):
    n=sum(int(f+.5>=t)for t in taps)
    return txt[:n]
def glide_caret(f,a,b):
    if f<0. or f>b:return .0
    return smooth(f,a-3.,a+1.)*(1.-smooth(f,b-2.,b))
def note_state(f):
    select=select_state(f)
    open0=snap(f,394.,408.)
    enter=coast(f,397.,419.)
    zoom=ease(f,408.,437.,2.15)
    target=fit(NOTE_LEFT+125.,NOTE_TOP+22.,5.83,962.,536.)
    k=coast(f,429.,529.)
    target=lenslock(target,NOTE_CAM,k,NOTE_LEFT+125.,NOTE_TOP+22.)
    cam=lenslock(select.cam,target,zoom,NOTE_LEFT+125.,NOTE_TOP+22.,-18.,-7.)
    # Angular reveal from the numbered flag with a tiny optical settle.
    scale=.916+.084*arrive(f,397.,421.,.36)
    click=1.-smooth(f,407.,423.)
    x,y=point(select.cam,*TOUCH)
    dx,dy=arc((x,y),(x+34.,y+57.),enter,-5.,5.)
    typed=typing(NOTE_C,KEY_NOTE,f)
    caret=glide_caret(f,410.,529.)*(1.-.961*active(f,498.,507.,4.,5.))
    return replace(select,cam=cam,select=1.,badge=smooth(f,394.,401.),badgeXY=BADGE,
                   stamp=punch(f,402.,6.,8.)*.76+punch(f,530.,7.,6.)*.53,
                   note=smooth(f,396.,404.),noteX=NOTE_LEFT,noteY=NOTE_TOP,
                   noteZoom=scale,text=typed,caret=caret,cursor=(dx,dy,91.,punch(f,394.,5.,8.),click,False))
def sendview(f,cam):
    now=coast(f,558.,609.)
    typed=typing(TAG_C,KEY_DRAFT,f)
    caret=glide_caret(f,551.,605.)*(1.-.94*active(f,587.,595.,4.,5.))
    return Session(cam=cam,chat=1,comment=1.,draft=typed,focus=caret,
                   active=1.,select=1.,badge=1.,badgeXY=BADGE,send=punch(f,635.,5.,9.))
def marker_match(g):
    # The first figure in '1 comment', anchored by its visible em box.
    _,b,_=g.press.layout('text','1',-.011)
    _,full,_=g.press.layout('text','1 comment',-.011)
    return (CHIP_X+8.+36.+(b[2]-b[0])*7.35,
            COM[1]+13.2+15.5+(b[3]+b[1]-full[3]-full[1])*7.35)
def pedestal(f):
    return lenslock(DRAFT,fit(215.,763.,5.765,960.,542.),coast(f,554.,604.),*marker_static)
marker_static=(188.,724.7)

def match(scene,f):
    a=coast(f,529.,546.)
    q=scene.ui
    targetcam=pedestal(f)
    head=note_state(529.)
    target=replace(sendview(f,targetcam),labelAlpha=smooth(f,545.,551.))
    # Source and destination overlap briefly, the blue counter is held out of both plates.
    squeeze=snap(f,529.,546.)
    p0=point(head.cam,*BADGE)
    p1=point(targetcam,*marker_match(q))
    px,py=arc(p0,p1,a,-30.,-106.)
    if f<548.:
        desktop(scene,replace(head,badge=.0,note=.0,cursor=None))
        scene.keep('back')
    desktop(scene,target)
    if f<548.:
        slide=coast(f,531.,548.)
        x=mix(-453.,2528.,slide)
        scene.optics(3,(x,py,.0,.0),(-.19,133.,.0,.0),
                     (11.*slide,3.8*slide,.12*slide,.037*slide),(72.,.136,.0,.0),
                     (4.4*(1.-slide),.0,.0,.0),strength=1.-smooth(f,545.,548.))
    if f<545.:
        # The note collapses towards the saved point while the counter travels.
        wh=head.cam[2]*mix(1.,.538,squeeze)
        left=px+mix(17.*head.cam[2],.0,squeeze)
        width=wh*mix(344.,43.,ease(f,529.,541.))
        x,y=left,py-22.*wh
        r=21.9*wh
        fadeout=1.-coast(f,535.,544.)
        q.shadow(x,y,width,44.*wh,r,wh*.68,fadeout*.94)
        q.tile(x,y,width,44.*wh,r,SURFACE,fadeout)
        q.tile(x,y,width,44.*wh,r,0x151515,.066*fadeout,.88*wh)
        layer=q.group(x,y,wh,a=fadeout)
        layer.disc(26.,22.,14.,0xf2f2f3,1.-squeeze)
        layer.symbol('app-settings-slider',26.,22.,18.,0x161617,1.-squeeze)
        layer.text(NOTE_C,48.,22.,13.45,'text',FG,1.-smooth(f,529.,533.),track=-.004)
    if f<554.:
        end=coast(f,545.,554.)
        chroma=coast(f,544.,551.)
        r=12.*head.cam[2]*(1.+punch(f,530.,7.,6.)*.097)*(1.-.64*chroma)
        m=1.-end
        height=head.cam[2]
        q.disc(px,py+1.14*height,r,NIGHT,.23*(1.-chroma),blur=.32*r)
        q.disc(px,py,r+1.05*height,SURFACE,m)
        tint=blend(AZURE,0x1d63e6,.53*punch(f,530.,7.,6.))
        q.disc(px,py,r,tint,1.-chromafade(f))
        tone=blend(SURFACE,0x5c5c5e,chromafade(f))
        g=mix(1.14*r,14.7*targetcam[2],a)
        if f<551.:q.text('1',px,py,g,'display',tone,1.,track=.0,ax=.5)
        else:q.text('1',px,py,g,'text',tone,m,track=.0,ax=.5)
    scene.flush()
def chromafade(f):return smooth(f,547.,551.)
def send_cam(f):
    a=pedestal(f)
    b=fit(SEND[0]-374.,SEND[1],8.35,962.,537.)
    k=ease(f,602.,627.,2.02)
    return lensmove(a,b,k,ax=.0,ay=-7.)
SUBMIT_START=(1677.,930.)
def actions(scene,f):
    if f<394.:
        annotate(scene,f)
        return
    if f<529.:
        now=note_state(f)
        desktop(scene,now)
        # Background defocus from the actual control. Hold the flag, field and text sharp.
        focus=active(f,436.,524.,17.,5.)
        if focus>.0:
            x,y=point(now.cam,NOTE_LEFT+172.,NOTE_TOP+22.)
            scene.near((x-100.,y,2354.,274.),focus,118.,167.,rad=11.,fog=.012,wash=.09)
        return
    if f<554.:
        match(scene,f)
        return
    c=send_cam(f)
    data=replace(sendview(f,c),collapse=coast(f,589.,613.))
    desktop(scene,data)
    x,y=point(c,SEND[0]-374.,SEND[1])
    glide=coast(f,603.,632.)
    px,py=arc(SUBMIT_START,(1015.,612.),glide,-159.,73.)
    press=punch(f,635.,5.,9.)
    scene.ui.pointer(px,py,141.,False,press,smooth(f,603.,609.))
    scene.flush()
if __name__=='__main__':
    posebook(actions,'note',[
        [395,400,404,411,416,423,428,437,445],
        [455,467,501,529,532,535,538,541,544],
        [548,552,559,564,599,611,616,622,635]])
