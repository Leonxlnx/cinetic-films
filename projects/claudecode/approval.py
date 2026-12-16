"""Review the actual one-line edit inside the reconstructed permission flow."""
from files import *
import turn

# Coordinates in the terminal's 1512 px permission surface.
LEFT=204.
TOP=123.
WIDE=1512.
STEP=18.113207547
TEXT=30.
LAV='AFB8FC'
PALE='DEDDD5'
QUIET='999896'
RULE='535351'
DARK='1B1B1A'
BORDER='3A3A39'
OFFER='Do you want to make this edit to waveform.js?'
CHOICE=1109
WINDOW=.221

class Vote(NamedTuple):
    falloff: float
    lens: float
    rise: float
    start: float

VOTE=Vote(.29,4.2,.53,1049.)
INHERITED=(.0,.0)

def answer_lens(c,t):
    # Keep one focus plane over the terminal and the printed edit. As soon
    # as the row moves off that surface it enters focus in its own right.
    departure=1.-ramp(CHOICE,1122.,t)
    if departure>.0:
        pick=wind(VOTE.start,1103.,t,.49,2.52)
        focus=wind(986.,1089.,t,.65,2.37)
        c.lens((.0,1.,476.+65.*focus-26.*pick,(5.3+3.1*focus+VOTE.lens*pick)*departure),grain=.0015)
NEXT_TAPS=(1197,1200,1203,1205,1208,1211,1213,1215,1218,1220,1223,1225,1228,1230,1232)
assert len(NEXT_TAPS)==len(CHECK)

def field(c,x,y,width,height,alpha=1.):
    c.box(x,y,width,height,DARK,alpha,r=20.)
    c.box(x,y,width,height,BORDER,alpha,r=20.,outline=2.2)
def dash(c,x,y,width=1436.,alpha=1.,color=RULE):
    for i in range(round(width/18.0)):
        c.box(x+i*18.,y,12.,1.95,color,alpha)
def option(c,x,base,number,text,active=False,alpha=1.,tap=0.,tint=LAV,extra=None,extra_color=QUIET):
    if active:
        c.icon('cue',x+9.2+tap*4.8,base-10.86,28.5*(1.-.065*tap),tint,alpha)
    c.mono(str(number)+'.',x+2*STEP,base,TEXT,'9B9B9A',alpha,align='baseline',resolution=82)
    pen=x+5*STEP
    c.mono(text,pen,base,TEXT,tint if active else PALE,alpha,align='baseline',resolution=99)
    if extra:
        c.mono(extra,pen+cells(text,TEXT),base,TEXT,extra_color,alpha,align='baseline',resolution=82)

def edit_pose(t):
    # The addition sits in the same slot that opened under the existing line.
    out=wind(901.,953.,t,.442,2.72)
    release=wind(1044.,1096.,t,.36,2.42)
    if t<986.:
        z=2.32-1.23*out
        ox=lerp(599.,960.,out)
        oy=lerp(TOP+341.,Y,out)
        return stage(X,536.,z,yaw=-1.38*(1.-out),pitch=3.1*(1.-out),
                    roll=.16*(1.-out),ox=ox,oy=oy)
    settle=fall(986.,1050.,t,3.8)
    z=1.603+.005*settle+.019*release
    return stage(X-13.*(1.-settle),477.+12.*settle,z,ox=751.,oy=TOP+531.)

def edit_syntax(c,t,x,y,carry=False):
    # The new handler exactly matches the tested file, including its line
    # numbers and the condition guarding playback.
    beam=visible(t,854.,866.,899.,919.)
    dim=visible(t,838.,850.,890.,943.)
    for line in (13,14,15,16,17,18):
        if line==17 and carry:continue
        yy=y+341.+(line-17)*45.
        fresh=line in (14,17)
        alpha=1.-dim*.21 if line!=17 else 1.
        if fresh:
            base=mix('22392C','305339',(.48 if line==14 else .77)+.12*beam)
            c.rect(x+756.,yy,1436.,45.1,base,alpha)
            if line==17 and beam>.001:
                passAt=lerp(45.,1225.,wind(851.,912.,t,.51,2.21))
                c.rect(x+passAt,yy,154.,42.,'89B989',beam*.122,soft=18.5)
            c.mono('+',x+131.,yy,TEXT,'91C995',alpha,weight=505,resolution=98)
        if line==17:alpha*=ramp(851.,855.,t)
        c.mono(str(line),x+100.,yy,TEXT,'989A97',alpha,align='right',resolution=78)
        ink=PALE if not fresh else 'D3E5CF'
        paint_line(c,AFTER[line-1],x+169.,yy,TEXT,ink,alpha,res=109)

