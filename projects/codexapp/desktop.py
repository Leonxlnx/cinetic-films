"""Reconstruction of the desktop and built-in browser.

Geometry in layout pixels. The guide's canonical 1988 wide figure contains an
86–87 cqw wide application. Typography is optically sized in close-up.
"""
from layout import *
from dataclasses import dataclass,field,replace
DW,DH=1712.,916.
RAIL=70.
HEAD=53.
CUT=871.
BOTTOM=898.
WEB=109.
PW,PH=DW-CUT,DH-WEB
PX,PY=PW*.5,PH*.5+7.
MX,MY=CUT+PX,WEB+PY
CHIP_X=140.
CHIP_Y=719.
COM=(126.,696.,689.,159.,29.)
SEND=(776.,822.)
ANNOTATE=(CUT+213.,HEAD+28.)
NOTE_C='Make it bloom on hover.'
PHONE_C='On tap, too.'
TAG_C='Apply this.'
ADDRESS='127.0.0.1:4173'
ARROW=0x171719
ACCENT=0x3175cd
MUTED=0x727274
SUBTLE=0x8c8c8e
EDIT_G=0x268b4f
EDIT_R=0xc94840
DARK=0x242426
SELECTION=0x338bff
BOUNDARY=2
def boundary():
    return ((SELECTION,1.5,.031),(0x3a83f7,2.,.046),(0x277af1,2.4,.061))[BOUNDARY]

@dataclass
class Session:
    cam:tuple=field(default_factory=lambda:fit(DW*.5,DH*.5,.989))
    alpha:float=1.
    chat:int=0               # 0 idle, 1 drafting, 2 working, 3 hover, 4 tap draft, 5 tap working, 6 both
    cursor:tuple|None=None   # stage x,y, size, press, alpha, hand
    button:float=.0          # browser Annotate hover
    active:float=.0
    select:float=.0
    badge:float=.0
    badgeXY:tuple=(MX-234.,MY-212.)
    stamp:float=.0
    note:float=.0
    noteX:float=MX-67.
    noteY:float=MY-147.
    noteZoom:float=1.
    text:str=''
    caret:float=.0
    draft:str=''
    focus:float=.0
    comment:float=.0
    send:float=.0
    history:float=1.
    answer:float=1.
    changes:float=1.
    hover:float=.0
    pointer:tuple=(.0,.0)
    tilt:tuple=(0.,0.,8.)
    flash:float=-3.
    separation:float=.0
    markRadius:float=282.
    model:int=8
    finish:int=4
    markXY:tuple=(MX,MY)
    weight:float=0.
    stageNote:tuple|None=None
    header:float=1.
    width:float=PW
    clipBrowser:bool=True
    split:float=CUT
    sky:float=.67
    phase:float=.06
    glow:float=.0
    drop:float=.0
    messagePressure:tuple=(.0,.0)
    showTranscript:bool=True
    showComposer:bool=True
    composerLevel:float=1.
    control:float=1.
    accent:float=.0
    labelAlpha:float=1.
    collapse:float=.0
    hideSend:bool=False
    drawer:float=.0
    navTitle:float=1.

