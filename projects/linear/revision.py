"""A route becomes a source line. Every displayed literal has a direct source counterpart."""
from blocking import *
import desktop as U
import opener as O
import bay
import re
BODY='1B2635'
MUTED='868C96'
KWD='A32554'
ID='233B82'
STR='035C50'
CALL='6A3EB0'
GREEN='15904D'
SELECT='DCF7E4'
CODE='FFFFFF'
R0=639.
RY=342.
RH=94.
RS=62.
RX=tw('M',RS,500,m=True)
TX=365.
TY=423.
TH=104.
TS=53.
TW=tw('M',TS,500,m=True)
EMPTY=RH*.5
BASE0=RY+EMPTY
TWO=BASE0+RH
THREE=BASE0+RH*2
FOUR=BASE0+RH*3
MIDDLE=RY+2*RH
GUTTER=R0-53.
BEND=617
FOUND=649
ENTER=664
REGISTER=676
INSERT=710
WEST,NAME,EAST=bay.STOPS
TCODE=(P/'demo'/'route.test.js').read_text(encoding='utf-8').splitlines()
RCODE=(P/'demo'/'route.js').read_text(encoding='utf-8').splitlines()
assert RCODE==['export const line2 = [','  "West End",','  "Harbor",','  "Pier 8",','];']
assert TCODE[6:9]==['  const trip = replay(line2);','  const stop = trip.next("West End");','  assert.equal(stop, "Harbor");']
T_WEST=TX+TW*TCODE[7].index('West End')
T_HARBOR=TX+TW*TCODE[8].index('Harbor')
R_NAME=R0+3*RX
CHECK_START=TY+TH*2

@cache
def tokens(source):
    spans=[]
    for match in re.finditer(r'"[^"]+"|[\w$]+|[^\w\s]',source):
        w=match.group(0)
        if w in ('export','const','import','from'):color=KWD
        elif w in ('next','replay','equal'):color=CALL
        elif w in ('line2','trip','stop','assert'):color=ID
        elif w.startswith('"'):color=STR
        else:color=BODY
        spans.append((match.start(),w,color))
    return spans
def mono(c,value,x,y,size,color=BODY,a=1,w=500,align=0):
    return txt(c,value,x,y,size,color,w,a,align,m=True)
def source_line(c,source,x,y,size,opacity=1,omit=(),start=None,f=0,stagger=2.1,direction=1):
    if opacity<=0:return
    step=tw('M',size,500,m=True)
    for i,(index,text,color) in enumerate(tokens(source)):
        if text in omit:continue
        group=min(i,7)
        if start is None:
            phase=1;alpha=opacity
        else:
            t=start+group*stagger
            phase=out(f,t,t+16,2.4);alpha=sm(f,t,t+10)*opacity
        if alpha<=0:continue
        mono(c,text,x+step*index,y+direction*size*.49*(1-phase),size,color,alpha)
def quote(c,name,x,y,size,a):
    mono(c,'"'+name+'"',x-tw('M',size,500,m=True),y,size,STR,a)
def numeral(c,n,x,y,size=RS,a=1,accent=False):
    if a<=0:return
    mono(c,str(n),x,y,size*.644,GREEN if accent else MUTED,a,431,align=1)
def opening(f):
    return glide(f,[(ENTER,0),(685,.684,.0446),(701,1.022),(INSERT+4,1.)])
def rline(i,f):
    p=opening(f)
    if i<2:return BASE0+i*RH-p*EMPTY
    if i>2:return BASE0+(i-1)*RH+p*EMPTY
    return MIDDLE
def launch_ui(c,f):
    if f<610:
        # The card fragments leave above, the project rail exits to the left.
        x=-710*sm(f,567,600)
        y=-116*sm(f,567,587)
        with save(c):
            clip(c,0,0,max(.1,U.SIDE+x),1080)
            c.translate(x,y)
            U.sidebar(c)
        if y>-89:
            with save(c):
                clip(c,max(0.,U.SIDE+x),0,2410,89+y)
                c.translate(0,y)
                U.sidebar(c)
        if f<=598:
            q=sm(f,567,598)
            with save(c,0,-710*q):
                U.feedback(c,f)
                U.user_words(c,f)
        if f<=590:
            with layer(c,1-sm(f,567,585)):
                U.diagnosis(c,f,False)
