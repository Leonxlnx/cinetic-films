"""Put the promise inside the state graph. The letters become the live edge."""
from motion import *
import ui
import craft

def squeeze(path,x,y,sharp=1):
    """Collapse vector points toward a moving graph connection.

    The single wave travels through stems and counters, which lets a connected
    letter visibly change role. The pressure region is only a few frames wide.
    """
    pts,verbs,rule=path
    u=pts[:,0]
    v=pts[:,1]-y
    t=np.clip((x+154-u)/212.,0,1)
    t=t*t*(3-2*t)
    a=np.sin(t*pi)
    # Pull top curves a few pixels ahead of their feet.
    X=u+19*a*a+.14*v*a
    Y=y+v*(1-t)*(1+.115*a)-31*a*a*(1-t)
    pt=[(float(x),float(y)) for x,y in zip(X,Y)]
    return sk.Path.Make(pt,verbs,[],rule,True)
def decompose(path):
    v=np.array([(p.x(),p.y()) for p in path.getPoints(path.countPoints())],dtype=np.float64)
    return v,path.getVerbs(),path.getFillType()
@memo(1)
def held():
    t=Type('Connect the states',131,CX,CY)
    return t,decompose(t.p)
def drag(f):
    t=unit(f,809,864)
    # Gradual start and finish, almost constant velocity in the middle.
    t=mix(t,soft(t),.45)
    return mix(397,1559,t)
def word(c,f):
    if f<744 or f>862:return
    t,p=held()
    if f<=809:
        # The two bars part by exactly the width needed for the sentence.
        gap=556*smooth(f,747,774)
        with win(c,CX-gap,0,gap*2,H):
            u=min(1,gap*1.93/t.w)
            stretch(c,t.p,PAPER,CX,CY,u,u,a=s(f,757,766))
    else:
        d=drag(f)
        p=squeeze(p,d,CY)
        light=linear((d-74,CY-25),(d+244,CY+18),[ui.LIGHTBLUE,'#48B0FC',PAPER],[0,.54,1])
        fill(c,p,light)
def refold(c,f):
    # At capture these are literally the two parts of the pause control.
    if f>=779:return
    move=smooth(f,744,774)
    # Finish the pressure recovery beneath the partial node transform. Both
    # envelopes keep their velocity at the instant they overlap.
    factor=knots(f,(737,466),(755,495))/960
    for side,term,w in [(-1,222,166),(1,1698,161)]:
        v=Voice(play=1,skin=2,open=.26,sheen=-.14)
        a=points(v,side);p=rawpath(a)
        mx,my=middle(p)
        w0,w1=size(p)
        x=mix(CX+mx*factor,term,move)
        y=CY+side*22*sin(pi*move)
        width=mix(factor,w*1.86/w0,move)
        height=mix(factor,58*1.86/w1,move)
        with tx(c,x-mx*width,y-my*height,width,height):
            railshade(c,a,p,v,side,TONE[0])
            fill(c,p,ui.NODE,s(f,763,774))
def node_geometry(f):
    to_panel=smooth(f,847,886)
    to_graphic=smooth(f,904,945)
    left=mix(mix(222,495,to_panel),364,to_graphic)
    right=mix(mix(1698,1425,to_panel),1556,to_graphic)
    y=mix(mix(CY,652,to_panel),626,to_graphic)
    return left,right,y,mix(1.86,2.65,to_panel)
def desktop(c,f):
    if not 843<f<947:return
    q=hold(f,843,876,911,947)
    cx,rx,y,k=node_geometry(f)
    with win(c,0,350+286*(1-q),W,742*q+3):
        with tx(c,0,350,ui.MAG):
            ui.tabstrip(c,'State Machine 1',f>=904,k*100/ui.MAG)
            box(c,0,64,ui.SHEETW,472,ui.UI)
        if f>855:
            u=hold(f,855,883,903,924)
            x0=cx-k*83
            rule_len=x0*u
            ui.rule(c,x0-rule_len,y,x0,y,'#383838',2.45*k)
            if u>.95:
                dot(c,72,y,22*k,ui.PANE)
                dot(c,72,y,22*k,ui.EDGE,1,1.5*k)
                ui.chev(c,72,y,ui.SOFT,k*8,-90,1.6*k)
        if f>868:
            top=mix(1100,806,hold(f,868,889,902,925))
            with tx(c,0,top,ui.MAG):ui.condition(c,0)