def edit_plate(c,t,carry=False):
    p=edit_pose(t)
    c.world('231F1F',CLI_BG,lamp=(840,488,1100,730),shade=.03,grain=.007)
    c.use(p)
    x,y=LEFT,TOP
    field(c,x,y,WIDE,812.)
    c.mono('Edit file',x+54.,y+64.,TEXT,LAV,align='baseline',weight=555,resolution=94)
    c.mono('waveform.js',x+54.+STEP*11.,y+64.,TEXT,QUIET,align='baseline',resolution=91)
    dash(c,x+38.,y+96.)
    edit_syntax(c,t,x,y,carry)
    dash(c,x+38.,y+441.)
    c.mono(OFFER,x+54.,y+502.,TEXT,PALE,align='baseline',resolution=111)
    tap=crest(1100.,CHOICE,1116.,t)
    # Keep both forms of Yes at normal contrast through the complete read. Only
    # when the decision is made does the lens favour the single-use answer.
    pick=wind(VOTE.start,1103.,t,.49,2.52)
    residual=1.-VOTE.falloff*pick
    chosen=mix(mix(LAV,'E4E8FF',pick*VOTE.rise),'EEF0FF',tap)
    option(c,x+54.,y+553.,1,'Yes',True,tap=tap,tint=chosen)
    option(c,x+54.,y+598.,2,'Yes, allow all edits during this session',alpha=residual,extra=' (shift+tab)')
    option(c,x+54.,y+643.,3,'No',alpha=residual)
    c.mono('Esc to cancel',x+54.,y+756.,TEXT,QUIET,residual,align='baseline',resolution=78)
    c.use()
    if t<965.:
        d=1.-ramp(891.,962.,t)
        path=None
        if 901.<t<953.:
            window=.308-.071*crest(901.,924.,953.,t)
            path=StageExposure(edit_pose,t,window,.144)
        c.lens((.0,1.,536.,16.*d),grain=.002,path=path)
    elif t>=986. and not carry:
        answer_lens(c,t)
def proposal(t):
    printed=wind(844.,855.,t,.47,2.54)
    full=wind(854.,878.,t,.451,2.67)
    origin=edit_pose(t)(LEFT+131.,TOP+341.)[0]
    left=lerp(origin,-162.,printed)
    right=lerp(origin,2082.,printed)
    return .5*(left+right),536.,-8.+(right-left)*.5,52.33+668.*full

def editing(c,a,t):
    if t<878.:
        turn.file_space(c,a,t)
        c.store()
    edit_plate(c,t)
    if t<878.:
        # A registered change in material at the exact y and apparent height
        # of line 17. Grow the panel after the proposed call is legible.
        printed=wind(844.,855.,t,.47,2.54)
        open_=wind(854.,878.,t,.451,2.67)
        x,y,w,h=proposal(t)
        c.join(kind=3.,origin=(x,y),distance=w,angle=90.,
               feather=1.18+7.*sin(pi*open_),lit=.04*printed,shadow=.162*printed,refraction=.64,
               extra=(h,3.,0.,0.),motion=movement(proposal,t,.336))

def updated_pose(t):
    progress=wind(1143.,1215.,t,.492,2.6)
    viewing=wind(1114.,1160.,t,.46,2.69)
    ox=lerp(814.,748.,progress)-55.*viewing
    oy=lerp(424.,960.,progress)+68.*viewing*(1.-progress)
    z=1.31-.105*viewing+.169*progress
    return stage(X,534.,z,ox=ox,oy=oy)

def updated(c,t,carry=False):
    pl=updated_pose(t)
    material=wind(1135.5,1154.,t,.418,2.52)
    c.world(mix(CLI_BG,'C45A40',material),mix(CLI_BG,'E7916B',material),
            lamp=(986,336,1130,878),grain=.003+.018*material,shade=.063*material)
    c.use(pl)
    chrome(c,y=61.,h=1245.,caption='playback — claude',cap=ramp(1117.,1123.,t),shade=material)
    def clear(y,height):
        if not carry:return 1.
        half=.5*part(t,'bed')[3]
        spread=.50*abs(velocity(stripe_y,t,WINDOW))
        below=stripe_y(t)-half-spread
        return ramp(.0,13.,below-pl(0.,y)[1]-height*.5*pl.a[0])
    receipt=clear(232.,97.)
    c.box(205.,184.,1496.,97.,'2B2B2B',receipt,r=1.4)
    c.mono('> '+ASK,242.,232.,42.,'C6C4BE',receipt,align='left',resolution=102)
    tool(c,'Update','waveform.js',258.,381.,size=54.,active=ramp(1119.,1131.,t),child=COUNTS,
         show=ramp(1121.,1132.,t)*clear(450.,45.),alpha=clear(381.,56.))
    for k,i in enumerate((15,16,17,18)):
        if carry and i==17:continue
        up=wind(1115.+k*3.,1131.+k*3.,t,.35,2.65)
        if up<.001:continue
        y=556.+67.*k+26.*(1.-up)
        if i<17:up*=clear(y,46.)
        if i==18:up*=ramp(1135.,1144.,t)
        if i==17:
            c.box(238.,y-33.5,1450.,67.,CLI_OK,up)
            c.mono('+',351.,y,43.,'9FDD99',up,weight=505,resolution=98)
        c.mono(str(i),307.,y,40.,CLI_TIP,up,align='right',resolution=78)
        paint_line(c,AFTER[i-1],395.,y,44.,CLI_TEXT,up,res=109 if i==17 else 92)
    count=sum(t>=n for n in NEXT_TAPS)
    alpha=ramp(1151.,1176.,t)
    # One quiet terminal blink. The follow-up stays put for its entire read.
    caret=1.-visible(t,1247.,1250.,1276.,1279.)
    prompt(c,CHECK,count,y=960.,height=163.,size=58.,alpha=alpha,caret=caret,focus=crest(1302.,1313.,1323.,t))
    shortcuts(c,y=1121.,alpha=alpha)
    c.use()
    if 1114.<t<1215.:
        c.lens(grain=.001,path=StageExposure(updated_pose,t,.284,.183))

