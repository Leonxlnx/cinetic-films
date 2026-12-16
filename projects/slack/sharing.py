"""A matched application share and the other participant's drawing.

The already aligned cover plates become a single shared screen at desktop
scale. Only the enclosing huddle is revealed. The cover coordinates, cursor
and freehand mark then share one camera until the editors make the choice.
"""
from studio import *
from voice import say,AZURE,ORANGE
from sharedview import *
from sharedview import active as show_call
from choice import choices,question
from duet import CW,CH,FELT,edition,plate_position
from transfer import push,screen
from reflow import rolling
from nib import heading as write_heading
from opening import PULP,VIOLET

SHARE=say('Share your screen.',150.,word=.046)
SHOW=SHARE.parts('Share','your','screen.')
DRAW=say('Draw right on it.',141.)
DO=DRAW.parts('Draw','right','on it.')
LIFT=870.
MATCH=911.

def zoom(t):
    # Side-by-side mockups reach the exact pitch of the shared view.
    late=swing(t,MATCH,955.,.39,2.14,2.86)
    q0=.633/(PW/CW)
    initial=(CX-SX*q0,693.-SY*q0,q0)
    medium=(CX-1.855*RW*.5,231.,1.855)
    x,y,z=vblend(initial,medium,late)
    x+=7.*sin(pi*late)
    y+=18.*sin(pi*late)
    # A short optical move into the pencil. The heading stays within the crop.
    close=swing(t,967.,1002.,.474,2.,2.83)
    z_near=4.123
    target=(-313.6*z_near,82.,z_near)
    x,y,z=vblend((x,y,z),target,close)
    # The return is led by the upper-right shared-screen controls.
    fall=swing(t,1032.,1071.,.452,2.04,2.98)
    x,y,z=vblend((x,y,z),(84.,207.,2.294),fall)
    x-=58.*ease(t,1071.,1158.)
    y-=3.*sin(pi*ease(t,1071.,1158.))
    return View(x,y,z)

def place(t,id):
    a=plate_position(t,id)
    q=zoom(t)
    px,py=q.p(*art_center(id))
    b=(px,py,q.z*PW/CW)
    p=swing(t,873.+id*1.6,MATCH,.39,2.2,3.)
    x,y,z=vblend(a,b,p)
    x+=(1 if id else -1)*20.*sin(pi*p)
    y+=35.*sin(pi*p)**1.4
    return x,y,z

def gift(c,t):
    for j in (0,1):
        with save(c,*place(t,j),origin=(CW*.5,CH*.5)):
            edition(c,j)

def wipe(t,take=0):
    q=zoom(t)
    dx,dy=q.p(*PORT[:2])
    wx=q.z*PORT[2]
    h=q.z*PORT[3]
    if take==1:
        x0=swing(t,913.,929.,.31,1.98,2.83)
        y0=swing(t,918.,943.,.33,2.1,2.52)
        x1=swing(t,917.,946.,.38,1.89,2.71)
        y1=swing(t,912.,933.,.353,2.8,2.55)
    else:
        x0=swing(t,916.,940.,.42,2.09,2.41)
        y0=swing(t,912.,936.,.46,2.,2.05)
        x1=swing(t,917.,943.,.36,2.17,2.61)
        y1=swing(t,919.,944.,.41,1.9,2.18)
    l=mix(-98,dx,x0);r=mix(W+98,dx+wx,x1)
    top=mix(-82,dy,y0);bottom=mix(H+112,dy+h,y1)
    avg=(x0+x1+y0+y1)*.25
    rad=mix(23.,9.5*q.z,avg)+(49. if take else 4.)*sin(pi*avg)
    return l,top,r-l,bottom-top,rad

def share_title_old(c,t,fg=PULP):
    if not 883.<t<985.:return
    intro=swing(t,883.,907.,.391,1.75,2.52)
    y=mix(360.,111.,intro)
    part_a=ease(t,885.,901.)
    part_b=ease(t,891.,911.)
    width=SHOW[0].w+part_a*(SHOW[1].r-SHOW[0].r)+part_b*(SHOW[2].r-SHOW[1].r)
    x=CX-SHOW[0].l-width*.5
    b=y-SHARE.cy
    for j,run in enumerate(SHOW):
        go=884.+6.2*j
        p=out(t,go,go+11.5,2.3)
        if p<.001:continue
        row=968.+j*2.7
        r=ease(t,row,row+11.)
        if r>.998:continue
        xx=x+run.cx
        if p<1:
            # The upper row clears outward in the same direction as the reveal.
            with save(c,xx,b+run.cy,1.,0,zy=.77+.23*p):
                f=.47*run.w*(1-p)
                crop(c,-run.w*.5+f-1,-run.h*.5-2.,run.w-2*f+2.,run.h+4.,0,False)
                run.draw(c,0.,-run.h*(1-p),fg)
        else:
            with save(c):
                crop(c,xx-run.w*.5-3.,b+run.t-3.,run.w+6.,run.h+6.,0,False)
                run.draw(c,xx,b-(run.h+5.)*r,fg,'center','baseline')

