"""Three short editor proofs. Pull the silhouette, scrub the two keyed paths,
then connect Hover to Press in the state graph and trigger the same design."""
from motion import *
import ui
import opening

def silhouette(f):
    v=Voice(skin=2,detail=1-s(f,416,495))
    left=points(v,-1);right=points(v,1)
    amount=1-s(f,457,487)
    # A mirrored pair of handles follows the tip of the right-hand curve.
    w=np.zeros(37)
    w[1:24]=np.clip((right[1:24,0]-89)/371,0,1)
    right[:,0]-=138*amount*w
    right[:,1]+=48*amount*np.square(w)
    for i in (6,12):
        a,b=right[i],right[i+6]
        p,q=2*right[i+1]-a,2*right[i+5]-b
        right[i+2:i+5]=[(a+2*p+q)/4,(a+3*p+3*q+b)/8,(p+2*q+b)/4]
    return v,left,right
def tip(f):
    v,l,r=silhouette(f)
    h,x,y=rig_frame(f)
    return r[12,0]*h/960+x,r[12,1]*h/960+y
def rig_frame(f):
    t=smooth(f,490,553)
    h=knots(f,(387,199),(420,549,q),(440,535),(493,524),(553,327,q))
    return h,mix(978,967,t),mix(676,352,t)+198*(1-s(f,387,417))
def contour(c,p,v,width,alpha,progress):
    if progress>.999:fill(c,p,v,alpha,width);return
    meas=sk.PathMeasure(p,True,1.)
    outpath=sk.Path();meas.getSegment(0,meas.getLength()*sat(progress),outpath,True)
    fill(c,outpath,v,alpha,width)
def rig(c,f):
    h,x,y=rig_frame(f)
    v,l,r=silhouette(f)
    a=hold(f,395,410,491,513)
    opening=s(f,396,425)
    with tx(c,x,y,h/960):
        fac=960/h
        if f<=428:
            contour(c,rawpath(l),ui.LIGHTBLUE,2.4*fac,1-s(f,419,428),s(f,389,412))
            contour(c,rawpath(r),ui.LIGHTBLUE,2.4*fac,1-s(f,419,428),s(f,401,428))
        if f>=398:
            if opening<1:c.save();c.clipPath(mapxy(front(mix(-770,730,opening),146,0,1290),0,-645),sk.ClipOp.kIntersect,True)
            fill(c,sidepath(l[24:]),RUBY,1,1.76*fac,cap=False)
            ui_a=TONE[0]
            railshade(c,l,rawpath(l),v,-1,ui_a)
            railshade(c,r,rawpath(r),v,1,ui_a)
            if opening<1:c.restore()
        if a>.002:
            contour(c,rawpath(r),ui.LIGHTBLUE,1.95*fac,a,s(f,401,428))
            select=hold(f,426,438,491,505)
            if select>.001:
                for idx in (7,17):
                    anchor=6 if idx==7 else 18
                    # The true handle precedes subdivision for material matching.
                    A0=r[anchor];B0=2*r[idx]-A0
                    line(c,*A0,*B0,'#1D1D1D',2.4*fac,select*.55)
                    line(c,*A0,*B0,PAPER,1.4*fac,select*.86)
                    box(c,B0[0]-4*fac,B0[1]-4*fac,8*fac,8*fac,PAPER,select)
                orig=r[12];a0=2*r[11]-orig;b0=2*r[13]-orig
                line(c,*a0,*b0,PAPER,1.65*fac,select)
                for pos in (a0,b0):
                    box(c,pos[0]-4.9*fac,pos[1]-4.9*fac,9.8*fac,9.8*fac,PAPER,select)
            for i,pt in enumerate(r[:-1:3]):
                if i in (3,5):continue
                u=a*s(f,399+i*1.7,408+i*1.7)
                if i==4:
                    u0=6.3*fac
                    box(c,pt[0]-u0,pt[1]-u0,2*u0,2*u0,ui.LIGHTBLUE,u,1*fac)
                    box(c,pt[0]-u0,pt[1]-u0,2*u0,2*u0,PAPER,u,1*fac,1.5*fac)
                else:
                    dot(c,*pt,4.7*fac,INK,u*.77)
                    dot(c,*pt,3.8*fac,PAPER,u)
def path_pointer(c,f):
    if not 406<=f<557:return
    x,y=tip(f)
    if f<=452:
        x,y=arc((1591,820),(1356,687),tip(452),s(f,406,452))
    elif f>492:
        x,y=arc(tip(492),(1276,862),(ui.place_key(0)*ui.MAG,557+104*ui.MAG),s(f,492,557))
    cursor(c,x,y,1.43,s(f,406,428),hold(f,450,457,486,492))
def letter_intro(c,f):
    if f<=419:
        a=smooth(f,388,417)
        t=Type('for your app.',203-48*a)
        t.draw(c,PAPER,dy=-746*a)
    if f>=394:
        t=smooth(f,485,532)
        y=188-413*t
        line=Type('Start with a play button.',134-12*t,CX,y)
        for i,k in enumerate(('Start with','a play','button.')):
            d=2*i
            u=out(f,399+d,424+d)
            line.draw(c,PAPER,s(f,399+d,406+d),dy=(1-u)*352,part=k)
