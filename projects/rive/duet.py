"""Turn two pause bars into the double t in button, then bind their outer reach."""
from motion import *
import ui
import craft
@memo(1)
def phrases():
    first=Type('Now let the song',154)
    second=Type('play the button.',210)
    return first,second,first.part('Now let the'),first.part('song'),second.part((11,13))
def t_ink():
    return linear((1288,457),(1350,592),['#ED5219','#E92836','#B00746'])
def foldshade(c,p,a,side,op,shift):
    if op<=0:return
    if side==-1:
        pal=['#FFE385','#FFB42B','#FF6A34']
        secondary=linear((174,-20),(1008,892),['#FFE189','#FFAB31','#FF7625'])
        accent='#FFCD41'
    else:
        pal=['#F31244','#CE0845','#870E4D']
        secondary=linear((1064,0),(1920,924),['#DA0F4B','#C20944','#861344'])
        accent='#AB044C'
    fill(c,p,linear((1129,-177),(872,1279),pal,[0,.45,1]),op*.89)
    u=.34+shift*.07
    lane=sect(a,u)
    fill(c,slice_(np.r_[lane,a[25:]]),secondary,.65*op)
    inner=sect(a,.092+.091*shift)
    fill(c,slice_(np.r_[inner,a[25:]]),accent,.43*op)
    if side==-1:
        edge=sect(a,.65-.10*shift)
        fill(c,slice_(np.r_[edge,a[23::-1]]),secondary,.66*op)
def coordinates(f,side):
    opening=smooth(f,1035,1064)
    leave=smooth(f,1118,1155)
    amount=opening*(1-leave)
    k=side==1
    d=.5
    h0=548*898/960
    width0=548*276/960
    edge0=CX+side*548*74/960
    # Destination measured from the Inter 32pt outline, not the advance.
    gx=1340.0 if k else 1282.6
    m=edge0+(1169-side*1.65-edge0)*opening
    x=mix(m,gx-side*10.4,leave)
    yy=mix(CY,513.55,leave)
    width=mix(mix(width0,1076 if k else 1465,opening),20.80,leave)
    height=mix(mix(h0,2570,opening),112.9,leave)
    scale=width/276
    scy=height/898
    a=RB.copy() if k else RB*FLIP
    a[[27,28,29,31,32,33],0]+=np.array([206,262,24,-24,-262,-206])*amount/scale
    x-=side*74*scale
    return (x,yy,scale,scy),a
def film_bar(c,f,side):
    t1=s(f,1040,1064)
    t2=s(f,1118,1155)
    ink_level=t1*(1-t2)
    shift=s(f,1050,1124)
    (x,y,sx,sy),a=coordinates(f,side)
    v=Voice(play=1,skin=2,open=ink_level*(.9*shift+.08),sheen=.35*shift,
            detail=1-s(ink_level,.36,.83))
    p=rawpath(a)
    if f<1155:
        with tx(c,x,y,sx,sy):
            railshade(c,a,p,v,side,TONE[0])
    world=a*np.array((sx,sy))+np.array((x,y))
    mask=rawpath(world)
    if 1040<f<1155:
        foldshade(c,mask,world,side,ink_level,shift)
    return mask
def slit(c,f):
    a=[]
    for side in (-1,1):
        (x,y,sx,sy),bar=coordinates(f,side)
        a.append(bar*np.array((sx,sy))+np.array((x,y)))
    p=sidepath(a[0][24:])
    p.lineTo(*a[1][36])
    for u,v,w in a[1][35:23:-1].reshape(-1,3,2):p.cubicTo(*u,*v,*w)
    p.close()
    fill(c,p,PAPER,1-s(f,1142,1150))
def stems(c,f):
    first,second,left,right,both=phrases()
    upper=f<1098
    field(c,INK if upper else PAPER)
    t=smooth(f,1118,1155)
    if not upper:
        # Flat letter positions are already registered beneath the narrowing
        # material, so the last two stems pass at exact position.
        second.draw(c,INK)
        fill(c,both,t_ink())
        if 1118<f<1150:slit(c,f)
    if f<1155:
        for side,shape in [(-1,left),(1,right)]:
            p=film_bar(c,f,side)
            if 1051<f<1147:
                with win(c,0,440,W,200),masked(c,p):
                    al=hold(f,1051,1059,1122,1134)
                    fill(c,shape,INK if side==-1 else WHITE,al)
def pan(f):
    """The inspector enters an already composed picture, then the crop favors the value."""
    u=smooth(f,1203,1236)
    focus=s(f,1242,1299)
    release=smooth(f,1333,1387)
    scale=mix(mix(3.26,4.17,focus),3.48,release)
    x=mix(mix(-83,-427,focus),568,release)
    y=mix(mix(619,603,focus),602,release)
    return u,x,y,scale
def pose_editor(f):
    q=smooth(f,1191,1232)
    u,dx,cy,scale=pan(f)
    weight=s(f,1327,1350)
    v=live(f,weight,.22+.78*s(f,1350,1393))
    h=145+33*s(f,1333,1387)
    return v,117,187,h