def file_header(c,f):
    if f>=958:return
    first=sweep(f,568,631,.063,.14)
    second=sm(f,779,833)
    dy=-84*sm(f,918,947)
    x=lerp(lerp(U.FILE_START,R0-10,first),TX,second)
    y=lerp(lerp(U.NOTE_Y,190,first),248,second)+dy
    y-=90*sin(first*pi)
    w=lerp(U.NOTE_SZ,43,first)
    o=1-sm(f,915,938)
    if o<=0:return
    if first<1:
        box(c,x-4,y-w*.69,U.NOTELINK_W+8,w*1.52,U.CHIP,w*.37,1-sm(first,.15,.86))
    stroke_alpha=1-sm(f,916,943)
    U.stroke(c,'file',x+23,y+2,w*.88,U.SECOND,1.58,stroke_alpha)
    prefix='route'
    insertion='.test'
    suffix='.js'
    start=x+49
    ink=blend(U.BLUE,'35383D',sm(first,.19,.76))
    txt(c,prefix,start,y,w,ink,490,o,k=U.NOTE_K)
    ex=tw(prefix,w,490,k=U.NOTE_K)
    ew=tw(insertion,w,490,k=U.NOTE_K)
    dx=ew*sm(f,794,819)
    if dx>0:
        with save(c):
            clip(c,start+ex,y-48,dx,91)
            txt(c,insertion,start+ex,y,w,ink,490,o,k=U.NOTE_K)
    txt(c,suffix,start+ex+dx,y,w,ink,490,o,k=U.NOTE_K)
    if first>.35:
        x0=lerp(597,TX-40,second)
        x1=lerp(1420,1588,second)
        line(c,x0,y+65,lerp(x0,x1,out(f,612,647)),y+65,'E7E8E9',2.1,o)
def latch(f):
    if f<612:
        p=sweep(f,567,612,.05,1.13)
        return bezier((U.TX,U.TY-6.),(1876,229),(1447,448),(995,522),p)
    if f<647:
        p=sweep(f,612,647,1.01,1.08)
        return bezier((995,522),(732,503),(687,876),(429,747),p)
    p=sweep(f,647,679,1.23,.061)
    return bezier((429,747),(287,676),(347,525),(GUTTER,MIDDLE),p)
def pin(c,f):
    if f<567 or f>=702:return
    x,y=latch(f)
    if f>570 and f<683:
        # The path is sampled from this exact flight, including its initial curve.
        for j in range(13):
            t=f-13+j
            a=latch(t);b=latch(t+1)
            opacity=.92*(j+1)/13*(1-sm(f,659,681))
            line(c,*a,*b,'3588F6',.81+j*.36,opacity)
    k=glide(f,[(567,.147),(579,1.11,.064),(604,1.32),(638,1.08),(666,1.29),(690,.96)])
    U.pin(c,x,y,k,1-sm(f,673,694))
    if f>670:
        a=sm(f,671,686)
        h=15*land(f,670,699,.13,.62)
        # A plus occupies precisely the place where the annotation landed.
        line(c,x-h,y,x+h,y,blend('FFFFFF',GREEN,a),4.6,a)
        line(c,x,y-h,x,y+h,blend('FFFFFF',GREEN,a),4.6,a)
def bridge(f,i):
    a=sm(f,567,607)
    b=sweep(f,614,655,.043,.6)
    if i==0:
        x=glide(f,[(567,U.NAME_A),(607,370),(614,370),(655,R_NAME)])
        y=glide(f,[(567,U.SECOND_Y),(607,522),(614,522),(655,TWO)])
    else:
        x=glide(f,[(567,U.NAME_B),(607,1310),(614,1310),(655,R_NAME)])
        y=glide(f,[(567,U.SECOND_Y),(607,522),(614,522),(655,THREE)])
    return x,y,lerp(lerp(U.NOTE_SZ,65,a),RS,b)
def through(c,f,i):
    """Stop names change from the app's proportional type to code cells."""
    text=WEST if i==0 else EAST
    x,y,sz=bridge(f,i)
    weight=round(lerp(U.NOTE_W,511,sm(f,567,604))/4.)*4
    if f<615:
        txt(c,text,x,y,sz,BODY,weight,1,k=U.NOTE_K)
        return
    if f>=658:
        quote(c,text,R_NAME,rline(1 if i==0 else 3,f),RS,1)
        mono(c,',',R_NAME+(len(text)+1)*RX,rline(1 if i==0 else 3,f),RS,BODY)
        return
    p=sm(f,614,655)
    with save(c):
        box(c,x-12,y-sz*.56,lerp(tw(text,sz,weight,k=U.NOTE_K),len(text)*RX,p)+24,sz*1.18,CODE,10,.95)
        clip(c,x-6,y-sz*.68,655,sz*1.38)
        for j,ch in enumerate(text):
            if ch==' ':continue
            u=f-(621+2.78*j+i*3.4)
            r=sm(u,-5.7,5.7)
            p0=tw(text[:j],sz,weight,k=U.NOTE_K)+(sz*U.NOTE_K if j>0 else 0)
            a0=tw(ch,sz,weight,k=U.NOTE_K)
            bx=x+lerp(p0+a0*.5,(j+.5)*RX,p)
            oy=y-5.8*sin(pi*r)
            if u<0:txt(c,ch,bx,oy,sz,blend(BODY,STR,r),weight,align=.5)
            else:mono(c,ch,bx,oy,sz,STR,align=.5)
    d=out(f,627+i*3,650+i*3)
    v=lerp(tw(text,sz,weight,k=U.NOTE_K),len(text)*RX,p)
    mono(c,'"',x-RX-(1-d)*23,y+13*(1-d),sz,STR,d)
    mono(c,'",',x+v+(1-d)*23,y-13*(1-d),sz,STR,d)
