"""The splice. Three pieces of recorded time change their order.

The width of every strip, played or waiting, is the actual duration of its
word. The large graphic action carries the source frame through its glyph
and back. The nearer second exchange shows picture and sound together.
"""
from words import *
import cut,signal_type as sound,lamps

X0=144.
LANE=W-2*X0
TOP=482.
DEPTH=332.
FOOT=902.
WORDBOX=387.
TITLE=158.
WORD=103.
INSET=5.
ACCENT=0xff7730e6
PAPER=CANVAS
SELECT=0xffeadbff
SCRIPT_TRACK=-.013
SCRIPT_WEIGHT=455
CELLS=4
RATIO=.55

def transcript(k,weight=SCRIPT_WEIGHT):
    return run(k,WORD,weight,SCRIPT_TRACK,True)

def recorded(c,k,x,y,width,h,col,alpha):
    # The same four source cells per frame remain attached to each
    # retained word throughout the zoom, cut, paste and final matte.
    n=CELLS*cut.TAKES[k].n
    if width<=.01 or alpha<=.001:return
    path=sound.bars((k,),n*6,52,6,RATIO)
    with posed(c,x,y,width/(n*6),h/52):draw(c,path,col,alpha)

def coords(order,x=X0,w=LANE):
    n=cut.duration(order)
    return {k:(x+w*(a+b)/(2*n),w*(b-a)/n) for k,a,b in cut.cuts(order)}
A=coords(cut.UP)
B=coords(cut.MID)
C=coords(cut.DOWN)

def centre_column(f,k):
    if k=='three':
        return mix(A[k][0],B[k][0],ease(f,1262,1287))
    return mix(A[k][0],B[k][0],ease(f,1261,1292))

def motion(c,r,func,vx,vy,shutter=.275):
    """Continuous exposure on the single moving strip. Preserve stationary UI."""
    z=max(.25,min(1.,abs(c.getTotalMatrix().getScaleX())))
    sx,sy=abs(vx*shutter)*z,abs(vy*shutter)*z
    if max(sx,sy)<1.9:
        func(c)
        return
    l,t,w,h=r.left(),r.top(),r.width(),r.height()
    dx=(sx+4)/z;dy=(sy+4)/z
    tw=ceil(z*(w+2*dx));th=ceil(z*(h+2*dy))
    s,d=layer(tw,th)
    d.scale(z,z);d.translate(dx-l,dy-t)
    func(d)
    img=pixels(s.makeImageSnapshot())
    blur=expose(img,vx*shutter*z,vy*shutter*z)
    image(c,dataimg(blur,True),rect(l-dx,t-dy,tw/z,th/z))

def panel(c,k,r,alpha=1,selected=0,mode=OVER):
    """A frame from the actual source, full width without horizontal stretching."""
    p=lamps.still(k,512)
    q=r.width()/r.height()
    if q>=2.19:
        # A long run holds two true temporal samples at the earlier zoom.
        n=max(2,ceil(q/2.1))
        t=cut.TAKES[k]
        for i in range(n):
            plate=lamps.sample(k,round(t.a+(t.n-1)*(i+.5)/n),272)
            tile=rect(r.left()+i*r.width()/n,r.top(),r.width()/n+.08,r.height())
            with clipped(c,tile):
                wi=max(tile.width(),tile.height()*16/9)
                image(c,plate,center(tile.centerX(),tile.centerY(),wi,wi*9/16),alpha,mode)
    elif q>=16/9:
        with clipped(c,r):
            image(c,p,center(r.centerX(),r.centerY(),r.width(),r.width()*9/16),alpha,mode)
    else:
        with clipped(c,r):
            image(c,p,center(r.centerX(),r.centerY(),r.height()*16/9,r.height()),alpha,mode)
    if selected:box(c,r,ACCENT,0,.055*selected)

