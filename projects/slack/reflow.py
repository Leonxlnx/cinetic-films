"""Opening. The words supply the positions of the two speakers."""
from studio import *
from voice import say,aperture,flank,speaking_ink,foil,inkspur,ORANGE,AZURE,MULBERRY,FROST
from transfer import push,write,dotscreen
from opening import PULP,VIOLET,AQUA,TITLE,plan,positions,channel_title
from team import avatar,CHIPS
from counterlift import lift

def advance(line,bits,scales):
    occupied=bits[0].w
    for j,d in enumerate(scales):
        occupied+=(bits[j+1].r-bits[j].r)*d
    return CX-bits[0].l-occupied*.5

def rolling(c,part,x,baseline,progress,tint,sign=1,ink=0xE0633E,floor=0):
    """The incoming edge of a word touches first. Hold the full shape once down."""
    if progress<.001:return
    if progress>.998:
        part.draw(c,x,baseline,tint,'center','baseline')
        return
    q=progress
    w=part.w
    h=part.h
    r=1-q
    z=.63+.37*progress
    y0=baseline+part.b+sign*floor*(1-q)
    with save(c,x,y0,z,0,zy=.045+.955*sqrt(q)):
        # Latent ink resolves from the foot of the impression.
        c.skew(r*.035*sign,0)
        c.translate(-part.cx,-part.b)
        mark(c,part.path,blend(ink,tint,ease(q,0,.98)),blur=1.44*r)

KEYS=((41.8,43.14),(43.32,46.05),(46.41,48.14),(48.64,50.14),(50.91,52.78))

def first_motion(t):
    return swing(t,19,32.1,.42,2.1,2.5),swing(t,26,38.5,.4,2.,2.7),swing(t,34,47.6,.48,2.,3.3)

@lru_cache(maxsize=1)
def guide():
    """Five stops sampled in device space, preserving the ink gap as the line moves."""
    a=plan()[0]
    bits=a.parts('Talk','where','you','type.')
    g=bits[-1]
    plates=[v.path.computeTightBounds() for v in g.marks]
    boundaries=[(l.right()+r.left())*.5 for l,r in zip(plates,plates[1:])]+[g.width+g.size*.076]
    edge=advance(a,bits,first_motion(KEYS[0][0]))+g.l
    hits=[]
    for (down,up),stop in zip(KEYS,boundaries):
        post=advance(a,bits,first_motion(up))+stop
        hits.append((down,up,edge,post))
        edge=post
    return tuple(hits)

def type_head(t):
    for down,up,start,stop in guide():
        if t<=up:return mix(start,stop,ease(t,down,up))
    return guide()[-1][-1]

def pass_voice(c,t,mode,loc,y,z,next_edge,first):
    """The first thin voice lobe lifts off its train and becomes the insertion stroke."""
    from voice import column
    x,mid,r,w,i,d,f,b=first
    wgt=ease(t,35.,41.8)
    dest=mix(next_edge,type_head(41.8)+5,ease(t,40.5,41.8))
    snap=swing(t,35.,40.8,.47,1.97,1.82)
    at=mix(loc+x*z,dest,snap)
    mid=mix(y+mid*z,CY-plan()[0].cy-TITLE*.322,wgt)-21.*sin(snap*pi)
    height=mix(r*z,TITLE*.95*.5,wgt)+15*sin(wgt**2*pi)
    wi=mix(w*z,TITLE*.065,wgt)
    column(c,mode,at,mid,height,wi,blend(i,AQUA,wgt),d,f*(1-wgt),b)

