"""296–519. The spoken instruction turns into the request inside New Chat.
The mouse has passed underneath the word once before the code has changed."""
from ui import *
from intro import SELECTION
import morph
import transfer
K=2.59
IW=624.
IH=179.
IX=X-IW*K*.5
IY=Y-IH*K*.5+22.
PROM=shape(PROMPT,SMALL,440,-.018,14.)
UI_TEXT=24.6*K
LABEL_AGENT=shape('Agent')
UI_AGENT=shape('Agent',SMALL,474,-.012,14.)
AGENT_HEADING=shape('Agent finds the right files')
AGENT_SZ=114.
AGENT_Y=386.
def arm(f):
    return route(f,((325.,-103.,662.,-13.,1.24),
                    (343.,230.,658.,-8.,1.15),
                    (356.,577.,607.,-5.,1.09),
                    (370.,990.,596.,4.,1.1),
                    (381.,1394.,602.,12.,1.19),
                    (403.,1758.,657.,6.,1.02),
                    (423.,1775.,672.,5.,1.),
                    (446.,1775.,672.,4.,1.),
                    (465.,1704.,699.,1.,1.),
                    (474.,1663.,708.,0.,1.),
                    (478.,1659.,706.,0.,.986),
                    (480.,1659.,707.,0.,.92),
                    (484.,1661.,709.,1.,.972),
                    (493.,1704.,762.,3.,1.)))
def pair_shift(i,q,returning=False):
    # The verb catches its companions only after they can be read whole.
    # The outer words begin farther out and move more slowly than their
    # neighbors. This keeps at least one full word space on each side.
    rank=abs(i-3)
    side=-1. if i<3 else 1.
    s=(1.-q)
    dx=side*s*(18.+rank*(17. if returning else 14.))
    dy=s*(20.+6.*rank) if returning else s*(53.-rank*4.)
    return dx,dy
def taking_shape(c,f):
    if f<313.:
        exit=ease(f,300.,312.,(.62,.035,.23,1.))
        c.save()
        clip(c,0.,Y-83.,W,180.)
        morph.B.stamp(c,morph.B.locate(morph.END),morph.END,DARK,1.-exit*.62,
                      dy=-exit*184.,sy=1.-exit*.33)
        c.restore()
    base=(ORIGIN,BASE)
    for i,word in enumerate(D.words):
        rank=abs(i-3)
        f0=(312.,310.,307.,299.3,309.,313.,316.)[i]
        f1=f0+17.
        q=ease(f,f0,f1,(.39,.025,.22,1.))
        if q<.001:continue
        color=combine(SELECTION,DARK,smooth(f,321.+rank,339.))
        if rank:
            dx,dy=pair_shift(i,q)
            D.stamp(c,base,SIZE,color,smooth(q,.04,.57),word,dx=dx,dy=dy)
        else:
            c.save()
            clip(c,0.,Y-69.,W,146.)
            D.stamp(c,base,SIZE,color,1.,word,dy=(1.-q)*142.)
            c.restore()