def tape(c,k,mid,w,*,y=TOP,h=DEPTH,sound_y=FOOT,contrast=1,
         select=0,alpha=1,inset=INSET,pickup=0):
    wi=w-inset
    r=center(mid,y+h*.5,wi,h)
    if select:
        box(c,rect(r.left(),y-16,wi,sound_y-y+88),SELECT,0,alpha*select)
    panel(c,k,r,alpha,select)
    if contrast:
        if pickup>1:
            recorded(c,'a',r.left(),sound_y,pickup,52,PLUM,contrast*alpha)
        recorded(c,k,r.left()+pickup,sound_y,wi-pickup,52,blend(PLUM,ACCENT,select),contrast*alpha)
    if select:
        for xx in (r.left(),r.right()):
            seg(c,xx,y-17,xx,sound_y+87,ACCENT,2.4,select*alpha)

def word(c,k,mid,y=WORDBOX,z=1,col=PLUM,select=0,a=1,weight=SCRIPT_WEIGHT):
    ink=transcript(k,weight)
    base=transcript('three',weight).baseline-ink.baseline
    with posed(c,mid,y,z):
        l,t,r,b=ink.ink
        if select>0:
            box(c,rect(l-18,-WORD*.625,r-l+36,WORD*1.25),SELECT,6,select*a)
        with posed(c,0,base):draw(c,ink.path,col,a)
def original(c,f):
    """Discard a repeated start. Scale out of the selected transcript, not the camera."""
    heading=gate(f,1050,1063,1171,1183)
    if heading>0:
        # A horizontal aperture folds the old sentence shut on its baseline.
        height=142*(1-ease(f,1167,1181))
        with clipped(c,center(CX,TITLE,W,height)):
            sentence(c,f,('Keep just','three words.'),111,(1051,1076),y=TITLE,mode=['split','wipe'],
                     active=ACCENT,alpha=heading,duration=15)
    p=ease(f,1118,1159)
    active=gate(f,1071,1095,1116,1125)
    surf=out(f,1033,1041)
    v=run('A one, a two, a one two three',82,SCRIPT_WEIGHT,SCRIPT_TRACK,True)
    first=v.select('A one, a two, a')
    # One physical selection. Convert its leading edge from actual ink
    # positions into recorded time at both of the previous shot changes.
    selected=out(f,1070,1096,2.4)
    full=first.ink[2]-first.ink[0]+23
    breaks=[0.,*((v.select(q).ink[2]-first.ink[0]+15)/full for q in
             ('A one,','A one, a two,')),1.]
    recorded_end=float(np.interp(selected,breaks,[0,42/86,82/86,1]))
    # The selected beginning leaves on the downstroke.
    x0=CX
    yy=WORDBOX+30*(1-surf)
    if f<1128:
        stop=enter(f,1116,1127,1.35)
        with posed(c,x0,yy):
            l,t,r,b=first.ink
            if active:
                box(c,rect(l-12,-56,(r-l+23)*selected,110),SELECT,5,active)
            with clipped(c,rect(l-12,-57,r-l+28,114)):
                move(c,first,0,stop*116,UI,a=(1-stop)*surf,vy=velocity(lambda z:enter(z,1116,1127,1.35)*116,f))
    for k in cut.UP:
        ink=v.select(k,1 if k in ('one','two') else 0)
        a,b=ink.anchor()
        finish=A[k][0]
        if f<=1117:
            with posed(c,CX,yy):draw(c,ink.path,UI,surf)
        else:
            # One registration, no crossfade between two differently
            # proportioned words. The initial text and the destination use
            # the same glyph outlines and advances throughout the move.
            dest=transcript(k)
            base=transcript('three').baseline-dest.baseline
            q=ease(f,1122,1158)
            x=mix(CX+a,finish,q)
            y=mix(yy+b,WORDBOX+base,q)
            v0=velocity(lambda z:ease(z,1122,1158),f)
            z=mix(82/WORD,1,q)
            with posed(c,x,y,z):
                move(c,dest,0,0,blend(UI,PLUM,q),a=surf,
                     vx=(finish-CX-a)*v0/z,vy=(WORDBOX+base-yy-b)*v0/z)
    # The new scale of the strip maps exactly to the retained time, including
    # the fractional pickup before the last one.
    trim=cut.duration(cut.TRIM);keep=cut.duration(cut.UP)
    old=coords(cut.TRIM)
    leading=old['a'][1]
    h=mix(143,DEPTH,p)
    top=TOP+(DEPTH-h)*.50
    foot=FOOT-(DEPTH-h)*.5
    lose=enter(f,1116,1128,2)
    if f<1128:
        l=old['one'][0]-old['one'][1]*.5
        with clipped(c,rect(X0,TOP-20,l-X0,FOOT-TOP+131)):
            for k in ('start','next'):
                x,w=old[k]
                with posed(c,0,40*lose):
                    tape(c,k,x,w,alpha=surf*(1-lose),inset=2,y=top,h=h,sound_y=foot)
    for k in cut.UP:
        x0,w0=old[k];X,Y=A[k]
        z=leading*(1-lose) if k=='one' else 0
        x=mix(x0,X,p)-z*.5;w=mix(w0,Y,p)+z
        v=velocity(lambda t:mix(x0,X,ease(t,1118,1159)),f)
        motion(c,rect(x-w*.5-5,TOP-28,w+10,FOOT-TOP+119),
               lambda d:tape(d,k,x,w,alpha=surf,inset=mix(2,INSET,p),h=h,y=top,sound_y=foot,pickup=z),v,0)
    if active:
        edge=mix(X0,mix(l,X0,p),recorded_end)
        box(c,rect(X0,top-15,edge-X0,foot-top+103),ACCENT,0,active*.30)
        for side in (X0,edge):
            seg(c,side,top-15,side,foot+88,ACCENT,3.1,active)

