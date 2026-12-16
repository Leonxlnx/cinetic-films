"""903–1309. Ask for height. Match a pair of values and repeat the same test."""
from source import *
from intro import beam
WANT=shape('Want a higher jump?')
ASKSZ=WANT.fit(139.,1450.)
CHANGE=shape('Change one value.')
CHSIZE=128.
TAB=shape('Tab suggests the next edit.')
TABSZ=111.
CAPY=321.
LABELPOS=WANT.locate(ASKSZ)
LIFT=WANT.words[2]
TJ=WANT.words[3]
LAND=WANT.part(TJ.start,TJ.end-1)
def center_of(s,p,sz,org):
    return org[0]+p.cx*sz,org[1]+p.cy*sz
QX,QY=center_of(WANT,LIFT,ASKSZ,LABELPOS)
TX,TY=center_of(WANT,LAND,ASKSZ,LABELPOS)
QLEAD=route(901.,FIRST_PASS)
QSTART=route(903.,FIRST_PASS)
QUERY_TRACK=(
    (901.,QLEAD.x,QLEAD.y,QLEAD.angle,QLEAD.scale),
    (903.,QSTART.x,QSTART.y,QSTART.angle,QSTART.scale),
    (914.,1610.,651.,-7.,1.16),(924.,1345.,626.,-13.,1.19),
    (937.,1181.,603.,-4.,1.18),(951.,1099.,570.,-2.,1.2),
    (961.,957.,533.,-1.,1.21),(973.,808.,571.,-8.,1.1),
    (984.,733.,614.,-7.,1.105),(998.,726.,619.,-3.,1.03),
    (1006.,839.,627.,3.,1.02),(1016.,1218.,690.,9.,1.09),
    (1026.,1388.,692.,4.,1.03),(1042.,1398.,605.,2.,1.)
)
def question_arrives(c,f):
    # The unmodified word is moved into the question in its own early arc.
    # Surrounding words of the old line depart through a fixed measure.
    for i,word in enumerate(D.words):
        if i==3:continue
        lead=(6-i)*1.13
        t=ease(f,902.+lead,913.+lead,(.47,.05,.4,.92))
        if t==1.:continue
        c.save()
        clip(c,0.,Y-70.,W,144.)
        D.stamp(c,(ORIGIN,BASE),SIZE,DARK,1.-t*.76,word,dy=124.*t)
        c.restore()
    take=ease(f,902.,927.,(.48,.015,.27,1.))
    sx,sy=center_of(D,D.words[3],SIZE,(ORIGIN,BASE))
    x,y=curve((sx,sy),(sx+81.,sy-146.),(TX-46.,TY-133.),(TX,TY),take)
    size=lerp(SIZE,ASKSZ,take)
    q=LAND if f<916. else TJ
    org=(x-LAND.cx*size,y-LAND.cy*size)
    WANT.stamp(c,org,size,DARK,part=q)
    for i,p in enumerate(WANT.words[:3]):
        start=918.5+(2-i)*1.24
        u=ease(f,start,start+12.,(.32,.08,.23,1.))
        if u<=.001:continue
        WANT.stamp(c,LABELPOS,ASKSZ,DARK,u,p,dx=-(1.-u)*(65.+11.*(2-i)),dy=(1.-u)*49.)
def demand(c,f):
    rise=ease(f,1003.,1024.,(.58,.018,.24,1.))
    sz=lerp(ASKSZ,125.,rise)
    y=lerp(Y,CAPY,rise)
    on_dark=f>=1020.
    col=SHARP if on_dark else DARK
    base=WANT.locate(sz,X,y)
    highlight=smooth(f,943.,979.)
    if f<1026.:
        for i,p in enumerate(WANT.words):
            if i==2:
                for j,q in enumerate([g for g in WANT.glyph if p.start<=g.start<p.end]):
                    # A shallow, right-to-left wave in the baseline responds to the tip.
                    phase=progress(f,952.-j*2.7,982.-j*2.7)
                    dy=-88.*(sin(phase*pi)**1.92)
                    halo=.83*sat(-dy/88.)+.17*highlight
                    accent=combine(DARK,0x1D3E76,max(highlight,halo)) if not on_dark else NUMBER
                    WANT.stamp(c,base,sz,accent,1.,q,dy=dy)
            else:WANT.stamp(c,base,sz,col,part=p)
def query(c,f):
    if f<933.:question_arrives(c,f)
    else:demand(c,f)
    if f<1020.:arrow(c,route(f,QUERY_TRACK))

SZ=76.
PA=HIGH.lstrip()
PB=RETURN.lstrip()
I0=RISE.lstrip()
I1=FALL.lstrip()
END_0=I0.index('88')
END_1=I1.index('88')
START_X=X-code_width(PA,SZ)*.5
BASELINES=(618.,752.)
FIRST_DIGITS=cursor_at(I0,END_0,START_X,SZ)
NEXT_DIGITS=cursor_at(I1,END_1,START_X,SZ)
SELECT_0=1062.
FIRST_EDIT=1086.
SELECT_1=1124.
DELETE_1=1138.
PROPOSE=1155.
ACCEPT=1224.
SECOND=1265.
def gesture(f):
    return route(f,(
        (1020.,1295.,691.,6.,1.1),(1028.,1389.,688.,4.,1.05),
        (1043.,FIRST_DIGITS+93.,596.,1.,1.),
        (1055.,FIRST_DIGITS+92.,596.,.0,1.),
        (1065.,FIRST_DIGITS+1.,596.,.0,1.),(1074.,FIRST_DIGITS-32.,614.,0.,1.),
        (1106.,FIRST_DIGITS-37.,621.,0.,1.),(1116.,NEXT_DIGITS+92.,725.,0.,1.),
        (1127.,NEXT_DIGITS+5.,725.,0.,1.),(1133.,NEXT_DIGITS-53.,812.,1.,1.)))