def transfer(t):
    return wind(CHOICE,1138.,t,.423,2.34)

def stripe_y(t):
    p=edit_pose(t)
    q=updated_pose(t)
    return lerp(p(0.,TOP+341.)[1],q(0.,690.)[1],transfer(t))

def carried_extent(t):
    top=lerp(edit_pose(t)(0.,TOP+341.)[1],-124.,wind(CHOICE,1128.,t,.45,2.46))
    bottom=stripe_y(t)+468.*wind(1129.,1146.,t,.43,2.64)
    return X,.5*(top+bottom),.5*(bottom-top),.0

def carried_letter(t):
    old=edit_pose(t)(LEFT+169.,.0)[0]
    new=updated_pose(t)(395.,.0)[0]
    return lerp(old,new,transfer(t))

COMPONENTS={
    'bed':(LEFT+38.,238.,1436.,1450.,45.1,67.),
    'sign':(LEFT+131.,351.,30.,43.,30.,43.),
    'index':(LEFT+100.,307.,30.,40.,30.,40.),
    'call':(LEFT+169.,395.,30.,44.,30.,44.)}

def part(t,name):
    i,j,u,v,w,h=COMPONENTS[name]
    p=edit_pose(t)
    q=updated_pose(t)
    n=transfer(t)
    x=lerp(p(i,.0)[0],q(j,.0)[0],n)
    width=lerp(p.a[0]*u,q.a[0]*v,n)
    height=lerp(p.b[1]*w,q.b[1]*h,n)
    return x,stripe_y(t),width,height

def printed_advance(t,name,window=WINDOW):
    if window<=.0:
        return velocity(carried_letter,t,.34),velocity(stripe_y,t,.363)
    return InkMotion.exposure(lambda q:part(q,name),t,window)

def stripe(c,t,window=WINDOW):
    """Keep the one actual added call in view as its acceptance takes effect."""
    fraction=transfer(t)
    x,y,w,h=part(t,'bed')
    blur=printed_advance(t,'bed',window)
    transit=sin(pi*fraction)
    ink=mix(mix('22392C','305339',.77),CLI_OK,fraction)
    ink=mix(ink,'3D6446',transit*.33)
    if transit>.001:
        c.rect(x+w*.5,y+9.+5.*transit,w,h+6.,'0D0B0B',.28*transit,soft=21.,blur=blur)
    inherited=1.-ramp(1109.,1126.,t)
    c.rect(x+w*.5,y,w,h,ink,blur=blur,soft=INHERITED[1]*inherited)
    if transit>.001:
        c.rect(x+w*.5,y-h*.5+1.35,w,2.7,'97C689',.53*transit,blur=blur)
    soften=INHERITED[0]*inherited
    sign,_,sign_size,_=part(t,'sign')
    index,_,index_size,_=part(t,'index')
    call,_,call_size,_=part(t,'call')
    c.mono('+',sign,y,sign_size,mix('91C995','9FDD99',fraction),
           weight=505,resolution=98,soft=soften,blur=printed_advance(t,'sign',window))
    c.mono('17',index,y,index_size,mix('989A97',CLI_TIP,fraction),
           align='right',resolution=78,soft=soften,blur=printed_advance(t,'index',window))
    paint_line(c,AFTER[16],call,y,call_size,mix('D3E5CF',CLI_TEXT,fraction),
               res=109,soft=soften,blur=printed_advance(t,'call',window))

def follow(c,a,t,window=WINDOW):
    if t<=CHOICE:
        edit_plate(c,t)
    elif t<1146.:
        edit_plate(c,t,carry=True)
        c.rect(X,Y,W+2,H+2,CLI_BG,ramp(1109.,1119.,t))
        c.store()
        updated(c,t,carry=True)
        x,y,h,_=carried_extent(t)
        c.join(kind=.0,origin=(x,y),distance=h,angle=90.,
               feather=8.,shadow=.18,lit=.016,refraction=.61,motion=movement(carried_extent,t,.379))
        stripe(c,t,window)
        answer_lens(c,t)
    else:
        updated(c,t)
def show(c,a,t):
    if t<840.:turn.show(c,a,t)
    elif t<1107.:editing(c,a,t)
    else:follow(c,a,t)

