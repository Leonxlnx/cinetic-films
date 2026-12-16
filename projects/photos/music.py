"""Manual video maker. Hear, choose and attach an independently licensed local recording."""
from edit import *
import cinema,dawn,optics,select_day

def category_strip(p,f,x,y,w,a):
    choose=motion_press(f,DEVICE,5)
    active=out(f,DEVICE+1,DEVICE+15)
    with p.scope(x,y,w/1480):
        for i,(name,cx,ww) in enumerate((
            ('On device',-526,372),('All',-161,303),('Bright',160,300),('Chill',490,299))):
            state=active if i==0 else (1-active if i==1 else 0)
            q=1-.036*choose if i==0 else 1
            r=70 if i<2 else 29
            dc=34*state
            with p.scope(cx,0,q):
                bg=WHITE if i==0 else 0xeff3fa
                p.box(*C(0,0,ww,142),r,mix(bg,SKY,state),a)
                if i==0:p.box(*C(0,0,ww,142),r,0xc0c4ca,(1-active)*a,3.4)
                p.glyph('check',-ww*.32,0,58,ONSKY,a=a*state)
                p.label(name,dc,0,47,mix(SUB,ONSKY,state),492,.5,a)
        p.tap(-524,0,f,DEVICE,5,71,BLUE,.14)

def record(p,f,x,y,w,a=1):
    """The device has one imported MP3. Draw the standard fallback audio tile."""
    active=out(f,PREVIEW,PREVIEW+15)
    answer=out(f,PREVIEW+3,PREVIEW+19)
    press=motion_press(f,ACCEPT)
    with p.scope(x,y,w/1440):
        p.box(-720,-126,1440,252,31,0xeff3fa,active*a)
        p.box(*C(-565,0,190,190),19,mix(0xd3e3fd,0x0b326a,active),a)
        if active:
            p.box(*C(-565,0,210,210),25,BLUE,active*a,7.4)
        p.glyph('music_note',-565,0,96,0x074087,1,a=a*(1-active))
        if active:
            p.glyph('pause',-565,0,81,0xd3e3fd,0,445,a*active)
        p.tap(-573,0,f,PREVIEW,3,68,BLUE,.14*a)
        p.label('So Good',-411,-48,66,INK,505,0,a)
        p.label('LiQWYD • 2:11',-411,53,48,SUB,409,0,a)
        if answer:
            button(p,497+19*(1-answer),0,'Select','arrow_forward',359,145,press,True,a*answer,52)
            p.tap(496,0,f,ACCEPT,4,70,0xa8c7fa,.28*a)

def music_sheet(p,f):
    # The catalog begins under the crop. Only the local import is ever selected.
    sheet=out(f,1288,1327,3)
    def edge(t):return lerp(1110,574,out(t,1288,1327,3))-422*glide(t,1368,1402,1.82)+963*glide(t,1483,1500,1.69)
    top=edge(f)
    seen=out(f,1297,1329)
    q=1+.031*ease(f,1310,1363)+.043*ease(f,1400,1476)
    if sheet:
        with p.travel(f,edge,.312,(0,top-119,1920,1370)),p.scope(960,top,q):
            p.shadow(-825,0,1650,1140,92,.14,24,17)
            p.box(-825,0,1650,1180,92)
            p.box(*C(0,42,112,11),5,0xc0c7d0)
            p.glyph('close',-675,136,68,INK,a=seen)
            p.label('Music',0,136,60,INK,492,.5,seen)
            category_strip(p,f,22,337,1507,seen)
            row=out(f,1371,1405)
            if row:
                record(p,f,0,628+85*(1-row),1449,row)

def prompt(p,f):
    if not 1497<=f<1619:return
    # Opaque Material 3 surface in the editor. The actual newly attached
    # recording and ten individual shots remain visible below the question.
    g=out(f,1496,1514,2.65)
    leave=glide(f,1599,1619,1.63)
    q=1.006+.066*g+.029*ease(f,1513,1592)-.065*leave
    def center(t):return 436+105*(1-out(t,1496,1514,2.65))-889*glide(t,1599,1619,1.63)
    ty=center(f)
    with p.travel(f,center,.286,(250,ty-465,1420,930)),p.scope(960,ty,q,960,530):
        beatpanel(p,960,530,motion_press(f,MATCH))
        p.tap(1222,692,f,MATCH,5,65,BLUE,.17)

def picker(p,f):
    if f<1481:editor(p,f)
    else:snap(p,f)
    if f<1620:
        shade=(.22*out(f,1288,1327)+.106*ease(f,1482,1503))*(1-ease(f,1599,1618))
        p.box(0,0,1920,1080,0,0x0a0c12,shade)
    if f<1500:music_sheet(p,f)
    prompt(p,f)

def verticals(f):
    zoom=out(f,1598,1646,2.3)
    release=quint(f,1678,1725)
    hero=quint(f,1711,1738)
    done=quint(f,1598,1629)
    hold=quint(f,1481,1513)*(1-done)
    base=522+283*hold-43*done-29*zoom+521*release+316*hero
    return base,base-155-19*done+40*release-73*hero

def snap(p,f):
    """Two recorded pickups. First find the cut. Then catch the nearest marker."""
    p.clear()
    zoom=out(f,1598,1646,2.3)
    selected=out(f,1629,1647,2.35)*(1-ease(f,1681,1699))
    release=quint(f,1678,1725)
    progress=linear(f,1710,1743)
    hero=quint(f,1711,1738)
    nudge=quint(f,1481,1513)
    done=quint(f,1598,1629)
    hold=nudge*(1-done)
    # From the trim handle tilt up to the moving result, at the same center.
    h=162-20*hold+6*done+144*zoom-172*release
    w=1561+125*hold-49*done+2772*zoom-2472*release
    edge=165-56*hold-3*done-162*zoom+117*release
    base,bottom=verticals(f)
    start=181-67*hold+4*done+142*zoom-185*release-49*hero
    head=(2.42-.07*nudge-.46*zoom)*(1-release)+progress
    # A thin slice of the real preview stays attached above the work surface.
    wp=1584+24*hold-84*done+70*zoom+212*release+138*hero
    hp=wp*9/16
    x=960-wp/2
    top=bottom-hp
    radius=77*(1-hero)
    if head>=cut_lengths(f)[1]-.00001:
        k=107
        with p.scope():
            p.clip(x,top,wp,hp,radius)
            p.picture(k,x,top,wp,hp,0,1,.59,.265+.011*nudge,1.09-.073*nudge+.036*zoom)
    else:
        with p.scope():
            p.clip(x,top,wp,hp,radius)
            with p.scope(x,top,wp/1920):
                # The saved depth treatment in the very first selected clip.
                t=.547+.364*progress
                im=thumb(105) if optics.PRELIGHT else original(105)
                dawn.depth(p,t,im)
    time=int(round(head*B))
    with p.travel(f,lambda t:verticals(t)[1],.278,(0,bottom-34,1920,225)):
        transport(p,960,bottom+78,wp*.94,f,time,9,f>=1710,1,f>=1491)
    if f<1505:toolbar(p,f,960,880+376*ease(f,1481,1505),1.075)
    if base<1260:
        with p.travel(f,lambda t:verticals(t)[0],.254,(0,base-180,1920,995)):
            strip(p,f,start,base,w,h,edge,1920-edge,head,True,selected)

def scene(p,f):
    if f<1154:select_day.scene(p,f)
    elif f<1177:
        editor(p,f)
        select_day.maker_sheet(p,f)
    elif f<1289:editor(p,f)
    else:picker(p,f)

