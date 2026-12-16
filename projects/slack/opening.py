"""The typed line and the call, before entry into the channel."""
from studio import *
from voice import say,aperture,flank,speaking_ink,foil,inkspur,ORANGE,AZURE,MULBERRY,FROST
from transfer import push,write,dotscreen

VIOLET=MULBERRY
PULP=0xFFFAF1
AQUA=0x9DE5FF
TITLE=148
WARM_INK=0xE44A3E
COOL_INK=0x0C6BCD
def plan():
    first=optical_pairs(say('Talk where you type.',TITLE,word=.046),(('ty',.014),))
    second=optical_pairs(say('Start a Slack huddle.',TITLE),(('rt',.028),))
    third=say('It’s a live call',TITLE)
    fourth=say('right in your channel.',139)
    return first,second,third,fourth
def bounds(q,strings,x=CX):
    ox=x-q.cx
    return [(g.text,round(ox+g.l,2),round(ox+g.r,2)) for g in q.parts(*strings)]

def early(c,t,mode=1):
    q=say('Talk',300)
    # A speaking note is set down at the precise position of the final first word.
    h,_,_,_=plan()
    a,b,d,e=h.parts('Talk','where','you','type.')
    ox=CX-h.cx;oy=CY-h.cy
    box(c,0,0,W,H,VIOLET)
    if t<17.15:
        with save(c,CX,CY):aperture(c,t,mode)
        return
    slide=swing(t,20.1,43.85,.426,2.4,3.8)
    sz=mix(300/TITLE,1,swing(t,21.2,42.6,.41,2.1,3.6))
    anchored=mix(CX,ox+a.cx,slide)
    base=mix(CY-q.cy,oy,ease(t,21.3,40.5))
    rest=oscill(t,43.85,13,6.6)*2.1
    anchored-=rest
    direct=q.w*.5+5
    with save(c,anchored,base,sz):
        a.draw(c,0,0,PAPER,'center','baseline')
    fade=1-ease(t,19.5,35.6)
    if fade>0:
        with save(c,anchored,base+a.cy*sz,sz*TITLE/300):
            flank(c,-1,-direct,0,t,1,fade,span=879-direct,pitch=15,mode=mode)
    right=mix(CX+direct,ox+e.r+52,ease(t,22,44.5))
    fade=1-ease(t,27,48)
    if fade>0:
        with save(c,right,mix(CY,oy+e.cy,ease(t,21,41)),max(.12,fade**.5)):
            flank(c,1,0,0,t,1,fade,span=879-direct,pitch=15,mode=mode)
    for k,(g,start,power,delay) in enumerate(((b,29.3,67,0),(d,35.4,48,.6))):
        f=ease(t,start,start+7.7)
        if f<=0:continue
        xx=ox+g.cx+(1-slide)*a.w*.32+power*(1-f)
        y=oy+mix(36+delay*13,0,f)
        left=anchored+a.w*.5*sz+9.
        bound=min(xx+g.w/2+2,mix(xx-g.w*.5,xx+g.w*.5+4,out(t,start,start+9,1.56)))
        if bound>left:
            with save(c):
                crop(c,max(left,xx-g.w*.5-6),y+g.t-4,bound-max(left,xx-g.w*.5-6),g.h+8)
                printline(c,g,xx,y,blend(0x74D7FF,PAPER,ease(t,start+1,start+14)),base='baseline',blur=1.6*(1-f))
    if t>41.8:
        n=u(t,41.8,53.)
        tone=blend(0x8ED7FF,PAPER,ease(t,66,79))
        edge=write(c,e,ox,oy,n,tone,0x98DFFF,.065,ease(t,41.8,44.3),front=False)
        # Keep the insertion point past the full stop. The stop always belongs to the word.
        growth=ease(t,86,109)
        h=TITLE*.95
        scale=1+.2*oscill(t,52.8,16,8)
        center=oy-TITLE*.322
        w=TITLE*.064+growth*4.85
        edge+=5
        lit=blend(PAPER,AQUA,.9)
        shadow=.94-.88*ease(t,67,71)+.88*ease(t,79,82)
        if t<110:
            y=mix(center,CY,growth)
            rh=mix(scale*h*.5,186,growth)
            if t>87:
                amp=ease(t,87,104)
                for j in range(1,8):
                    r=amp*(89+83*sin(.65*j+t*.17)**2)*ease(j,8,2)
                    x=edge+j*16
                    inkspur(c,x,y,r,w*.71,stops(j/7,AZURE),fine=.6)
            box(c,edge-w/2,y-rh,w,2*rh,lit,w*.35,shadow)
        else:
            q=swing(t,110,117.5,.4,1.82,3.4)
            rightgap=1.-q
            for j in range(1,8):
                r=(89+83*sin(.65*j+t*.17)**2)*ease(j,8,2)
                x=edge+j*16
                inkspur(c,x,CY,r,w*.71,stops(j/7,AZURE),fine=.6)
            rh=mix(186,690,q)
            box(c,edge-w*.5,CY-rh,w+(W-edge+40)*q,rh*2,blend(lit,PULP,q),w*.48+67*sin(q*pi))
        return edge