FACELET=tuple((SHARE.span(i,i+1),0 if i<=4 else 1 if i<=9 else 2) for i,a in enumerate(SHARE.text) if a!=' ')

def share_title(c,t,fg=PULP,style=2):
    if not style:return share_title_old(c,t,fg)
    if not 883.<t<985.:return
    intro=swing(t,883.,907.,.391,1.75,2.52)
    y=mix(348.,111.,intro)-48.*ease(t,968.,984.)
    part_a=ease(t,885.,901.)
    part_b=ease(t,891.,911.)
    width=SHOW[0].w+part_a*(SHOW[1].r-SHOW[0].r)+part_b*(SHOW[2].r-SHOW[1].r)
    x=CX-SHOW[0].l-width*.5
    b=y-SHARE.cy
    if 911.<=t<=968.:
        SHARE.draw(c,x,b,fg,'origin','baseline')
        return
    if style==1:
        for i,g in enumerate(SHOW):
            on=884.+6.2*i
            off=968.+2.7*i
            q=out(t,on,on+11.5,2.3)*(1.-ease(t,off,off+11.))
            if q>.003:rolling(c,g,x+g.cx,b,q,fg,-1,0x82D3FF if t<911. else fg)
        return
    for g,i in FACELET:
        # The phrase opens in three short sweeps above the two designs.
        # The final argument is projected about the baseline of the line.
        u=(g.cx-SHOW[i].l)/SHOW[i].w
        head=884.+5.95*i+4.46*u
        if g.text=='.':head-=.6
        off=968.+2.72*i+2.32*u
        entry=out(t,head,head+7.86,2.14)
        q=entry*(1.-ease(t,off,off+7.63))
        if q<.007:continue
        color=blend((0xFFBB94,0xE2EAFC,0x80CEFF)[i],fg,ease(entry,.14,.95))
        with save(c,x+g.cx,b,.88+.12*q,0.,zy=q,origin=(g.cx,0.)):
            mark(c,g.path,color)

def glaze(c,t,take=0):
    q=zoom(t)
    if t<912.:
        box(c,0,0,W,H,FELT)
        question(c,t,place)
        share_title(c,t)
        gift(c,t)
        return
    box(c,0,0,W,H,PULP)
    with q.draw(c):
        box(c,0,6,RW,RH,0x291832,12,.132,blur=14.)
        show_call(c,t)
    if t<985:share_title(c,t,VIOLET)
    if t<946.:
        l,y,w,h,r=wipe(t,take)
        with save(c):
            crop(c,l,y,w,h,r)
            box(c,l,y,w,h,FELT)
            share_title(c,t,PULP)
            gift(c,t)
        if take and t<944.:
            amount=sin(pi*ease(t,912.,944.))
            # A brief change of stock along the edge where it meets the surround.
            if amount>.01:
                p=rec(l,y,w,h,r)
                mark(c,p,0xE3845A if take else 0x7ACAFB,3.8*amount,amount*.89)

def drawing_title(c,t):
    if t<1051. or t>=1197.:return
    a,b,d=DO
    q=swing(t,1058.,1079.,.44,2.,2.61)
    q2=swing(t,1065.,1085.,.396,1.95,2.82)
    w=a.w+(b.r-a.r)*q+(d.r-b.r)*q2
    x=CX-w*.5-a.l
    y=101.-DRAW.cy
    if t<1082.:
        write_heading(c,t,DRAW,DO,x,y,VIOLET,AMBER)
    elif t<1180.:
        DRAW.draw(c,x,y,VIOLET,'origin','baseline')
    else:
        for i,g in enumerate(DO):
            a=1180.+i*2.
            f=ease(t,a,a+12.4)
            if f<.795:
                with save(c):
                    crop(c,x+g.l-2.,y+g.t-3.,g.w+4.,g.h+6.)
                    g.draw(c,x,y+f*(g.h+5.),VIOLET,'origin','baseline')
def share(c,t,take=0):
    if t<=870.:
        choices(c,t)
        return
    glaze(c,t,take)
    if t>1051.:drawing_title(c,t)

def test():
    moments=(878,895,914,926,937,959,984,1017,1037,1059,1077,1114,1162,1186,1197)
    s,c=page(W*3,5*H,.237,PULP)
    for i,t in enumerate(moments):
        with save(c,W*(i%3),H*(i//3)):
            crop(c,0,0,W,H,0,False)
            share(c,t)
    export(s,D/'cache'/'sharing-A.png')
if __name__=='__main__':test()