def frame_actor(c,f,number):
    if f<1228:return
    v,x,y,h=pose_editor(f)
    stage(c,v,x,y,h)
    # Right-hand group selected. Match the publicly documented X field workflow.
    a=points(v,1)
    p=mapxy(rawpath(a),x,y,h/960)
    l,t,r,b=bounds(p)
    alpha=hold(f,1228,1234,1345,1360)
    box(c,l,t,r-l,b-t,ui.LIGHTBLUE,alpha,0,1.08)
    for X in (l,r):
        for Y in (t,b):
            box(c,X-3,Y-3,6,6,PAPER,alpha)
            box(c,X-3,Y-3,6,6,ui.LIGHTBLUE,alpha,0,.8)
    xm=(l+r)/2;ym=(t+b)/2
    dot(c,xm,ym,24,'#EBD79D',alpha*.72,.8)
    ui.rule(c,xm,ym,xm+54,ym,'#FF8A96',.92,alpha)
    ui.rule(c,xm,ym,xm,ym-54,'#5ED9B8',.92,alpha)
    if alpha>.01:
        fill(c,poly([(xm-3,ym-50),(xm,ym-56),(xm+3,ym-50)],False),'#5ED9B8',alpha,.9)
        fill(c,poly([(xm+51,ym-3),(xm+56,ym),(xm+51,ym+3)],False),'#FF8A96',alpha,.9)
        box(c,xm-2.2,ym-2.2,4.4,4.4,'#47D6B6',alpha)
        box(c,xm+27.7,ym-2.2,4.4,4.4,'#FF899D',alpha)
def header(c,f):
    if not 1200<f<1405:return
    u=out(f,1201,1230)
    q=smooth(f,1260,1297)
    r=Type('With Data Binding,',157)
    h2=Type('your app supplies the audio levels.',111)
    with win(c,0,0,W,306):
        r.draw(c,INK,s(f,1201,1214)*(1-s(f,1274,1284)),dy=-382-160*(1-u)-280*q)
        s2=out(f,1275,1305)
        if f>1275:
            dy=152-540+93*(1-s2)-235*s(f,1370,1408)
            h2.draw(c,INK,s(f,1275,1286),dy=dy)
def t_pair(c,f,x,y,k):
    if f>=1228:return
    v,xx,yy,h=pose_editor(f)
    t=smooth(f,1202,1228)
    # The stems keep their physical positions while the surrounding text
    # drops. The shoulders and feet retract into their corresponding faces.
    letter=phrases()[1]
    close=s(f,1197,1206)
    for side,target,index in [(-1,1282.6,11),(1,1340.,12)]:
        h0=112.9/898
        w0=20.8/276
        sy=mix(h0,k*h/960,t);sx=mix(w0,k*h/960,t)
        a=points(v,side)
        xc=mix(target,x+xx*k+side*212*k*h/960,t)
        yc=mix(513.55,y,t)+105*bump(f,1197,1235)
        with tx(c,xc-side*212*sx,yc,sx,sy):
            railshade(c,a,rawpath(a),v,side,TONE[0])
            fill(c,rawpath(a),'#EF3A31',.57*(1-t))
        if close<1:
            path=letter.part((index,index+1))
            with tx(c,xc-target,yc-513.55):
                stretch(c,path,t_ink(),target,457.1,1-.65*close,1-.39*close,a=1-s(f,1199,1204))
def bind(c,f):
    field(c,PAPER)
    u,x,y,k=pan(f)
    if f<1219:
        first,second,left,right,both=phrases()
        from reprise import lift
        lift(c,f,second,both,x,y,k,pose_editor(f))
    top=round(mix(1090,310,u))
    v,xx,yy,height=pose_editor(f)
    # Position is the host-mapped value at 92.8% editor scale. Half of the
    # outer excursion is translation, the rest is deformation about the origin.
    sample=pose_editor(round(f))
    data=250+sample[0].bass*120*sample[-1]/960/.928
    number='250' if data<250.05 else f'{data:.1f}'
    if u>.002:
        end=smooth(f,1350,1391)
        with win(c,0,top,W,H-top):
            # Real app view at left. The editor crop continues behind the frame edge.
            with tx(c,x,y-k*187,k):
                box(c,-450,0,1200,375,INK)
                ui.data_bind(c,f,number,frame_actor)
                ui.bind_pointer(c,f)
        if end>.001:
            # The editor retreats in the shape of the new motion rails.
            with masked(c,front(mix(-350,2378,end),144)):
                field(c,PAPER)
                stage(c,v,x+k*xx,y,k*height)
    if 1197<f<1228:t_pair(c,f,x,y,k)
    header(c,f)
def enter_live(c,f):
    field(c,PAPER)
    header(c,f)
    v=live(f)
    stage(c,v,975.16,602,619.44)
def show(c,f):
    if f<1036:craft.show(c,f)
    elif f<1194:stems(c,f)
    elif f<1391:bind(c,f)
    else:enter_live(c,f)