def new_lines():
    _,a,b,c=plan()
    return a,b,c

def positions():
    a,b,c=new_lines()
    from_bits=a.parts('Start','a','Slack','huddle.')
    to_bits=b.parts('It’s','a','live','call')
    return from_bits,to_bits,[(CX-r.cx,CY-r.cy) for r in (a,b,c)]

def field(c,t):
    # The edge that cleared the last word still carries the contact print.
    if t<117:return
    q=swing(t,117.,133.8,.46,2.47,2.25)
    e=plan()[0]
    start=CX-e.cx+e.width+e.size*.076+5-TITLE*.064*.5-2.4
    x=mix(start,-115,q)
    box(c,x,-40,W-x+180,H+80,PULP)
    if q<1:
        gain=sin(q*pi)**.57
        band=mix(6,131,gain)
        with save(c,x,0):
            box(c,-8,-20,11,H+40,blend(PULP,AQUA,gain))
            if gain>.005:
                # The leading edge is a continuous row of half-tones in one ink.
                img=dotscreen(AQUA,13,10)
                with save(c,35*gain,H+60,gain,180,zy=1):
                    for y in range(0,1250,img.height()):
                        c.drawImage(img,0,y,sk.SamplingOptions(sk.FilterMode.kLinear))
                lens=linear((0,0),(band,0),[AQUA,0xDAF6FF,PULP])
                box(c,-2,0,band+2,H,lens)

def open_title(c,t):
    (start,a,slack,huddle),_,(oxyp,_,_)=positions()
    ox,oy=oxyp
    with save(c):
        for j,(word,r0,r1) in enumerate([(start,126,139),(a,128,141),(slack,131,144),(huddle,134,147)]):
            f=out(t,r0,r1,2.65)
            if f<=0:continue
            wpc=word.w*.5
            top=oy+word.t
            color=blend(BLUE if j==3 else VIOLET,VIOLET,ease(t,149,164))
            dx=mix(48,0,f)
            ix=ox+word.cx
            iy=oy+mix(48+6*j,0,f)
            with save(c):
                crop(c,ix-wpc-5,top-5,mix(1,word.w+10,ease(t,r0,r1-3)),word.h+9)
                printline(c,word,ix+dx,iy,color,base='baseline',blur=1.7*(1-f))

def soft_field(c,cx,cy,w,h,t,alpha,inks):
    if alpha<.003:return
    step=13.7
    n=int(w/step)
    left=cx-(n-1)*step*.5
    for j in range(n):
        xx=left+step*j
        p=j/(n-1)
        l=min(1.,.34+.56*bump((p-.25-.1*cos(t*.27))/.143)+.42*bump((p-.7-.12*sin(t*.21))/.138))
        s=sin(.91*j+.163*t)**2
        f=ease(p,-.04,.077)*ease(p,1.04,.923)
        hh=h*alpha*f*l*(.63+.37*s)
        ink=stops(p,inks)
        inkspur(c,xx,cy,hh,step*.76,ink,fine=.7,under=VIOLET)