def sequence_hover(c,f,h,y):
    # Ruler positions correspond to the individual keys drawn in ui.timeline.
    t=ui.scrub(f)
    left=knots(t,(0,0),(8,1.14,rushout),(15,.94),(24,1))
    right=knots(t,(0,0),(10,1.17,rushout),(18,.93),(24,1))
    with tx(c,967,y,h/960):
        for side,amount in [(-1,left),(1,right)]:
            v=Voice(hover=amount,skin=2,detail=.18*s(f,595,622))
            p=points(v,side)
            if side<0 and t<.24:fill(c,sidepath(p[24:]),RUBY,1-s(t,0,.24),1.8*960/h,cap=False)
            railshade(c,p,rawpath(p),v,side,TONE[0])
def press_position(f):
    start=(ui.place_key(24)*ui.MAG,557+104*ui.MAG)
    if f<688:
        u=s(f,625,688)
        p1=arc(start,(1708,1062),(1172,923),u)
        p2=arc((1708,1062),(1172,923),(1032,562),u)
        return tuple(mix(a,b,u) for a,b in zip(p1,p2))
    return arc((1032,562),(1065,660),(1213,866),s(f,707,748))
def timeline(c,f):
    y=mix(1110,557,smooth(f,486,544))+574*smooth(f,623,662)
    if y>=1080:return
    with tx(c,0,y,ui.MAG):ui.timeline(c,ui.scrub(f),ui.scrub(round(f)))
    if 557<=f<625:
        pos=(ui.place_key(ui.scrub(f))*ui.MAG,y+104*ui.MAG)
        cursor(c,*pos,1.43,1,hold(f,556,562,622,627))
def hover_head(c,f):
    if f<492 or f>658:return
    t=Type('Animate the hover.',124,CX,121)
    roll=smooth(f,622,652)
    for i,k in enumerate(('Animate','the','hover.')):
        p=t.part(k)
        u=out(f,501+i*3,534+i*3)
        dy=128*(1-u)-267*roll
        alpha=s(f,501+i*3,510+i*3)
        if i==2:
            dy-=17*tri(ui.scrub(f),0,9,24)
            fill(c,mapxy(p,0,dy),color(PAPER,'#FFA66F',s(f,563,605)),alpha)
        else:fill(c,mapxy(p,0,dy),PAPER,alpha)
def show_rig(c,f):
    field(c,INK)
    letter_intro(c,f)
    if 387<f<544:rig(c,f)
    if f>=544:
        h,_,y=rig_frame(f)
        sequence_hover(c,f,h,y)
    hover_head(c,f)
    if f>=485:timeline(c,f)
    path_pointer(c,f)
def press_copy(c,f):
    if not 631<=f<783:return
    t=out(f,631,666);t2=out(f,643,676)
    a=smooth(f,738,759)
    shock=tri(f,696,710,732)
    left=Type('Give the press',98,x=698,y=540,align='r')
    right=Type('a little punch.',98,x=1222,y=540,align='l')
    dent=tri(f,685,697,708)
    k=1-.16*(1-t)-.033*dent+.021*shock
    j=1-.17*(1-t2)-.026*dent+.079*shock
    stretch(c,left.p,PAPER,left.right,540,k,1-.08*(1-t)-.052*dent,
            dx=18*(1-t)-860*a-23*shock,dy=56*(1-t),a=t)
    stretch(c,right.p,PAPER,right.left,540,j,1-.08*(1-t2)-.061*dent+.104*shock,
            dx=-15*(1-t2)+840*a+24*shock,dy=-59*(1-t2),a=t2)
def strike_shape(f):
    compression=tri(f,685,697,708)
    rec=tri(f,696,705,730)
    phase=smooth(f,692,717)
    diag=tri(f,700,711,739)
    warmed=s(f,622,658)
    v=Voice(play=phase,hover=1,skin=2,detail=.18+.82*s(f,622,676),
        bass=.28*diag,highs=.13*diag,open=.26*warmed+.36*diag,sheen=-.14*warmed+.52*diag,
        squash=.84*compression-.13*rec)
    return v
def strike(c,f):
    if f<=621:return
    field(c,INK)
    if f<664:
        hover_head(c,f);timeline(c,f)
    press_copy(c,f)
    t=smooth(f,622,664)
    v=strike_shape(f)
    h=knots(f,(622,327),(663,373,q),(681,388),(697,346),(710,520,rushout),(737,466),(755,495))
    y=mix(352,540,t)+tri(f,683,696,708)*38-tri(f,696,708,727)*23
    stage(c,v,mix(967,CX,t),y,h)
    if 625<=f<=759:
        cursor(c,*press_position(f),1.43,1-s(f,708,745),tri(f,685,697,707)+1-s(f,622,627))

def show(c,f):
    if f<387:opening.show(c,f)
    elif f<622:show_rig(c,f)
    elif f<744:strike(c,f)
    else:
        import connection
        connection.show(c,f)