def schematic(c,f):
    if f<586 or f>678:return
    u=sm(f,586,604)
    v=sm(f,614,654)
    y0=lerp(522,TWO,v);y1=lerp(522,THREE,v)
    x0=lerp(696,R0+11,v);x1=lerp(1263,R0+11,v)
    m=.5*(x0+x1)
    p=poly([(x0,y0),(m,y0,m,y1,x1,y1)])
    shade=blend(XROUTE,'D5DADD',v)
    path(c,reveal(p,(1-u)*.5,.5+.5*u),shade,lerp(9.1,2.6,v),1-sm(f,650,672))
    for x,y in [(x0,y0),(x1,y1)]:
        r=16*u*(1-sm(f,614,643))
        if r>0:
            circ(c,x,y,r,BODY);circ(c,x,y,r*.61,'FFFFFF')
XROUTE='FF6338'

def birth(c,f):
    if f<671 or f>=782:return
    l=R0-179;u=sm(f,676,709)
    r=R0+(len(RCODE[0])+.8)*RX
    h=RH*.97*sm(f,673,687)
    if f>674:
        box(c,l,MIDDLE-h*.5,(r-l)*out(f,675,714,1.8),h,SELECT,a=sm(f,676,686))
        box(c,l,MIDDLE-h*.5,4.7,h,'239154',a=sm(f,680,694))
    numeral(c,3,R0-98,MIDDLE,RS,u,True)
    if f>=694:
        mono(c,'+',GUTTER,MIDDLE-1,RS*.89,GREEN,sm(f,693,702),510,.5)
    if f>684:
        with save(c):
            q=out(f,685,714,2.12)
            clip(c,R_NAME-RX-2,MIDDLE-48,(9.16*RX)*q,99)
            quote(c,NAME,R_NAME+19*(1-q),MIDDLE,RS,sm(f,685,701))
            mono(c,',',R_NAME+7*RX,MIDDLE,RS,BODY,sm(f,696,710))
def listing(c,f):
    raw=sm(f,605,641)
    if raw<=0:return
    # Code already has two stop entries. Their line numbers part to make room.
    source_line(c,RCODE[0],R0,rline(0,f),RS,start=609,f=f,stagger=2.7,direction=-1)
    source_line(c,RCODE[4],R0,rline(4,f),RS,start=641,f=f,stagger=3.1)
    for i in (0,1,3,4):
        n=(i+1) if i<2 or f>=682 else i
        tick={0:622,1:638,3:643,4:647}[i]
        a=sm(f,tick,tick+12)
        if i>=3:a*=1-sm(f,669,682)+sm(f,682,693)
        numeral(c,n,R0-98,rline(i,f),RS,a)
def route_stage(c,f):
    c.clear(col(CODE))
    if f<612:launch_ui(c,f)
    schematic(c,f)
    file_header(c,f)
    listing(c,f)
    through(c,f,0);through(c,f,1)
    birth(c,f)
    pin(c,f)

def test_block(c,f):
    if f<798:return
    for j in range(3):
        ii=j+6
        y=TY+j*TH
        omit=() if j==0 else ('"West End"',) if j==1 else ('"Harbor"',)
        if j==2:omit+=(')', ';')
        if j==1:omit+=(')', ';')
        start=801+j*6.1
        move=sm(f,915+4*j,947+4*j)
        off=move*298
        a=1-move
        with save(c,-off,0):
            numeral(c,ii+1,TX-25,y,TS,a*sm(f,start,start+12))
            source_line(c,TCODE[ii],TX,y,TS,a,omit,start,f,stagger=2.56)
            if j:
                x=T_WEST if j==1 else T_HARBOR
                length=len(WEST) if j==1 else len(NAME)
                mono(c,');',x+(length+1)*TW,y,TS,BODY,a*sm(f,832+j*2,846+j*2))
def tests(c,f,anchor=True):
    if f<902 and anchor:return before_result(c,f)
    c.clear(col(CODE))
    file_header(c,f)
    out1=sm(f,919,950)
    quote(c,WEST,T_WEST-298*out1,TY+TH,TS,1-out1)
    if anchor:quote(c,NAME,T_HARBOR,CHECK_START,TS,1)
    test_block(c,f)
def before_result(c,f):
    if f<717:route_stage(c,f)
    else:
        import siding
        siding.passage(c,f)

def sheets():
    ff=[567,582,601,614,628,645,660,676,694,716,765,784,814,836,883]
    contact([(f,before_result) for f in ff],'compose',448)
    still(lambda c:route_stage(c,716),'route-js')
    still(lambda c:tests(c,889),'test-js')
if __name__=='__main__':sheets()