def call(c,t,mode=1):
    old,new,(start,end,_)=positions()
    ox,oy=start
    dx,dy=end
    a,b=old[1],new[1]
    p=swing(t,206,228,.44,2.25,3.3)
    xa=mix(ox+a.cx,dx+b.cx,p)
    ya=mix(oy,dy,ease(t,206,228))
    q=ease(t,194,218)
    tx=xa-a.cx;ty=ya
    if t<215:
        live=old[-1]
        l,r=tx+live.l,tx+live.r
        amt=ease(t,150,170)*(1-q)
        # The response starts in the blind space under the word, follows
        # each syllable and returns to the x-height before the letters change.
        x=mix(l+(r-l)*.2,(l+r)*.5,out(t,150,173,2))
        w=(r-l)*(.34+.68*out(t,150,176,2.8))
        cy=ya+live.b+47+q*(live.cy-live.b-47)
        if amt>0:
            s=35*(.8+.24*sin(.24*t))
            soft_field(c,x,cy,w,s,t,amt,(0xF5A222,0xE34B45,0xCF245D,0x702377))
    # Retain exactly one 'a' at the point where both thoughts join.
    a.draw(c,xa,ya,VIOLET,'center','baseline')
    for j in (0,2,3):
        part=old[j]
        first=209+(j>1)*1.5+(j==3)*2.45
        f=ease(t,first,first+8)
        if f>=.999:continue
        ix=tx+part.cx;iy=ty
        with save(c):
            top=iy+part.t-4
            crop(c,ix-part.w/2-5,top,part.w+10,part.h+8)
            printline(c,part,ix,iy-f*part.h*1.18,blend(VIOLET,WARM_INK,f*.62),
                      base='baseline',blur=1.7*f)
    colon=0
    shift=xa-b.cx
    for j in (0,2,3):
        part=new[j]
        first=[214,0,214.2,217.2][j]
        f=out(t,first,first+10.2,2.85)
        if f<=0:continue
        ix=shift+part.cx
        if j==0:
            push(c,part,shift,ya,t,214,224,VIOLET,tail=1.6,distance=1.12)
        else:
            # The voice turns into the very words it describes.
            fade=ease(t,first,first+13.5)
            tone=0xBE265A if j==2 else 0x116CBC
            fg=blend(tone,VIOLET,ease(t,247,269))
            colors=((0x9A194E,0xFC6728,0xC52D54),(0x814EA3,0x0B65C0,0x0088D5))
            with save(c,ix,ya+part.cy):
                h=part.h*.5+1
                visible=ease(t,first-.1,first+4)
                crop(c,-part.w/2-10,-h*visible-7,part.w+20,(h*visible+7)*2,0,False)
                speaking_ink(c,part,t,fade,.54*visible,pitch=12,mode=mode,bg=PULP,fg=fg,palette=colors)
    if t>225:
        j=new[2]
        q1=ease(t,226,242)*(1-ease(t,256,274))
        soft_field(c,shift+j.cx,ya+j.t-56,j.w*.91,38,t-153,q1,(0xFC713C,0xC22651))
        k=new[3]
        q2=ease(t,234,248)*(1-ease(t,266,281))
        soft_field(c,shift+k.cx,ya+k.b+54,k.w*.84,48,t-160,q2,(0x8E498B,0x2357BE,0x0472BD))

def channel_title(c,t):
    q=new_lines()[2]
    s=swing(t,298,334,.407,2.42,3.23)
    scale=mix(1,.782,s)
    loc=mix(CY,198,s)
    j=1-ease(t,368,383)
    if j<.002:return
    with save(c,CX,loc,scale):
        if t<305:
            for i,part in enumerate(q.parts('right','in your','channel.')):
                at=280+2.18*i
                e=out(t,at,at+11.5,2.2)
                if e<.001:continue
                with save(c):
                    crop(c,-q.cx+part.l-2,-q.cy+part.t-5,part.w+7,part.h+10)
                    printline(c,part,-q.cx+part.cx,-q.cy+part.h*(1-e)*1.13,VIOLET,base='baseline',blur=(1-e)*1.3)
        else:
            printline(c,q,0,-124*(1-j),VIOLET,j,blur=(1-j)*2.3)

def paintframe(c,t,mode=1):
    if t<133.8:
        early(c,t,mode)
        if t>=117:field(c,t)
    else:box(c,0,0,W,H,PULP)
    if 126<t<149:open_title(c,t)
    if 149<=t<293:
        if t<278:call(c,t,mode)
        else:
            q=new_lines()[1]
            with save(c):
                crop(c,0,CY-q.h*.5-8,W,q.h+16)
                s=ease(t,278,289.5)
                printline(c,q,CX,CY-q.h*1.45*s,VIOLET,blur=s*2.7)
    if t>280:channel_title(c,t)
    
def study():
    q=plan()
    for x in q: print(x.text,round(x.w,2),round(x.h,2))
    tlist=(0,22,32,49,74,108,124,141,175,215,242,300)
    s,c=page(3*W,4*H,.236,PULP)
    for j,t in enumerate(tlist):
        with save(c,W*(j%3),H*(j//3)):
            crop(c,0,0,W,H,0,False)
            paintframe(c,t)
    export(s,D/'cache'/'opening-A.png')

if __name__=='__main__':study()
