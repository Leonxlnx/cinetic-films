"""495–903. File names, the real source and its first running line.
A single line changes language. No unconnected window or typing simulator.
"""
from request import *
from stroke import *
import exchange
# Observed Cursor dark editor neutral and syntax palette.
BASE_EDITOR=0x1F2227
ACTIVE_ROW=0x2A2F37
GUTTER=0x67768C
VARIABLE=0xD6DFEA
PUNCT=0xECF1F6
KEY=0x88A6C0
METHOD=0x86C5D4
NUMBER=0xE2B972
QUOTE=0x9CC8AA
GHOST=0x929BA5
SELECT_BG=0x3B5D7F
ADDED=0x254437
ADD_STROKE=0x4D986F
LINE_DARK=0x393F49
SHARP=0xF5F6F4
FP=EVENTS['code']
HEAD,RISE,FALL,END=FP[0][:4]
_,HIGH,RETURN,_=FP[1][:4]
INSERT=FP[2][3]
assert (RISE,FALL)==('  await rise(word, 0, -88)','  await fall(word, -88, 0)')
assert INSERT=="  if (word.id === 'jump') splash(word)"
@memo(128)
def code(s):
    return shape(s,MONO,400,0,14.)
@memo(None)
def lex(s):
    t=code(s)
    groups=[]
    for z in re.finditer(r"'[^']*'|===|\w+|[^ \w]",s):
        v=z.group()
        val=VARIABLE
        if v[0]=="'":val=QUOTE
        elif v in ('async','function','await','if'):val=KEY
        elif v in ('jump','rise','fall','splash'):val=METHOD
        elif v in ('0','1','18','184','88'):val=NUMBER
        elif v in ('-',',','.','==='):val=KEY
        elif v in ('(',')','{','}'):val=PUNCT
        groups.append((v,z.start(),z.end(),t.part(z.start(),z.end()),val))
    return groups
def cursor_at(s,z,x,size):
    t=code(s)
    return x+(t.glyph[z].x if z<len(s) else t.advance)*size
def js(c,s,x,y,size,opacity=1.,length=None,override=None,remove=(),uniform=None,bright=1.,tone=BASE_EDITOR):
    if opacity<.002:return
    t=code(s)
    if length is not None:
        c.save()
        clip(c,x-4.,y-size,size*.6*length+4.,1.4*size)
    for token,start,end,p,ink in lex(s):
        if start in remove:continue
        color=uniform if uniform is not None else ink
        a=opacity
        if override is not None and start in override:
            pack=override[start]
            if isinstance(pack,tuple):color,a=pack
            else:color=pack
        t.stamp(c,(x,y),size,combine(tone,color,bright),a,p)
    if length is not None:c.restore()
def edit_bar(c,x,y,size,a=1.,col=METHOD):
    rect(c,x-2.,y-1.06*size,max(3.,.069*size),1.48*size,col,a)
def code_width(s,sz):return code(s).advance*sz
def stage(s,sz,y):return X-code_width(s,sz)*.5,y
def focus_row(c,y,h,opacity=1.,col=ACTIVE_ROW):
    rect(c,0.,y-h*.5,W,h,col,opacity)

def editorial(c,sh,sz,y,target=INK,a=1.,x=X):
    sh.stamp(c,sh.locate(sz,x,y),sz,target,a)
def change_line(c,f,current,target,a0,b0,a1,b1,y=320.,h=152.,col=LITE,sz0=115.,sz1=115.):
    # A quiet, aligned mask. Letter shapes stay unscaled through the exchange.
    c.save()
    clip(c,0.,y-h*.5,W,h)
    if f<b0:
        k=ease(f,a0,b0,(.58,.01,.37,1.))
        editorial(c,current,sz0,y-h*k,col,1.-k*.45)
    if f>a1:
        k=ease(f,a1,b1,(.36,.018,.23,1.))
        editorial(c,target,sz1,y+h*(1.-k),col,.55+.45*k)
    c.restore()
FILENAMES=(shape('index.html',SMALL,472,-.018,14.),shape('jump.js',SMALL,472,-.018,14.))
FILESIZE=79.5
FILEW=tuple(t.width*FILESIZE for t in FILENAMES)
ICONW=(95.,96.)
FILELEFT=(W-sum(FILEW)-sum(ICONW)-174.)*.5+ICONW[0]
FILERIGHT=FILELEFT+FILEW[0]+174.+ICONW[1]
SOLO=X-FILEW[0]*.5+ICONW[0]*.5
XMLICON='M-11 -7 L-20 1 L-11 9 M11 -7 L20 1 L11 9 M4 -15 L-4 15'
JSICON=shape('JS',SMALL,615,-.052,14.)
def filemark(c,i,x,y,a=1.,k=1.):
    if i==0:icon(c,XMLICON,x,y,0xCE4E21,3.8,a,1.49*k)
    else:
        size=56.*k
        JSICON.stamp(c,JSICON.locate(size,x,y),size,0xB67F1E,a)