def new_chat(c,f):
    # The input retains a flat field, 16 px corner radii and 2 px outline
    # at the New Chat reference scale. The full window outside this crop
    # stays outside the film. There is no floating panel or title bar.
    enter=ease(f,382.,414.,(.5,.015,.22,1.))
    body=ease(f,386.,416.,(.52,.01,.23,1.))
    fold=fast(f,483.,501.)
    up=push(f,486.,505.)
    header=smooth(f,398.,411.)*(1.-smooth(f,482.,490.))
    low=smooth(f,405.,420.)*(1.-smooth(f,480.,490.))
    if enter<.001:return
    c.save()
    c.translate(0.,-up*635.)
    local(c,IX,IY,K)
    x1=lerp(-17.,0.,body)
    x2=lerp(IW+25.,IW,body)
    top=lerp(IH*.5-29.,0.,enter)
    bottom=lerp(IH*.5+29.,IH,body)
    w=x2-x1
    h=bottom-top
    radius=16.
    a=smooth(f,385.,403.)*(1.-fold)
    rect(c,x1,top,w,h,FIELD,a,radius)
    rect(c,x1,top,w,h,BORDER,a,radius,stroke(BORDER,1.9,a))
    # Panel header and environment controls.
    yh=-35.-(1.-header)*12.
    rect(c,2.,yh-22.,136.,44.,0xEEEEEE,header,8.5)
    label(c,'New Chat',23.8,14.,yh+1.,BODY,header,weight=582,track=-.006)
    more(c,IW-63.,yh,DIM,header)
    close(c,IW-19.,yh,DIM,header)
    local_source(c,35.,IH+37.+(1.-low)*10.,low)
    sy=IH-37.+(1.-body)*10.
    late=smooth(f,402.,417.)*(1.-smooth(f,483.,492.))
    if late>.001:
        rect(c,17.,sy-20.,163.,40.,ACTIVE,late,20.)
        infinity(c,49.,sy,late)
        down(c,158.,sy,SYMBOL,late)
        label(c,'Auto',22.6,196.,sy+.4,DIM,late,weight=445,track=-.003)
        down(c,267.,sy,DIM,late)
        picture(c,IW-93.,sy,late)
    down_beat=smooth(f,476.,479.)*(1.-smooth(f,479.,484.))
    busy=smooth(f,479.,484.)
    submit(c,IW-37.,sy,20.,low if f<479. else 1.-fold,down_beat,busy,SEND)
    c.restore()
    c.restore()
def statement(c,f):
    squeeze=ease(f,378.,413.,(.51,.008,.28,1.))
    leave=push(f,486.,505.)
    a=1.-smooth(f,484.,496.)
    if a<.002:return
    # Match the full advance of the public app face at the instant of the cut.
    width=lerp(D.width*SIZE,PROM.width*UI_TEXT,squeeze)
    x=lerp(ORIGIN+D.ink[0]*SIZE,IX+24.*K,squeeze)
    y=lerp(Y,IY+35.*K,squeeze)-leave*635.
    # Retain this exact sentence. As the box closes, its letter forms
    # settle into the UI face while the cap height keeps changing smoothly.
    transfer.transfer(c,D,PROM,progress(f,386.,413.),x,y,width,combine(DARK,BODY,squeeze),a)
    height=width/PROM.width
    if f>406. and f<480.:
        caret=smooth(f,405.,412.)*(1.-smooth(f,429.,434.)+smooth(f,451.,455.))
        rect(c,x+width+5.5,y-height*.55,4.2,height*1.03,BODY,caret)
def agent_link(c,f):
    if f<402.:return
    fresh=smooth(f,402.,415.)
    q=ease(f,481.,511.,(.5,.02,.20,1.))
    sy=IY+(IH-37.)*K+.8*K
    sx=IX+74.*K
    target=AGENT_HEADING.words[0]
    tx,ty=AGENT_HEADING.locate(AGENT_SZ,X,AGENT_Y)
    end=(tx+target.ink[0]*AGENT_SZ,ty+target.cy*AGENT_SZ)
    x,y=curve((sx,sy),(sx,sy-126.),(end[0]-19.,end[1]),end,q)
    hue=combine(0x696968,DARK,smooth(f,484.,501.))
    w=lerp(UI_AGENT.width*22.55*K,target.w*AGENT_SZ,q)
    transfer.transfer(c,LABEL_AGENT,UI_AGENT,1.-progress(f,484.,506.),x,y,w,hue,fresh,474)
def ask(c,f):
    if f<336.:taking_shape(c,f)
    elif f<378.:D.stamp(c,(ORIGIN,BASE),SIZE,DARK)
    else:
        c.clear(color(combine(PAPER,SURFACE,smooth(f,382.,405.)*(1.-smooth(f,486.,501.)))))
        new_chat(c,f)
        statement(c,f)
        agent_link(c,f)
    if 325.<f<497.:arrow(c,arm(f),1.-smooth(f,482.,497.))
def expose():
    b=Board(1080)
    ask(b.c,445)
    b.save('proofs/ask.jpg')
    print(IX,IY,UI_TEXT,PROM.width*UI_TEXT)
if __name__=="__main__":expose()