def shell(q,s):
    t=q.group(a=s.header)
    t.shadow(0,0,DW,DH,17.,z=2.3,a=.94)
    t.tile(0,0,DW,DH,17.,0xffffff)
    t.tile(0,0,DW,HEAD,17.,0xf4f4f4)
    t.tile(0,HEAD*.5,DW,HEAD*.5,0.,0xf4f4f4)
    t.tile(.0,HEAD-.73,DW,.73,.0,0xe5e5e5)
    t.tile(.0,HEAD,RAIL,DH-HEAD,17.,0xf1f1f1)
    t.tile(.0,HEAD,RAIL,DH-HEAD-20.,0.,0xf1f1f1)
    t.tile(20,DH-23,RAIL-20,23,0.,0xf1f1f1)
    t.tile(.0,.0,DW,DH,17.,0x171717,.065,.8)
    y=HEAD*.5
    for i,c in enumerate((0xff5f57,0xfebc2e,0x28c840)):
        x=22.5+i*21.
        t.disc(x,y,6.45,c)
        t.disc(x,y,6.45,0x232323,.13,.62)
    t.symbol('1/0',101.,y,19.,SUBTLE)
    t.symbol('1/1',133.,y,19.,0xb5b5b6)
    t.symbol('1/2',175.+314.*s.drawer,y,20.,0x272729)
    t.text('Aster identity',196.+314.*s.drawer,y,15.2,ink=0x202021,track=-.011)
    t.symbol('1/3',329.+314.*s.drawer,y,18.,0x4a4a4a)
    tx=s.split+3.
    tabw=min(367.,s.width-98.)
    t.tile(tx,6.5,tabw,HEAD-13.,12.,SURFACE)
    t.tile(tx,6.5,tabw,HEAD-13.,12.,0x161616,.065,.85)
    t.symbol('1/4',tx+23.,y,16.,0x565656)
    t.text('Browser',tx+40.,y,15.5,ink=0x252525)
    t.symbol('1/5',tx+tabw+22.,y,18.,0x757576)
    t.symbol('1/6',DW-31.,y,19.,0x39393a)
    rx=RAIL*.5
    t.tile(9.,65.,52.,52.,15.,0xe0e0e0)
    for i,k in enumerate(('nav-codex','nav-pin','1/7','nav-folder','1/9')):
        y=91.+i*60.+(12. if i==4 else .0)
        t.symbol(k,rx,y,28.,0x242424 if i==0 else 0x777777)
    t.tile(11.,301.,48.,1.,.0,0xe0e0e0)
    t.disc(rx,DH-39.,17.,0xccd9f9)
    t.text('A',rx,DH-39.,15.4,'display',ink=0x22386a,ax=.5)
    t.tile(s.split-.84,HEAD,.84,DH-HEAD,.0,0xe8e8e8)
def browser(q,s):
    g=q.group(s.split,HEAD,a=s.header)
    mid=(WEB-HEAD)*.5
    width=s.width
    line=(3.,1.,2.,.0)
    bar=0xffffff
    stroke=0xe6e6e8
    rim=0x1f1f20
    g.tile(0,.0,width,WEB-HEAD,.0,0xfdfdfe)
    h=35.5
    y=mid-h*.5
    for l,w in ((12.,112.),(151.,124.),(288.,width-300. if width>530. else .0)):
        if w<10.:continue
        g.tile(l,y+1.5,w,h,18.,NIGHT,.046,blur=4.5)
        g.tile(l,y,w,h,18.,bar)
        g.tile(l,y,w,h,18.,stroke,.91,.89)
    g.symbol('2/0',34.,mid,17.2,0x252526)
    g.symbol('2/1',64.,mid,17.2,0xa9a9aa)
    g.tile(80.,mid-8.,.85,16.,0.,0xe6e6e7)
    g.symbol('2/2',101.7,mid,17.2,0x343435)
    cx,cy=213.,mid
    hot=s.button
    k=s.active
    if hot>0.:g.tile(151.,y,124.,h,18.,0xeef1f4,hot)
    if k>0.:
        g.tile(151.,y,124.,h,18.,0xeaf2ff,k)
        g.tile(148.2,y-2.8,129.6,h+5.6,22.,SELECTION,k,1.52)
    c=blend(rim,0x1767c1,k)
    label='Annotate'
    g.symbol('2/3',177.5,cy,20.,c)
    g.text(label,194.,cy,15.,'display',c,track=-.015)
    if width>530.:
        x=(288.+width-12.)*.5
        g.symbol('2/4',x-72.,cy,16.3,0x78787a)
        g.text(ADDRESS,x+5.,cy,14.4,'text',0x424245,ax=.5,track=-.009)
    g.tile(.0,WEB-HEAD-.8,width,.8,.0,0xe6e6e7)
def bubble_size(g,txt,r=20.,right=815.):
    track=-.009 if txt==PHONE_C else -.008
    width=g.press.measure(txt,16.,'text',track)[0]+1.84*r
    return right-width,width