def filenames(c,f):
    right=FILERIGHT
    final_left=FILELEFT
    base_y=657.
    width0,width1=FILEW
    dot1=right+width1
    # Second location only opens after the first has been recognized.
    enter1=ease(f,512.,539.,(.56,.05,.22,1.))
    enter2=ease(f,529.,552.,(.46,.018,.25,1.))
    for k,item in enumerate(FILENAMES):
        x=[lerp(SOLO,final_left,enter2),right][k]
        q=[enter1,ease(f,542.,560.,(.42,.01,.23,1.))][k]
        if q<.001:continue
        retreat=fast(f,576.+k*8.,592.+k*8.)
        local(c,x,base_y+36.*(1.-q)-19.*retreat)
        filemark(c,k,-65.,-1.,smooth(q,0.,.61)*(1.-retreat),.75+.25*q)
        if k==1 and f>=585.:
            c.restore()
            continue
        itemcolor=combine(0x64665F,0x31322F,smooth(q,0.,1.))
        itemcolor=combine(itemcolor,0x83837C,enter2 if k==0 else .0)
        c.save()
        clip(c,-3.,-64.,3.+(item.width*FILESIZE+11.)*min(1.,q*1.17),128.)
        item.stamp(c,item.locate(FILESIZE,0.,0.,'l'),FILESIZE,itemcolor,(1.-retreat)*smooth(q,.0,.55))
        c.restore()
        c.restore()
    # A painted selection follows the read, whipping under each file name.
    begin=SOLO-15.
    u0=ease(f,522.,542.,(.52,.01,.27,1.))
    u1=ease(f,535.,568.,(.6,.015,.25,1.))
    left=lerp(lerp(begin,final_left-15.,enter2),right-13.,u1)
    right0=lerp(SOLO-13.,SOLO+width0+9.,u0)
    x1=lerp(right0,dot1+39.,ease(f,535.,565.))
    if x1-left>6. and f<590.:
        geom=peak((x1+left)*.5,725.,x1-left,12.-2.*enter2,-1.7)
        swipe(c,'lapis',geom,opacity=1.-smooth(f,576.,589.),steps=15,bands=3,taper=.14)
def agent_title(c,f,base_hue=DARK):
    origin=AGENT_HEADING.locate(AGENT_SZ,X,AGENT_Y)
    if f>=504.:agent_link(c,f)
    for i,word in enumerate(AGENT_HEADING.words[1:]):
        z=ease(f,494.+i*2.35,507.+i*2.35,(.36,.01,.24,1.))
        if z<.001:continue
        tx=origin[0]+word.ink[0]*AGENT_SZ
        ty=origin[1]+word.cy*AGENT_SZ
        c.save()
        clip(c,tx-6.,AGENT_Y-73.,word.w*AGENT_SZ+12.,146.)
        AGENT_HEADING.stamp(c,origin,AGENT_SZ,base_hue,z,word,
                            dx=(1.-z)*-33.,dy=78.*(1.-z))
        c.restore()
def find(c,f):
    if f<504.:ask(c,f)
    if f<584.:agent_title(c,f)
    if f>=510.:filenames(c,f)
WRITES=shape('and writes the animation.')
WSIZE=117.
WY=314.
SH=68.
XCODE=X-code_width(HEAD,SH)/2
YCODE=550.
SPACE=96.
def compile_title(c,f):
    rise=ease(f,583.,605.,(.56,.05,.24,1.))
    y=lerp(AGENT_Y,WY,rise)
    col=DARK if f<593. else SHARP
    if f<602.:editorial(c,AGENT_HEADING,AGENT_SZ,y,col)
    else:
        k=ease(f,602.,615.,(.39,.1,.22,1.))
        for i,q in enumerate(WRITES.words):
            r=ease(f,598.+i*1.8,610.+i*1.8)
            WRITES.stamp(c,WRITES.locate(WSIZE,X,y),WSIZE,col,.47+.53*r,q,dy=(1.-r)*29.)
def front_token(c,f):
    # Retain exactly 'jump' as the .js suffix recedes.
    tag=FILENAMES[1]
    core=tag.part(0,4)
    ext=tag.part(4)
    pos=tag.locate(FILESIZE,FILERIGHT,657.,'l')
    sx=pos[0]+core.cx*FILESIZE
    sy=pos[1]+core.cy*FILESIZE
    part=code(HEAD).part(15,19)
    ex=XCODE+part.cx*SH
    ey=YCODE+part.cy*SH
    launch=ease(f,585.,613.,(.54,.02,.22,1.))
    x,y=curve((sx,sy),(sx,sy-127.),(ex,ey-63.),(ex,ey),launch)
    w=lerp(core.w*FILESIZE,part.w*SH,launch)
    if f<593.:
        tag.stamp(c,pos,FILESIZE,0x31322F,1.-smooth(f,585.,593.),ext,dy=(1.-smooth(f,585.,593.))*-3.)
    exchange.word(c,1.-ease(f,587.,607.,(.47,.02,.28,1.)),x,y,w,0x31322F if f<593. else METHOD,'filename')