def gutter(c,num,y,s,active,a=1.):
    mono(c,str(num),s*.8,START_X-102.,y,VARIABLE if active else GUTTER,a,'r',True)
def title_change(c,f):
    if f<1026.:return
    if f<1137.:
        for i,p in enumerate(CHANGE.words):
            k=fast(f,1023.+i*1.6,1033.+i*1.88)
            y=CAPY-32.*(1.-k)
            tint=SHARP if i<2 else combine(NUMBER,SHARP,smooth(f,1040.,1060.))
            CHANGE.stamp(c,CHANGE.locate(CHSIZE,X,y),CHSIZE,tint,.6+.4*k,p)
    elif f<1260.:
        # The short name arrives first at the position of the active row.
        # The rest of the sentence is carried into the space it opens.
        x0=TAB.locate(TABSZ,X,CAPY)
        for i,p in enumerate(TAB.words):
            k=ease(f,1134.+i*1.96,1145.+i*2.21,(.3,.005,.23,1.))
            if k<=0.:continue
            tint=combine(METHOD,SHARP,k) if i else combine(METHOD,SHARP,smooth(f,1155.,1184.))
            TAB.stamp(c,x0,TABSZ,tint,.48+.52*k,p,dx=(1.-k)*22.,dy=(1.-k)*25.)
def height_pair(c,f):
    # The editor's standard dark theme uses the current-line strip and the
    # native monospace width. The 2-digit overwrite is distinct from a later
    # gray *insertion*. We leave the minus sign in place on both lines.
    enter=ease(f,1019.,1040.,(.41,.005,.21,1.))
    shift=ease(f,1108.,1119.,(.54,.02,.31,.99))
    active=0 if f<1115. else 1
    y0,y1=BASELINES
    y0+=113.*(1.-enter)
    y1+=153.*(1.-enter)
    y=lerp(y0,y1,shift)-SZ*.33
    focus_row(c,y,118.,enter)
    gutter(c,5,y0,SZ,active==0,enter)
    gutter(c,6,y1,SZ,active==1,enter)
    if f<FIRST_EDIT:
        value='88'
        if f>=SELECT_0:
            rect(c,FIRST_DIGITS,y0-SZ*1.099,SZ*1.2,SZ*1.54,SELECT_BG)
            edit_bar(c,FIRST_DIGITS,y0,SZ)
    else:
        value='1' if f<1091. else '18' if f<1097. else '184'
        if f<1112.:edit_bar(c,FIRST_DIGITS+SZ*.6*len(value),y0,SZ)
    first=I0.replace('88',value)
    js(c,first,START_X,y0,SZ,enter)
    if f<DELETE_1:
        if f>=SELECT_1:
            rect(c,NEXT_DIGITS,y1-SZ*1.099,SZ*1.2,SZ*1.54,SELECT_BG)
            edit_bar(c,NEXT_DIGITS,y1,SZ)
        js(c,I1,START_X,y1,SZ,enter)
    else:
        if f<PROPOSE:
            val=I1.replace('88','')
            js(c,val,START_X,y1,SZ)
        else:
            ghost=f<ACCEPT
            js(c,PB,START_X,y1,SZ,override={END_1:GHOST} if ghost else {})
        if f<ACCEPT:edit_bar(c,NEXT_DIGITS,y1,SZ,1.-.8*(smooth(f,1185.,1192.)-smooth(f,1207.,1213.)))
        else:edit_bar(c,NEXT_DIGITS+1.8*SZ,y1,SZ)
    if f<1135.:
        p=gesture(f)
        fade=(1.-smooth(f,1066.,1075.))+smooth(f,1103.,1114.)*(1.-smooth(f,1125.,1135.))
        morph=smooth(f,1036.,1046.)
        arrow(c,p,1.-morph)
        beam(c,p.x,p.y,fade*morph,.9,PAPER,BLACK)
def next_edit(c,f):
    from taller import paired
    c.clear(color(BASE_EDITOR))
    paired(c,f)
HIGH_TRACK=(
    (1260.,778.,692.,-9.,1.31),(1265.,ORIGIN+(D.words[3].x-.095)*SIZE,Y+.69*SIZE,-4.,1.09),
    (1274.,909.,530.,2.,1.13),(1281.,974.,473.,5.,1.29),
    (1288.,1040.,524.,14.,1.18),(1294.,1080.,616.,7.,1.12),
    (1306.,1119.,669.,2.,1.07),(1315.,1114.,689.,0.,1.08))
def high(c,f):
    for i,q in enumerate(D.words):
        yy=vertical(f-SECOND,'taller')*DOM if i==JUMP else 0.
        D.stamp(c,(ORIGIN,BASE),SIZE,DARK,1.,q,dy=yy)
    arrow(c,route(f,HIGH_TRACK))
def ask_height(c,f):
    if f<1020.:query(c,f)
    elif f<1260.:next_edit(c,f)
    else:high(c,f)
if __name__=="__main__":
    print(ASKSZ,TX,TY,QX,QY,FIRST_DIGITS,NEXT_DIGITS,END_0,END_1,PA,PB)
    b=Board(1080)
    ask_height(b.c,1200.)
    b.save('proofs/return.jpg')