def userbubble(g,txt,y,r=20.,a=1.,pressure=(.0,.0)):
    # The outgoing text does not move on key-down. Only the shoulders compress.
    l,w=bubble_size(g,txt,r)
    width,lift=pressure
    g.tile(l-width,y+lift,w+2.*width,r*2.35-2.*lift,r-.6*lift,0xf1f1f2,a)
    g.text(txt,l+r*.92,y+r*1.16,16.,'text',FG,a,track=(-.009 if txt==PHONE_C else -.008))
def label(g,x,y,w,a=1.):
    g.tile(x,y,w,31.,15.5,SURFACE,a)
    g.tile(x,y,w,31.,15.5,0x181818,.089*a,.96)
    g.symbol('1/10',x+21.,y+15.5,17.,0x66666a,a)
    g.text('1 comment',x+36.,y+15.5,14.7,'text',0x5c5c5e,a,track=-.011)
def composer(g,s):
    x,y,w,h,r=COM
    w-=374.*s.collapse
    centre=(SEND[0]-374.*s.collapse,SEND[1])
    use=s.chat in (1,4)
    chip=s.comment
    off=33.*(1.-chip)
    y+=off;h-=off
    g.shadow(x,y,w,h,r,.76,.62)
    g.tile(x,y,w,h,r,SURFACE)
    g.tile(x,y,w,h,r,0x171717,.086,.89)
    if chip>.0:label(g,CHIP_X+8.,y+15.-1.8*chip,133.,chip*s.labelAlpha)
    left=x+24.
    # Preserve the text baseline when adding the annotation pill.
    ref='Ask for follow-up changes'
    msg=s.draft if use else ''
    yy=773.-7.*(1.-chip)
    if msg:
        fulltext=PHONE_C if s.chat==4 else TAG_C
        ext=g.press.layout('text',fulltext,-.009)[1]
        left0=left-ext[0]*17.35
        top0=yy-(ext[1]+ext[3])*8.675
        b=g.text(msg,left0,top0,17.35,'text',FG,track=-.009,ax=None,ay=None)
        cursorX=left0+g.press.width(msg,17.35,'text',-.009)+.92
    else:
        g.text(ref,left,yy,16.7,'text',blend(0x8b8b8d,0x484952,s.accent),(s.labelAlpha if s.chat==4 else .0) if use else 1.,track=-.008)
        cursorX=left
    if s.focus>.0:g.tile(cursorX,yy-10.2,1.72,21.,.55,0x2783f8,s.focus)
    yy=SEND[1]
    g=g.group(a=s.control)
    g.symbol('1/14',x+32.,yy,20.,0x5c5c60)
    # The current guide's version selector is outside the foreground crop.
    g.text('Medium',x+66.,yy,15.4,'text',0x66666a,track=-.009)
    g.symbol('1/15',x+140.,yy,15.6,0x78787a)
    g.symbol('app-mic',centre[0]-49.,yy,20.,0x66666a)
    press=s.send
    if not s.hideSend:g.disc(*centre,18.3*(1.-press*.121),ARROW,1. if msg else .83)
    if not s.hideSend:g.symbol('arrow-up',*centre,21.2*(1.-press*.121),SURFACE)
    g=g.group(a=1.-s.accent)
    g.symbol('1/16',x+19.,877.,17.,0x808085)
    g.text('Work locally',x+37.,877.,14.6,'text',0x818185,track=-.008)
    g.symbol('1/17',x+136.,877.,14.,0x828284)