def mag(f):
    return min(out(f,1245,1266,2.4),1-ease(f,1284,1305))
def selected_y(f):
    return WORDBOX-mag(f)*62-sin(pi*ease(f,1261,1288))*36
def transfer(t,k):
    p=mag(t)
    x=centre_column(t,k)
    yy=selected_y(t)
    cy=mix(TOP+DEPTH/2,yy,p)
    ww=mix(A[k][1]-INSET,414,p)
    hh=mix(DEPTH,219,p)
    sy=mix(FOOT,cy+hh*.23,out(p,0,.95,1.4))
    return p,x,yy,center(x,cy,ww,hh),sy
def transfer_shape(ink,inch,x,y,p):
    # The protected region contracts to the exact unmodified glyphs. No
    # edge path is drawn. The expanded contour only bounds the camera.
    sy=sk.Path()
    sw=660*(1-ease(p,.4,1))**1.55
    if sw>.45:
        tip=paint(WHITE,width=sw)
        tip.setStyle(sk.Paint.kStrokeAndFill_Style)
        tip.getFillPath(ink.path,sy)
    else:sy=ink.path
    out=sk.Path()
    sy.transform(sk.Matrix.MakeAll(inch,0,x,0,inch,y,0,0,1),out)
    return out
def transfer_exposure(c,t,k='three'):
    p,x,yy,win,sy=transfer(t,k)
    sel=gate(t,1204,1223,1244,1254)+.74*gate(t,1301,1308,1313,1326)
    if p<=0:
        word(c,k,x,select=sel)
        tape(c,k,x,A[k][1],select=sel)
        return
    inch=mix(1,1.46,p)
    active=transcript(k)
    # First the reader can still see the word printed above the image.
    # Where the film physically overlaps it, the same ink becomes a
    # knockout. Then the recording travels through the counters.
    if p<.82:word(c,k,x,yy,inch,select=sel)
    alpha=sel*(1-ease(p,0,.26))
    if alpha:
        box(c,bounds(win.left(),win.top()-16,win.right(),sy+81),SELECT,0,alpha)
        for xx in (win.left(),win.right()):
            seg(c,xx,win.top()-17,xx,sy+80,ACCENT,2.4,alpha)
    if p<.78:
        recorded(c,k,win.left(),sy,win.width(),mix(52,12,p),
                 blend(PLUM,ACCENT,ease(p,.03,.24)+sel),1-ease(p,.53,.78))
    # Close the camera around the negative type first. Each advancing
    # column then turns the same outline into a piece of positive film.
    # No whole letter passes through a swollen, unreadable middle state.
    turning=ease(p,.714,.955)
    shade=.11*gate(p,.34,.55,.80,.96)+.33*ease(p,.75,1)
    def shot():
        panel(c,k,win,selected=alpha)
        if shade:box(c,win,PLUM,0,shade)
    if turning<1:
        with save(c):
            if p>.4:
                edge=p if p<=.777 else .777+.028*(1-exp(-((p-.777)/.028)))
                c.clipPath(transfer_shape(active,inch,x,yy,edge),True)
            shot()
            if p>.24:
                with clipped(c,win):
                    with posed(c,x,yy,inch):
                        draw(c,active.path,PAPER)
    if turning>0:
        if turning<1:
            outer=bounds(win.left()-4,win.top()-3,win.right()+4,win.bottom()+3)
            c.saveLayer(outer,None)
            box(c,outer,PAPER)
        with save(c):
            c.clipPath(transfer_shape(active,inch,x,yy,1),True)
            shot()
        if turning<1:
            edge=mix(outer.right()+9,outer.left()-9,turning)
            # Local temporal sampling follows this stripe. Retain the
            # narrow optical shoulder as the two polarities cross.
            shader=linear(edge-5,0,edge+5,0,[tint(WHITE,0),WHITE])
            box(c,outer,WHITE,shader=shader,mode=IN)
            c.restore()