def source_build(c,f):
    if 585.<=f<617.:front_token(c,f)
    if f<602.:return
    items=[(HEAD,604.,621.),(RISE,615.,635.),(FALL,632.,650.),(END,645.,652.)]
    for j,(s,a,b) in enumerate(items):
        if f<=a:continue
        t=ease(f,a,b,(.45,.08,.28,.99))
        y=YCODE+SPACE*j
        x=XCODE
        length=lerp(0.,float(len(s)),t)
        if j==0 and f<617.:
            js(c,s,x,y,SH,length=length,remove=(15,))
        else:js(c,s,x,y,SH,length=length)
        if 0.<t<1. and j!=0:
            edit_bar(c,x+.6*length*SH,y,SH,.83*(1.-smooth(t,.79,1.)))
    if f>652.:
        s=code(HEAD)
        # A restrained selection allows the origin of the rendered word
        # to remain visible among the other tokens.
        title=s.part(15,19)
        x=XCODE+title.x*SH-2.
        a=smooth(f,652.,661.)
        rect(c,x,YCODE-SH*.92,title.adv*SH+4.,SH*1.28,SELECT_BG,a)
        s.stamp(c,(XCODE,YCODE),SH,combine(METHOD,SHARP,a),a,title)
def bridge(c,f):
    # Three code spans preserve their exact ink while making the space in
    # which the original instruction can read again. Flank content leaves
    # before the new words take ownership of that space.
    t=code(HEAD)
    origin=(XCODE,YCODE)
    main=t.part(15,19)
    rise=ease(f,667.,691.,(.45,.01,.22,1.))
    # Fold nested lines into the baseline in reverse order.
    for j,s in enumerate([RISE,FALL,END]):
        u=fast(f,667.+(2-j)*2.5,680.+(2-j)*2.5)
        if u>=1.:continue
        base=YCODE+SPACE*(j+1)
        c.save()
        clip(c,XCODE-7.,base-SH*.93,W,SH*1.35)
        js(c,s,XCODE,base-(SPACE+4.)*u,SH,1.-u*.6)
        c.restore()
    q=D.words[3]
    x=lerp(XCODE+main.cx*SH,ORIGIN+q.cx*SIZE,rise)
    y=lerp(YCODE+main.cy*SH,BASE+q.cy*SIZE,rise)
    width=lerp(main.w*SH,q.w*SIZE,rise)
    p=smooth(f,669.,681.)
    if p<1.:
        # Put the two intact halves to either side. Move the left half with
        # the growing left edge of the identifier until the space is free.
        dx=x-width*.5-(XCODE+main.ink[0]*SH)
        js(c,HEAD,XCODE+dx-48.*p,YCODE-14.*p,SH,1.-p,
           remove=tuple(i for _,i,*_ in lex(HEAD) if i>=15))
        js(c,HEAD,XCODE+60.*p,YCODE-14.*p,SH,1.-p,
           remove=tuple(i for _,i,*_ in lex(HEAD) if i<19))
    if f<678.:
        sz=width/main.w
        # Follow the arriving word all the way. Only the small bearing,
        # not its traveled distance, changes over the release.
        left=x-width*.5-lerp((main.ink[0]-main.x)*SH+2.,10.,rise)
        ww=width+lerp((main.adv-main.w)*SH+4.,20.,rise)
        top=y-.64*sz+lerp((-.28-main.cy)*SH,.0,rise)
        rect(c,left,top,ww,sz*1.28,SELECT_BG,1.-smooth(f,669.,678.))
    exchange.word(c,ease(f,670.,687.,(.52,.01,.25,1.)),x,y,width,SHARP)
    for i,q in enumerate(D.words):
        if i==3:continue
        distance=abs(i-3)
        f0=678.+distance*3.+(1.75 if i>3 else 0.)
        u=ease(f,f0,f0+18.,(.38,.01,.20,1.))
        if u<=.0:continue
        dx,dy=pair_shift(i,u,True)
        D.stamp(c,(ORIGIN,BASE),SIZE,combine(METHOD,SHARP,smooth(u,.1,.82)),smooth(u,.02,.57),q,
                dx=dx,dy=dy)
def build(c,f):
    if f<584.:find(c,f)
    else:
        if f>=593.:c.clear(color(BASE_EDITOR))
        if f<593.:filenames(c,f)
        if f<712.:compile_title(c,f)
        if f<667.:source_build(c,f)
        else:bridge(c,f)
def first(c,f):
    if f<716.:build(c,f)
    else:run(c,f)
if __name__=="__main__":
    b=Board(1080)
    first(b.c,661)
    b.save('proofs/source.jpg')
    print(now(),SH,HEAD,XCODE,YCODE)