def changebar(g,x,y,w=680.,z=1.,a=1.,values=(10,0,6,0),undo=True):
    # File names and +/- totals refer to the included, executable page.
    k=g.group(x,y,z,a=a)
    p,m,u,v=values
    width=w/z
    h=133.
    k.tile(0,0,width,h,16.,0xf4f4f5)
    cols=[(0.,'2 files changed',p+u,m+v),(47.,'src/motion.js',p,m),(89.,'src/aster.css',u,v)]
    for i,(l,cnt,green,red)in enumerate(cols):
        if i:k.tile(.0,l,width,.76,.0,0xe4e4e6)
        cy=l+(23.5 if i==0 else 21.3)
        face='display'if i==0 else 'text'
        x0=20.
        b=k.text(cnt,x0,cy,15.7,face,FG,track=-.011)
        x1=b[2]+9.
        b=k.text('+'+str(green),x1,cy,15.65,'text',EDIT_G,track=-.013)
        x1=b[2]+8.
        if red:k.text('−'+str(red),x1,cy,15.65,'text',EDIT_R,track=-.013)
    if undo:k.text('Undo',width-19.,23.5,15.,'text',0x3c3c3e,ax=1.,track=-.011)
def transcript(q,s):
    current=s.chat
    g=q.group(clip=(RAIL,HEAD,CUT-RAIL,DH-HEAD),a=s.header)
    h=g.group(a=s.history)
    if current<2:
        userbubble(h,'Open the Aster site.',137.)
        h.text('I opened the site in the built-in browser.',126.,256.,16.8,track=-.006)
        h.text(ADDRESS,126.,295.,15.65,'mono',0x316da9,track=.0)
    elif current in (2,3,4):
        label(h,682.,139.,132.)
        userbubble(h,TAG_C,184.)
        if current==2:
            h.text('Working',126.,291.,16.5,'display',0x5f5f63)
        else:
            h.text('The mark now blooms on hover.',126.,302.,16.7,'text',FG,s.answer,track=-.008)
            changebar(h,126.,354.,689.,a=s.changes)
    else:
        userbubble(h,PHONE_C,171.,pressure=s.messagePressure)
        if current==5:
            h.text('Working',126.,290.,16.5,'display',0x5f5f63)
        else:
            h.text('Tap once to open it. Tap again to close.',126.,302.,16.7,'text',FG,s.answer,track=-.008)
            changebar(h,126.,354.,689.,a=s.changes,values=(8,0,5,0))
    if s.showComposer:composer(g.group(a=s.composerLevel),s)

def nav(g,w,a=1.,night=.0):
    c=blend(0x171b26,0xffffff,night)
    sec=blend(0x565e72,0xc0cef1,night)
    g.text('Aster',37.,45.,25.,'semi',c,a,track=-.035)
    if w<511.:
        for i in range(2):g.tile(w-54.,40.+i*8.,19.,1.55,.7,c,a)
        return
    g.text('Symbol',w-246.,45.,14.4,'display',c,a,track=-.014)
    g.text('Type',w-156.,45.,14.4,'text',sec,a,track=-.013)
    g.text('Color',w-77.,45.,14.4,'text',sec,a,track=-.013)
    g.tile(w-246.,59.,49.,1.27,.5,c,a*.98)

def plate(g,s,a):
    # The guide's white comment control, 344 × 44 with a 28-unit settings button.
    g.shadow(0,0,344.,44.,21.9,.68,.94*a)
    g.tile(0,0,344.,44.,21.9,SURFACE,a)
    g.tile(0,0,344.,44.,21.9,0x151515,.066*a,.88)
    g.disc(26.,22.,14.,0xf2f2f3,a)
    g.symbol('app-settings-slider',26.,22.,18.,0x161617,a)
    if s.text:
        ext=g.press.layout('text',NOTE_C,-.004)[1]
        x=48.-ext[0]*13.45
        y=22.-(ext[1]+ext[3])*6.725
        b=g.text(s.text,x,y,13.45,'text',FG,a,track=-.004,ax=None,ay=None)
        left=x+g.press.width(s.text,13.45,'text',-.004)+.62
    else:
        g.text('Describe these changes…',48.,22.,13.,'text',0xbababc,a,track=-.008)
        left=48.
    if s.caret>0.:g.tile(left,14.4,1.3,15.2,.39,AZURE,a*s.caret)
def flag(g,x,y,h=23.,a=1.,hot=.0):
    r=.5*h
    g.disc(x,y+1.14,r,NIGHT,.23*a,blur=.16*h)
    g.disc(x,y,r+1.05,SURFACE,a)
    g.disc(x,y,r,blend(AZURE,0x1d63e6,hot),a)
    g.text('1',x,y,h*.57,'display',SURFACE,a,track=.0,ax=.5)