def lifted(c,f,k='three'):
    p,x,yy,win,sy=transfer(f,k)
    if p<=0:return transfer_exposure(c,f,k)
    vx=velocity(lambda z:centre_column(z,k),f)
    vy=velocity(selected_y,f)
    if p>.997:
        # A horizontal run of finished type has no aperture change. Give
        # only that run a directionally continuous exposure.
        motion(c,center(x,yy,442,207),lambda d:transfer_exposure(d,f,k),vx,vy,.245)
        return
    before=transfer(f-.5,k)
    after=transfer(f+.5,k)
    travel=max(abs(v-u) for u,v in zip((*before[3],before[4]),(*after[3],after[4])))
    # At contact the clip and waveform travel 4x faster than the word.
    # Expose them independently, including polarity at the advancing edge.
    travel=max(travel,abs(after[0]-before[0])*680)
    sample_change(c,f,rect(x-348,213,696,821),
                  lambda d,t:transfer_exposure(d,t,k),travel,.24)
def swap_matrix(f,k):
    # Two real timeline segments pass one another. Keep the unaltered gold
    # anchor unprojected. The nearer blue clip always remains legible.
    if k=='three':return sk.Matrix.Translate(B[k][0],621)
    s=ease(f,1380,1431)
    q=sin(pi*s)
    x=mix(B[k][0],C[k][0],s)
    if k=='two':
        return fold_matrix(x,621-60*q,-126*q,19*sin(2*pi*s),7*q,-2*q)
    return fold_matrix(x,621+124*q,488*q,-34*sin(2*pi*s),-7*q,2.8*q)
def swapped(c,f,k):
    w=B[k][1]
    a=1-.33*sin(pi*ease(f,1380,1431))*(k=='one')
    select=gate(f,1341,1364,1387,1405)*float(k=='two')
    if k=='two':select+=gate(f,1421,1429,1437,1447)*.46
    with save(c):
        c.concat(swap_matrix(f,k))
        c.translate(0,-621)
        if k=='two' and 1381<f<1430:
            p=sin(pi*ease(f,1380,1431))
            box(c,rect(-w*.5-4,TOP-3,w+8,DEPTH+9),INK,0,.15*p,soft=12)
            box(c,rect(-w*.5,TOP-96,w,FOOT-TOP+175),PAPER,0,out(p,0,.35))
        vx=velocity(lambda g:swap_matrix(g,k).mapXY(0,0).x(),f)
        vy=velocity(lambda g:swap_matrix(g,k).mapXY(0,0).y(),f)
        def panel_words(d):
            word(d,k,0,select=select,a=a)
            tape(d,k,0,w,alpha=a,select=select)
        motion(c,rect(-w/2-9,280,w+18,753),panel_words,vx,vy)