def node(c,f,side):
    l,r,y,scale=node_geometry(f)
    x=l if side<0 else r
    title='Hover' if side<0 else 'Press'
    w=166 if side<0 else 161
    if f<770:return
    sel=hold(f,807 if side<0 else 853,812 if side<0 else 859,861,868)
    if side<0:sel+=s(f,905,918)
    p=s(f,923,950)
    q=1-s(f,909,935)
    opacity=s(f,770,782)*q
    if q>.001:
        with tx(c,x,y,scale):
            fill0=color(ui.NODE,ui.SELECT,sel)
            ed=color(ui.EDGE,'#3B92D4',sel)
            box(c,-w/2,-25,w,60,'#000000',.24*opacity,3,blur=11)
            box(c,-w/2,-29,w,58,fill0,opacity,3)
            box(c,-w/2,-29,w,58,ed,opacity,3,2)
            with tx(c,-w*.5+29,0):
                arrow_v=color(ui.DIM,WHITE,sel)
                line(c,-13,0,12,0,arrow_v,2,opacity)
                fill(c,poly([(6,-7),(13,0),(6,7)],False),arrow_v,opacity,2)
            if side<0 and 795<=f<=810:dot(c,w*.5+11,0,5,ui.SOFT)
    if f>1034:return
    title_x=x+scale*15*(1-p)
    size_=mix(24*scale,110,p)
    light=(1-s(f,973,994)) if side<0 else s(f,980,997)
    lit=color('#747477',PAPER,light)
    v=color(color(ui.SOFT,WHITE,sel),lit,p)
    sink=tri(f,990,1002,1018) if side>0 else 0
    lift=tri(f,939,954,974) if side<0 else 0
    amt=hold(f,770,786,1007,1030)
    drift=side*126*smooth(f,1007,1034)
    if p<.001:
        ui.txlabel(c,title,title_x,y,v,amt,size_)
    else:
        run=Type(title,size_,title_x+drift,y+18*sink-14*lift,488,-.018,14+p*18)
        run.draw(c,v,amt)
def actual_edge(c,f):
    if f<809 or f>937:return
    l,r,y,k=node_geometry(f)
    left=l+83*k
    right=r-80.5*k
    drag_x=drag(f)
    if f<864:
        ui.rule(c,left,y,drag_x,y,ui.LIGHTBLUE,3.05*k)
    else:
        q=s(f,909,935);span=(1-q)
        bent=s(f,861,871)*(1-s(f,901,911))
        mid=.5*(left+right)
        for origin,side in ((left,-1),(right,1)):
            ui.rule(c,mix(origin,mid,q),y,mid,y,color('#3B3B3B',ui.LIGHTBLUE,bent),3.1*k)
        if span>.002:
            scale=max(.04,span)*k
            dot(c,mid,y,22*scale,color(ui.NODE,ui.SELECT,bent))
            dot(c,mid,y,22*scale,color(ui.EDGE,ui.SELECT,bent),1,1.7*scale)
            ui.chev(c,mid,y,color(ui.SOFT,WHITE,bent),8.2*scale,-90,1.7*scale)
def pull(c,f):
    if f<776 or f>=899:return
    l,r,y,k=node_geometry(f)
    if f<=809:
        x0,y0=arc((278,854),(244,657),(397,540),out(f,776,807))
    elif f<864:
        x0=drag(f);y0=y+2*sin(pi*unit(f,809,864))
        x0=min(r-20,x0)
    else:
        x0,y0=arc((r-35,y),(r-15,y+82),(1468,905),s(f,864,900))
    cursor(c,x0,y0,1.48,hold(f,776,797,874,899),hold(f,801,809,863,869))
def heading(c,f):
    if not 845<f<1040:return
    data=Type('in Rive’s State Machine.',131,CX,168)
    shift=smooth(f,1005,1038)
    for i,k in enumerate(('in Rive’s','State','Machine.')):
        t=out(f,847+4*i,879+4*i)
        p=mapxy(data.part(k),0,-287*shift+139*(1-t))
        fill(c,p,PAPER,s(f,847+4*i,856+4*i))
def announce(c,f):
    if not 925<=f<1016:return
    # The edge that joined the timelines now travels from each state name
    # into the same geometric seam. One signal, no repeated UI click.
    l,r,y,k=node_geometry(f)
    for start,side in [(930,-1),(972,1)]:
        s_x=548 if side<0 else 1372
        e_x=830 if side<0 else 1090
        yy=y-4
        u=smooth(f,start,start+25)
        t=smooth(f,start+6,start+33)
        xa=mix(s_x,e_x,t);xb=mix(s_x,e_x,u)
        if abs(xb-xa)>2:
            line(c,xa,yy,xb,yy,ui.LIGHTBLUE,5)
            dot(c,xb,yy,6.8,ui.LIGHTBLUE)
def pose(f):
    v=Voice(hover=trail(f,946,977,1.,7.1),play=smooth(f,993,1019),
        squash=.82*tri(f,990,1003,1014),skin=2,open=.32*tri(f,931,966,1007),
        detail=s(f,932,989),bass=.22*tri(f,1009,1018,1032))
    x=CX
    y=mix(643,626,s(f,916,939))-86*smooth(f,1007,1035)
    h=knots(f,(914,0),(923,40),(947,429,q),(956,397),(985,413),(1003,371),(1017,593,rushout),(1035,548))
    return v,x,y,h
def show(c,f):
    field(c,INK)
    if f<779:
        craft.press_copy(c,f)
        refold(c,f)
    desktop(c,f)
    word(c,f)
    actual_edge(c,f)
    node(c,f,-1);node(c,f,1)
    heading(c,f)
    announce(c,f)
    if f>914:stage(c,*pose(f))
    pull(c,f)