def selection(g,s):
    if s.select>0.:
        x,y=s.markXY
        edge,width,tone=boundary()
        g.tile(x-236.,y-218.,472.,436.,.0,edge,tone*s.select)
        g.tile(x-236.,y-218.,472.,436.,.0,edge,s.select,width)
    if s.badge>0.:
        flag(g,*s.badgeXY,24.*(1.+s.stamp*.183),s.badge,s.stamp)
    if s.note>0.:
        left,top=s.noteX,s.noteY
        nested=g.group(left,top,s.noteZoom)
        plate(nested,s,s.note)
def page(scene,g,s):
    scale=g.z
    cx,cy=g.at(*s.markXY)
    k=s.hover
    pose0=pose(k,s.markRadius*scale,cx,cy,rot=s.tilt,n=6,spin=-.31+.46*k+.14*s.pointer[1],focus=.253,shine=s.flash,night=s.weight,gesture=(.53*k,s.separation,*s.pointer),model=s.model,finish=s.finish,wave=.25*k,bump=s.glow)
    scene.flush()
    prior=scene.window
    scene.window=box(g.cam,s.split,WEB,s.width,PH) if s.clipBrowser else REGION
    left,top,right,bottom=scene.window
    if left<1920. and top<1080. and right>.0 and bottom>.0:
        scene.crystal(pose0)
    scene.window=prior
    nav(g.group(s.split,WEB,clip=(s.split,WEB,s.width,PH)),s.width,s.header,s.weight)
    selection(g,s)
    scene.flush()
def desktop(scene,s):
    scene.clear()
    d=scene.draw
    scene.ui.sky(s.phase,s.sky)
    g=d.group(s.cam,alpha=s.alpha)
    shell(g,s)
    browser(g,s)
    if s.showTranscript:transcript(g,s)
    if s.drawer>.0:
        from drawer import sidebar
        sidebar(g,s.drawer,s.navTitle)
    page(scene,g,s)
    if s.cursor:
        x,y,size,i,a,hand=s.cursor
        scene.ui.pointer(x,y,size,hand,i,a)
        scene.flush()
def views():
    wide=fit(DW*.5,DH*.5,.989)
    med=fit(*ANNOTATE,4.42)
    anchor=fit(MX-54.,MY-24.,1.97)
    click=Session(cam=fit(MX-62.,MY-43.,1.7),active=1.,select=1.,badge=1.,note=1.,cursor=(1042.,533.,74.,.0,1.,False))
    target=fit(click.noteX+126.,click.noteY+22.,5.36)
    return [
        Session(cam=wide),
        Session(cam=med,button=1.,cursor=(1045.,589.,114.,.0,1.,False)),
        Session(cam=anchor,active=1.,select=1.,cursor=(873.,475.,85.,.0,1.,False)),
        click,
        replace(click,cam=target,text=NOTE_C,caret=1.,cursor=None),
        Session(cam=fit(293.,765.,3.59),chat=1,comment=1.,draft=TAG_C,focus=1.),
        Session(cam=fit(*SEND,6.6),chat=1,comment=1.,draft=TAG_C,cursor=(987.,606.,137.,.5,1.,False)),
        Session(cam=fit(318.,345.,3.96),chat=3),
        Session(cam=fit(MX,MY,1.21),chat=3,tilt=(-18.,-12.,-11.),pointer=(-.19,.25),hover=1.,markRadius=305.,cursor=(919.,632.,85.,.0,1.,False)),
    ]
class TestApp(Editing):
    def stage(self,t):desktop(self,self.fields)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=624)
    p.add_argument('--key',default='desktop')
    args=p.parse_args()
    lens=TestApp(args.width,1.55)
    pack=views()
    for i in range(3):sheet(lens,[(str(k),pack[k]) for k in range(i*3,i*3+3)],args.key+str(i),cols=1)