def entry(c,t,mode=1):
    a=plan()[0]
    talk,where,you,term=a.parts('Talk','where','you','type.')
    box(c,0,0,W,H,VIOLET)
    if t<17.15:
        with save(c,CX,CY):aperture(c,t,mode)
        return
    q=say('Talk',300)
    # Width and optical center are computed in the final typesetter's coordinates.
    sw=first_motion(t)
    mx=advance(a,(talk,where,you,term),sw)-CX
    sz=mix(300/TITLE,1,swing(t,18.05,34.2,.413,2,2.04))
    base=-mix(talk.cy,a.cy,ease(t,19,36))
    width_left=mx+talk.l
    width_right=-width_left
    with save(c,CX,CY,sz):
        talk.draw(c,mx,base,PULP,'origin','baseline')
        for k,(g,start,duration) in enumerate(((where,27.5,6.6),(you,33.6,6.4))):
            f=out(t,start,start+duration,2.1)
            if f<=0:continue
            tr=sw[k]
            ix=mx+g.cx-.28*(1-tr)*g.w
            rolling(c,g,ix,base,f,PAPER,-1,AQUA)
        if t>=41.8:
            w=u(t,41.8,53.)
            x=write(c,term,mx,base,w,blend(0x87DAFF,PULP,ease(t,63,79)),
                    AQUA,front=False,edge=type_head(t)-CX-mx)
            x+=5
            if t<116:
                press=ease(t,84,108)
                stem=TITLE*.95
                roll=1+.22*oscill(t,53.0,12,7)
                height=mix(roll*stem*.5,181,press)
                opacity=1.-.06*ease(t,41.8,43.7)-.865*ease(t,67,71)+.865*ease(t,78,82)
                if t>86:
                    for j in range(1,9):
                        progress=ease(t,86+j*.65,99+j*.65)
                        r=progress*(77+68*sin(.64*j+t*.16)**2)*ease(j,9,1)
                        col=stops(j/8,AZURE)
                        inkspur(c,x+j*16,base-49,r,11,col,fine=.92)
                center=mix(base-TITLE*.322,0.,press)
                w=TITLE*.065+press*5
                box(c,x-w/2,center-height,w,height*2,AQUA,w*.34,opacity)
    # The outer sound is allowed to retreat only until the edge of the live line.
    fade=1-ease(t,19.5,35.6)
    if fade>0:
        origin=CX+sz*width_left
        z=min(1.,(origin-51)/600)
        with save(c,origin,CY+sz*(base+talk.cy),max(.01,z)):
            flank(c,-1,-5,0,t,1,fade,span=879-q.w*.5-5,pitch=15,mode=mode)
    tail=1-ease(t,28.,45.)
    if tail>0:
        loc=CX+sz*width_right
        z=min(1.,(W-loc-34)/600)*tail**.32
        leading=[] if t>=35. else None
        y=CY+sz*(base+talk.cy)
        with save(c,loc,y,max(.01,z)):
            flank(c,1,5,0,t,1,tail,span=879-q.w*.5-5,pitch=15,mode=mode,extract=leading)
        if leading and t<41.8:
            pass_voice(c,t,mode,loc,y,z,CX+mx+term.l+5,leading[0])

def blade(c,t,variation=0):
    """The charged insertion stroke clears the old ink in the paper direction."""
    old=plan()[0]
    right=CX-old.cx+old.width+old.size*.076+5
    radiance=swing(t,106,118.5,.44,2.0,2.75)
    x0=right-7
    if t<=106:return
    if t<118.5:
        height=mix(179,832,radiance)
        wi=mix(14,W-x0+238,radiance)
        rd=mix(7,67,sin(radiance*pi))
        with save(c):
            z=ease(radiance,.3,1.)
            sh=linear((x0,0),(x0+wi,0),[AQUA,blend(AQUA,PULP,z),PULP],[0,.32,1])
            box(c,x0,CY-height,wi,height*2,sh,rd)
        return
    if variation==0:
        from blade import ink
        return ink(c,t,x0,PULP,AQUA)
    q=swing(t,118.5,135.2,.458,2.,2.5)
    origin=mix(x0,-226,q)
    s=sin(q*pi)**.57
    # The middle hits first. The corners press through later.
    rush=sin(q*pi)
    # Smooth front with a second, lower tension return.
    def f(y):
        k=(y-CY)/CY
        return origin+109*rush*(1.54*k*k+sin(5.*k-3.1*q)*.31)+36*rush*sin(9*k+q*7.)-173*rush
    pts=[(f(y),y) for y in range(-32,H+65,8)]
    shape=path(pts+[(W+32,H+64),(W+32,-32)],True)
    clean=linear((origin-94*rush,0),(origin+214*rush+1,0),[blend(0xB9ECFD,PULP,q),PULP])
    mark(c,shape,clean)
    if t>133.8:return
    if variation==0:
        # A continuous tapered ink roll, each edge calculated from the same stroke.
        a=[(x+64*s,y) for x,y in pts]
        stripe=path(pts+a[::-1],True)
        mark(c,stripe,linear((0,-32),(0,H+32),[0x25B9E6,AQUA,0x68C4FF,0x237CC3]))
        mark(c,pts,FROST,2.4,.85*s)
        # Angled dots are attached to the foremost part of the curved blade.
        # Row coordinates remain fixed in paper space.
        if s>.001:
            step=15.
            for j in range(-2,78):
                y=j*step
                spot=f(y)
                width=(68+45*bump((y-418)/154))*s
                n=max(1,int(width/step)+1)
                for k in range(n):
                    x=spot-(k-.05)*step+(j%2)*step*.46
                    uv=sat((spot-x)/max(1,width))
                    if uv<.999:
                        disc(c,x,y,step*.53*(1-uv)**.57,blend(0xBFEFF6,0x1B9BDB,uv))
    else:
        mask=linear((0,0),(0,H),[0x624FA6,0x1D7FF2,0x6CE1FF,0x0B66A2])
        for gap in (0.,21.,46.,74.,111.):
            a=[(x+gap*s,y) for x,y in pts]
            mark(c,a,mask,(27.-gap*.228)*s+.7,.96)