def reordering(c,f):
    if f<1185:original(c,f)
    if 1181<=f<1340:
        punch=gate(f,1234,1264,1291,1323)
        with posed(c,0,-28*punch,1-.08*punch,pivot=(CX,TITLE)):
            with clipped(c,center(CX,TITLE,W,140)):
                y=TITLE-enter(f,1326,1340)*136
                vy=velocity(lambda g:TITLE-28*gate(g,1234,1264,1291,1323)-enter(g,1326,1340)*136,f)
                sentence(c,f,('Cut','and paste','a word.'),111,(1181,1199,1226),y=y,
                         active=ACCENT,mode=('split','upper','cut'),alpha=1-ease(f,1334,1340),
                         drift=(0,vy/(1-.08*punch)))
    if f>=1339:
        sentence(c,f,('The shot','goes with it.'),111,(1339,1362),y=TITLE,active=ACCENT,
                 alpha=ease(f,1339,1346),mode=('slit','wipe'))
    if f<1185:return
    if f<1326:
        for k in ('one','two'):
            x=centre_column(f,k);w=A[k][1]
            vx=velocity(lambda z:centre_column(z,k),f)
            lift=mag(f)
            def card(d):
                tape(d,k,x,w)
                word(d,k,x,WORDBOX+32*lift,.99+.01*(1-lift))
            motion(c,rect(x-w/2-8,289,w+16,747),card,vx,0)
        lifted(c,f)
    else:
        for k in ('three','one','two'):swapped(c,f,k)

@lru_cache(maxsize=1)
def playback_cells():
    """The physical contour and time of every cell of the reordered take."""
    cells=[]
    for k in cut.DOWN:
        x,w=C[k]
        n=CELLS*cut.TAKES[k].n
        step=(w-INSET)/n
        for i,v in enumerate(sound.amplitudes((k,),n)):
            center_x=x-(w-INSET)*.5+(i+.5)*step
            level=max(RATIO*6*.48,52*float(v))
            cells.append((center_x,step,level,float(v)))
    count=len(cells)
    result=[]
    for i,(center_x,step,level,amp) in enumerate(cells):
        l0,r0=center_x-step*RATIO*.5,center_x+step*RATIO*.5
        a=.5*(cells[i-1][0]+center_x)-.93 if i else -7
        b=.5*(cells[i+1][0]+center_x)+.93 if i<count-1 else W+7
        delay=i/count*13+3.5*(1-amp)
        result.append((l0,r0,a,b,level,delay))
    return result

def sound_front(c,f):
    # Every vertical cell of the revised track lifts out of its own place.
    # Integrate the moving tips only. The interleaved letterforms retain
    # their sharp static ink and stationary parts of the picture stay sharp.
    if f<1439:return
    if f<1484:
        steady=sk.Path()
        for l0,r0,a,b,level,delay in playback_cells():
            t=(f-1439)-delay
            if t<=0:continue
            early=mix(level,H+60,ease(t-.13,0,26))
            late=mix(level,H+60,ease(t+.13,0,26))
            widening=ease(t,0,15)
            left=mix(l0,a,widening if a>0 else ease(t,2,20))
            right=mix(r0,b,widening if b<W else ease(t,2,20))
            rx=(r0-l0)*.5*(1-widening)
            ry=3*RATIO*(1-widening)
            r=bounds(left,FOOT-late,right,FOOT+late)
            if late-early<.88:
                steady.addRoundRect(r,rx,ry)
                continue
            fade=(late-early)/(2*late)
            shader=linear(0,r.top(),0,r.bottom(),[tint(PLUM,0),PLUM,PLUM,tint(PLUM,0)],
                          [0,fade,1-fade,1])
            c.drawRoundRect(r,rx,ry,paint(WHITE,shader=shader))
        draw(c,steady,PLUM)
    else:fill(c,PLUM)
    if f>=1462:
        sentence(c,f,('Sound','and all.'),146,(1462,1481),duration=(14,16),col=CANVAS,
                 active=MELON,mode=('split','focus'),lead=6,slot=16,alpha=ease(f,1463,1474))
def draw_splice(c,f):
    fill(c,PAPER)
    if f<1484:reordering(c,f)
    sound_front(c,f)

if __name__=='__main__':
    import time
    f=float(sys.argv[1]);w=int(sys.argv[2])
    s,c=layer(w,w*9//16)
    c.scale(w/W,w/W)
    t0=time.perf_counter()
    draw_splice(c,f)
    print(f,time.perf_counter()-t0)
    jpg(PROOF/f'splice-{int(f)}.jpg',s.makeImageSnapshot(),98)