def tint_start(t,word):
    # Carry the huddle ink into the counter shot.
    return blend(0x126BC0,VIOLET,ease(t,144,157)) if word==3 else VIOLET

def start_words(t):
    _,a,_,_=plan()
    bits=a.parts('Start','a','Slack','huddle.')
    sw=(ease(t,124,134),swing(t,125,140,.42,1.63,2.),swing(t,132,147,.46,1.81,2.42))
    xx=advance(a,bits,sw)
    yy=CY-a.cy
    for j,g in enumerate(bits):
        on=(124.8,128.8,132.5,139.5)[j]
        end=on+7.7
        f=out(t,on,end,2.3)
        if f<=0:continue
        color=tint_start(t,j)
        at=xx+g.cx
        if j==0:
            at+=186*(1-swing(t,on,on+8.2,.38,1.44,2.6))
        if j>0:at-=.25*g.w*(1-sw[j-1])
        # Counter the trailing curl of the t on the first tenth turn.
        if j==1:at+=34.*(1.-out(t,on,on+4.4,1.66))
        yield g,at,yy,f,color

def start(c,t):
    for g,at,yy,f,color in start_words(t):
        rolling(c,g,at,yy,f,color,-1,AQUA)

def metrics():
    # The original counters in the adjacent lowercase ds determine the two stages.
    line=plan()[1]
    result=[]
    for n in range(2):
        ps=line.pick('d',n).path
        contours=[]; pts=[]
        for verb,xy in ps:
            if verb==sk.Path.kMove_Verb:pts=[]
            pts.extend((v.x(),v.y()) for v in xy)
            if verb==sk.Path.kClose_Verb:
                l=min(x for x,y in pts);r=max(x for x,y in pts)
                t=min(y for x,y in pts);b=max(y for x,y in pts)
                contours.append((r-l,b-t,CX+(l+r)*.5-line.cx,CY+(b+t)*.5-line.cy))
        w,h,x,y=min(contours)
        result.append((x,y,min(w,h)))
    return tuple(result)
POCKETS=metrics()

def wordmove(t):
    old,new,(start,end,_)=positions()
    ax=old[1].cx+start[0];bx=new[1].cx+end[0]
    p=swing(t,204,226,.46,2.14,2.94)
    dotx=mix(ax,bx,p)
    dy=mix(start[1],end[1],p)
    return dotx-old[1].cx, dotx-new[1].cx, dy

def counter(c,t,j):
    tx,bx,ty=wordmove(t)
    old=plan()[1]
    x,y,d=POCKETS[j]
    x+=tx-CX+old.cx
    a=153+j*17
    r=ease(t,a,a+17)
    if r<=0 or t>199+j*4:return
    s=(d+.2)*(1+oscill(t,a+17,10,5)*.084)*r
    disc(c,x,y,s*.5,CHIPS[j])
    size=d*.99*ease(t,a+9,a+21)
    if size>0:
        with save(c):
            c.clipPath(sk.Path().addCircle(x,y,d*.493),doAntiAlias=True)
            avatar(c,j,x-.5*size,y-.5*size,size,.499)

def interaction(c,t,mode=1,take=1):
    old,new,(start,end,_)=positions()
    tx,bx,ty=wordmove(t)
    for j in (0,1):counter(c,t,j)
    old[1].draw(c,tx,ty,VIOLET,'origin','baseline')
    for j in [0,2,3]:
        half=old[j]
        f=ease(t,204.7+1.84*j,212+1.85*j)
        if take and j==3 and 199.<t<210.22:
            lift(c,t,plan()[1],POCKETS,tx,ty,VIOLET,1. if take==1 else .59)
        elif f<1:
            rolling(c,half,tx+half.cx,ty,1-f,tint_start(t,j),1,0xD24B70,9)
        run=new[j]
        go=212.25+1.85*j
        p=out(t,go,go+11,1.97)
        if p>0:
            col=VIOLET
            if j>1:
                col=blend((0xBF2350 if j==2 else 0x1262AF),VIOLET,ease(t,255,269))
            ix=bx+run.cx
            if j==0:
                rolling(c,run,ix,ty,p,col,-1,0x118EDA)
            else:
                if p>=.9999:run.draw(c,ix,ty,col,'center','baseline')
                else:
                    # Small voice slivers are themselves the incoming lettering.
                    with save(c,ix,ty+run.cy,1,0,zy=sqrt(p)):
                        half=run.h*.6
                        crop(c,-run.w*.5-9,-half,run.w+18,2*half,0,False)
                        palette=(((0xC9144A,0xFE8662),)*2 if j==2 else ((0x1E6AAF,0x56ACEB),)*2)
                        speaking_ink(c,run,t,p,.22,pitch=9,mode=mode,bg=PULP,fg=col,palette=palette)

def location(t,j,take=1):
    x,y,d=POCKETS[j]
    x+=wordmove(min(t,199+4*j))[0]-CX+plan()[1].cx
    go=199+j*4
    p=swing(t,go,232+j*2,.412,1.9,2.37)
    q=sin(pi*p)
    if j==0:
        tx=89 if take else 120
        mx,my=cubic((x,y),(x-tx,y-413),(546,118),(392,536),p)
    elif take:
        mx,my=cubic((x,y),(x+62,y-406),(1804,348),(1528,536),p)
    else:
        mx,my=cubic((x,y),(x+338,y-155),(1662,289),(1528,536),p)
    size=mix(d*.99,163,ease(t,go,go+22))
    rot=0
    return mx,my,size,.49-.341*ease(t,go+5,go+27)

def speakers(c,t,take=1):
    for j in (0,1):
        go=199+j*4
        if t<=go:continue
        x,y,d,r=location(t,j,take)
        if take:
            stroke=ease(t,go,go+2.55)*ease(t,go+6.46,go+4.1)
            if stroke>.001:
                disc(c,x,y,d*.5+4.2*stroke,PULP)
        pulse=voice=0
        if t>=228:
            q=t-j*14
            pulse=(.096*bump((q-235)/4.3)+.043*bump((q-244)/3.1)+.063*bump((q-259)/3.8))*ease(t,271,265)
            voice=52*min(1,pulse*12)
        d*=1+pulse
        avatar(c,j,x-d*.5,y-d*.5,d,r)
        if voice>1:
            s=-1 if not j else 1
            q=t-j*14
            for n in range(6):
                a=x+s*(d*.5+21+n*16)
                k=1-n*.125
                h=voice*k*(.76+.31*cos(.36*q+n))
                inkspur(c,a,y,h,min(11,2*h),stops(n/5,AZURE if j else ORANGE),fine=.15)

def frame(c,t,mode=1):
    if t<=135.1:
        entry(c,t,mode)
        blade(c,t)
    else:box(c,0,0,W,H,PULP)
    if 124<t<151:start(c,t)
    if 151<=t<278:interaction(c,t,mode)
    if 278<=t<287:
        q=plan()[2]
        rolling(c,q,CX,CY-q.cy,1-ease(t,278,287),VIOLET,-1,BLUE)
    if 199<t<301:speakers(c,t)
    if t>=280:channel_title(c,t)
    
def study():
    tlist=(0,22,32,49,74,108,124,128,141,175,194,215,243,272,298)
    print('pockets',POCKETS)
    s,c=page(3*W,5*H,.236,PULP)
    for j,t in enumerate(tlist):
        with save(c,W*(j%3),H*(j//3)):
            crop(c,0,0,W,H,0,False)
            frame(c,t)
    export(s,D/'cache'/'opening-B.png')
if __name__=='__main__':study()
