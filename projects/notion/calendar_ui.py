"""Motion reconstruction of Notion Calendar's desktop Day view.
The view reproduces the first-party Day, drag and integration reference stills.
Sample schedule and illustration made for this film. Design units are CSS pixels.
"""
from brush import *
from calendar import Calendar
from datetime import date

BLACK=0x20201F
SUBTLE=0x717170
GREY=0x979797
TINT=0xF9F9F9
BORDER=0xECECEC
RED=0xEB514A
BLUE=(0x36A4E2,0xE2F8FF,0x006EBF,0x3394D5)
AMBER=(0xF6B822,0xFFF0C0,0x805009,0xA17436)
GREEN=(0x4DC778,0xD6F4DB,0x246C37,0x4D9160)
LILAC=(0x9958E3,0xFDEBFF,0x8437D2,0x9F5DCC)

SPAN=441.
H=68.
TOP=-4.*H
Z=-2*H
BOOK='Draw the cover'
KITE='Fly a kite'
CLICK=25.5
DROP=29.
MODE="manage"
READ=32.
LIFT=32.11
OPEN=33.68
def page_edge():return LIFT if MODE=="manage" else 32.
def turning(b):return MODE=="manage" and LIFT<=b<OPEN
def ui(c,label,x,y,size=14,col=BLACK,weight='Text',align=0,ls=-.008,o=1):
    txt(c,str(label),x,y,size,col,weight,ls,align,o)
def line1(c,x,y,u,v,col=BORDER,w=.8):
    line(c,x,y,u,v,w,col)
@lru_cache(1)
def source():
    return sk.Image.open(str(HERE/'source'/'notion-calendar-desktop-v2.png'))
def fragment(c,l,t,w,h,x,y):
    # Official static regions maintain the authentic chrome and icon spacing.
    im=source()
    s=im.width()/1280.
    blit(c,im,x,y,w,h,crop=rect(l*s,t*s,w*s,h*s))
def brand(c,x,y,w):
    svg(c,str(HERE/'source'/'favicon'),x,y,w)
def zoom_curve(t,keys):
    if t<keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return zoom(x,y,ease(t,a,b))
    return keys[-1][1]
def pointer_glove(c,x,y,s):
    xf(c,x,y,s)
    d=trace('M 2 6 L -3 -1 Q -5 -5 -1 -6 Q 1 -7 2 -4 L 2 -12 C 2 -16 7 -16 7 -12 L 7 -8 L 7 -14 C 7 -18 12 -18 12 -14 L 12 -9 L 12 -12 Q 13 -16 16 -14 Q 17 -13 17 -11 L 17 -7 L 17 -10 Q 19 -13 21 -10 L 21 -2 Q 21 2 17 6 L 17 9 L 4 9Z')
    xf(c,0,1.1);c.drawPath(d,paint(BLACK,.4,1.7,1.5));c.restore()
    c.drawPath(d,paint(0.,1.,2.8));c.drawPath(d,paint(W))
    nib(c,'M 7 -6 L 7 -1 M 12 -7 L 12 -1 M 17 -6 L 17 -1',1.3,BLACK,0)
    c.restore()
def page_ring(c,x,y,col,r=5.45):
    # Match the hollow, split mark on the native draggable page.
    arc=rect(x-.73*r,y-.73*r,1.46*r,1.46*r)
    for angle,sweep,opacity in [(6.,258.,1.),(276.,78.,.52)]:
        brush=paint(col,opacity,.53*r)
        brush.setStrokeCap(sk.Paint.kButt_Cap)
        c.drawArc(arc,angle,sweep,False,brush)
def property_status(c,x,y,col=0xA6A39F):
    for j in range(8):
        a=j*pi/4.
        line1(c,x+4.*cos(a),y+4.*sin(a),x+7.*cos(a),y+7.*sin(a),col,1.44)
def property_date(c,x,y,col=0xA6A39F):
    rr(c,x-7.,y-6.5,14.,13.,2.15,col)
    rr(c,x-5.8,y-3.35,11.6,8.65,1.04,W)
    for j in range(3):
        for i in range(3):
            if (i,j) in ((0,0),(2,2)):continue
            disk(c,x+3.*(i-1),y+1.+2.45*(j-1),.68,col)
def swatch(c,x,y,selected,col):
    rr(c,x-6,y-6,12,12,3.8,col)
    if selected:rr(c,x-9,y-9,18,18,5,col,stroke=1.45)
def sidebar(c):
    rr(c,-345,-414,260,1070,0,0xF8F8F8)
    fragment(c,5,3,118,32,-340,-407)
    line1(c,-85,-414,-85,628)
    ui(c,'July 2026',-325,-336,14.4,weight='Book')
    for j in range(2):
        xf(c,-140+28*j,-336,1,180*j)
        nib(c,'M -4 1 L 0 -3 4 1',1.1,GREY,0);c.restore()
    for j,name in enumerate('Su Mo Tu We Th Fr Sa'.split()):
        ui(c,name,-318+j*34,-303,11.4,SUBTLE,'Book',.5)
    for k,week in enumerate(Calendar(firstweekday=6).monthdatescalendar(2026,7)):
        for j,d in enumerate(week):
            x=-318+j*34;y=-268+34*k
            if d.day==31:rr(c,x-14,y-14,28,28,5,RED)
            ui(c,d.day,x,y,13,W if d.day==31 else (0xBDBDBD if d.month!=7 else BLACK),'Book',.5)
    line1(c,-345,-102,-85,-102)
    ui(c,'Studio',-325,-70,13,GREY,'Book')
    for j,(label,kind) in enumerate([('Personal',AMBER),('Print shop',GREEN),('Workshops',LILAC)]):
        y=-31+j*36
        swatch(c,-323,y,False,kind[0]);ui(c,label,-302,y)
    line1(c,-345,71,-85,71)
    ui(c,'Notion',-325,102,13,GREY,'Book')
    swatch(c,-323,137,True,BLUE[0]);ui(c,'Illustration tasks',-302,137)
def header(c):
    u=-337.
    # Current month and year. Day and Today follow the first-party Day toolbar.
    ui(c,'July',-63,u,29,BLACK,'Strong',ls=-.055)
    ui(c,'2026',-3,u,29,BLACK,'Text',ls=-.046)
    fragment(c,626,3,48,45,SPAN-295,-406)
    for j,(label,w) in enumerate([('Day',70),('Today',73)]):
        x=SPAN-238+87*j
        rr(c,x,-399,w,34,4,0xFCFCFC)
        rr(c,x,-399,w,34,4,0xDDDDDD,stroke=.9)
        ui(c,label,x+(26 if not j else 36),-382,15,BLACK,'Book',.5)
        if not j:path(c,[(x+47,-384),(x+51,-380),(x+55,-384)],1.2,BLACK)
    fragment(c,890,7,64,36,SPAN-72,-399)
    for label,x in [('+',-73),('PDT',-24)]:ui(c,label,x,-300,15 if label=='+' else 11,GREY,'Book',.5)
    ui(c,'Fri',SPAN/2-9,-300,16,BLACK,'Book',1)
    rr(c,SPAN/2-4,-312,28,24,5,RED)
    ui(c,'31',SPAN/2+10,-300,16,W,'Book',.5)
    ui(c,'±',SPAN-15,-301,17,GREY,'Text',.5)
    line1(c,-85,TOP,SPAN,TOP)
    line1(c,SPAN,-415,SPAN,707)
def context(c):
    fragment(c,961,0,319,700,SPAN+1,-410)
@lru_cache(1)
def control_source():
    return sk.Image.open(str(HERE/'source'/'list-panel.png'))
def linked_page(c,b):
    # Same native Page context panel and genuine Manage in Notion control
    # documented in Notion’s list panel example. The task has two properties.
    xf(c,SPAN+1.,0.)
    rr(c,0.,-410.,319.,930.,0,W)
    fragment(c,961.,0,319.,57.,0.,-410.)
    ui(c,'Page',17.,-307.,14.5,BLACK,'Book')
    for j in range(3):disk(c,287.+j*5.,-307.,1.4,GREY)
    ui(c,BOOK,17.,-264.,14.7,BLACK,'Text')
    for y in (-239.,-79.,-26.,25.):line1(c,0.,y,319.,y)
    rr(c,20.,-219.,14.,14.,2.,0xC6C4C1)
    rr(c,22.,-214.,10.,7.,.5,W)
    for x in (23.,30.):line1(c,x,-220.,x,-218.,0xC6C4C1,1.9)
    ui(c,'Date',37.,-212.,14.3,SUBTLE,'Book')
    ui(c,'2 PM',47.,-176.,14.5)
    line1(c,98.,-176.,109.,-176.,0xB4B4B3,1.32)
    path(c,[(105.,-180.),(109.,-176.),(105.,-172.)],1.29,0xB4B4B3)
    ui(c,'3 PM',118.,-176.,14.5)
    ui(c,'1h',162.,-176.,14.5,GREY)
    ui(c,'Fri Jul 31',47.,-141.,14.5)
    rr(c,17.,-109.,18.,11.,6.,0xC7C7C7)
    disk(c,22.7,-103.5,4.35,W)
    ui(c,'All-day',43.,-104.,14.4)
    rr(c,19.,-58.,13.,10.,1.7,SUBTLE,stroke=1.2)
    for y in (-55.,-51.5):line1(c,19.,y,32.,y,SUBTLE,1.)
    line1(c,23.5,-58.,23.5,-48.,SUBTLE,1.)
    rr(c,28.,-51.,8.,8.,2.,W)
    rr(c,29.,-50.,6.,6.,1.6,BLUE[0])
    ui(c,'Illustration tasks',41.,-52.,14.4,BLACK,'Book')
    ui(c,'Calendar',168.,-52.,14.,GREY)
    for i in range(8):
        a=i*pi/4.
        line1(c,26.+3.*cos(a),4.*sin(a),26.+6.*cos(a),7.*sin(a),0xABA9A6,1.25)
    ui(c,'Status',42.,0.,14.4,SUBTLE,'Book')
    rr(c,189.,-12.5,113.,25.,13.,0xDCEAF5)
    disk(c,201.,0.,4.5,0x4786BD)
    ui(c,'In progress',212.,0.,14.1,BLACK,'Book')
    hover=ramp(b,31.25,31.53)
    pressed=pulse(b,READ+.026,.097)
    blit(c,control_source(),6.,33.,307.,40.54,crop=rect(2898.,1454.,924.,122.))
    rr(c,7.8,35.35,302.,33.75,6.6,BLACK,.055*hover+.108*pressed)
    c.restore()
def week(c,b):
    sidebar(c);header(c)
    if MODE=='manage' and b>=DROP:linked_page(c,b)
    else:context(c)
    line1(c,0,TOP,0,555)
    for j in range(-4,8):
        y=j*H
        line1(c,-7,y,SPAN,y)
        stamp=((j+3)%12)+1
        ui(c,str(stamp)+' PM',-13,y,11.5,0x969696,'Text',1)
    event(c,0,TOP+1,SPAN-16,H-2,'Check proofs','12–1PM',GREEN)
    event(c,0,H*3.5+1,SPAN-16,H*.5-2,'Collect artwork','7:30PM',LILAC)
@lru_cache(maxsize=65)
def shade_cached(kind,w):
    # Cache only soft light. Every hard contour, glyph and stroke stays native.
    pane=kind=='app'
    h,r,m,quality=(990.,13.,81.,1.) if pane else (66.,7.,43.,1.5)
    iw=int(round((w+2*m)*quality));ih=int(round((h+2*m)*quality))
    p=sk.Surface(iw,ih);c=p.getCanvas();c.clear(0)
    c.scale(iw/(w+2*m),ih/(h+2*m));c.translate(m,m)
    if pane:
        rr(c,0.,5.,w,h,r,BLACK,.12,blur=19.)
        rr(c,0.,0.,w,h,r,BLACK,.06,blur=1.2)
    else:
        rr(c,3.,7.,w,h,r,0x000008,.18,blur=9.)
        rr(c,1.,3.,w,h,r,0x030318,.13,blur=2.2)
    return p.makeImageSnapshot(),m,h
def shade(c,x,y,width,kind='event',opacity=1.):
    p,m,h=shade_cached(kind,round(width))
    blit(c,p,x-m,y-m,width+2*m,h+2*m,opacity)
def event(c,x,y,w,h,title,time,kind,selected=0.,ring=False,o=1.,shadow=0.):
    if o<=0:return
    xf(c,x,y)
    if shadow>.001:shade(c,0,0,w,opacity=shadow)
    raw,base,ink,low=kind
    bg=tint(base,raw,selected)
    main=tint(ink,W,selected)
    muted=tint(low,W,selected)
    box(c,0,0,w,h,5.6)
    rr(c,0,0,w,h,0,bg,o)
    rr(c,0,0,5.2,h,0,raw,o)
    xpos=11.4
    if ring:
        page_ring(c,20.,13.4,tint(bg,main,o),5.45)
        xpos=32.
    if h<42:
        ui(c,title,xpos,14.8,14.,main,'Book',o=o)
        ui(c,time,xpos+width(title,14,'Book',-.008)+5,15,11.4,muted,'Text',o=o)
    else:
        ui(c,title,xpos,13.4,14.7,main,'Book',o=o)
        ui(c,time,xpos,32.,12.45,muted,'Text',o=o)
    c.restore()
def gaze(b):
    # Macro labels separate as the camera reveals one shared time.
    keys=[(16,188.,28.,493.),(17.2,182.,23.,482.),(18.9,188.5,22.,496.),
          (20.7,207.,-124.,1234.),(22.8,209.,-126.,1217.),(24.4,185.,-41.,510.),
          (25.6,184.,-40.,512.),(27.,182.,-42.,515.),(29.3,182.,-42.,515.),
          (30.65,183.,-40.,513.),(31.99,100.,-108.,201.)]
    if MODE=='manage':
        keys=keys[:-3]+[(29.56,182.,-42.,515.),
            (30.69,338.5,-123.,845.),(30.99,338.5,-123.,845.),
            (31.87,532.,-70.,595.),(32.11,535.,-70.,591.)]
    for (a,x,y,w),(end,X,Y,Wd) in zip(keys,keys[1:]):
        if b<=end:
            u=ease(b,a,end,2.4) if a>16 else arrival(b,a,end,3.)
            return mix(x,X,u),mix(y,Y,u),zoom(w,Wd,u)
    return keys[-1][1:]
def drag(c,b,beat):
    cx,cy,width_css=gaze(b)
    frame(c,960,540,1920/width_css,anchor=(cx,cy))
    if width_css>535.:
        c.clear(color(0xF5F4F1))
        shade(c,-345.,-410.,1106.,'app')
        box(c,-345.,-410.,1106,990,13.)
        rr(c,-345.,-410.,1106,990,0,W)
    week(c,b)
    pick=beat>=CLICK
    drop=beat>=DROP
    lift=ease(b,CLICK+.08,CLICK+.57)
    move=ease(b,26.06,28.28,2.02)
    settle=arrival(b,DROP,DROP+.37)
    gold=ease(b,DROP+.019,DROP+.82,1.48)
    a=SPAN*.50
    w=a-5
    gold_x=mix(a,0,gold)
    event(c,gold_x,1,SPAN-16-gold_x,H-2,KITE,'4–5PM',AMBER)
    on=float(pick and (MODE=="manage" or beat<30.39))
    if not pick:
        event(c,0,1,w,H-2,BOOK,'4–5PM',BLUE,ring=True)
    else:
        # The retained source, projected destination, and live item each have a separate job.
        x=(5.*lift+4.*sin(pi*move))*(1-settle)
        y=Z*move-6.*lift*(1.-settle)
        new_width=mix(w,SPAN-16.-12.*(1.-settle),ease(b,27.04,27.68,1.68))
        quarter=round(ease(beat,26.06,28.28,2.02)*8)
        start=16*60-quarter*15
        stamp=lambda m:str(m//60-12)+((':%02d'%(m%60)) if m%60 else '')
        time=stamp(start)+'–'+stamp(start+60)+'PM'
        if not drop:
            event(c,0,1,w,H-2,BOOK,'4–5PM',BLUE,ring=True,o=.29)
            rr(c,1.3,-quarter*.25*H+1.4,new_width-2.6,H-2.8,5.2,RED,.96,stroke=1.65)
        event(c,x,y+1,new_width,H-2,BOOK,time,BLUE,on,True,shadow=lift*(1-settle))
    travel=ease(b,23.87,25.25,2.2)
    leave=ease(b,DROP+.21,30.45,2.)
    px=mix(337.,161.,travel)-23*sin(pi*travel)+5.*lift*(1-settle)+4.*sin(pi*move)+leave*220.
    py=mix(104.,32.,travel)-53*sin(pi*travel)+Z*move-6.*lift*(1.-settle)+71.*leave
    squeeze=1.-.14*pulse(b,CLICK+.06,.09)
    if MODE=='manage' and b>=DROP+.21:
        visit=ease(b,29.52,31.69,1.67)
        px=161.+522.*visit+35.*sin(pi*visit)
        py=-104.+157.*visit-85.*sin(pi*visit)
        squeeze=1.-.13*pulse(b,READ+.045,.083)
        pointer(c,px,py,.424*squeeze,-11,0x060607)
    elif pick and not drop:
        pointer_glove(c,px-8,py+4,.91*squeeze)
    elif b>23.1:
        pointer(c,px,py,.424*squeeze,-11,0x060607,ramp(b,23.70,24.02)*(1-ramp(b,30.15,30.45)))
    c.restore()

@lru_cache(1)
def attached_proof():
    # User content of the original Notion page, not another application control.
    from plates import card_art,PROOF_SCALE
    u=sk.Surface(round(800*PROOF_SCALE),round(940*PROOF_SCALE))
    p=u.getCanvas();p.scale(PROOF_SCALE,PROOF_SCALE)
    card_art(p,False)
    return u.makeImageSnapshot()
def page(c,b,beat):
    # Match the title and time to the same entry in its original Notion database.
    left=-283.
    ratio=width(BOOK,41,'Strong',-.033)/width(BOOK,14.7,'Book',-.008)
    x=remap(b,[(32,left+68*ratio),(33.56,-24),(35.9,-18),(38,-90.875)])
    y=remap(b,[(32,-33+13.6*ratio),(33.56,14),(35.9,16),(38,292.5)])
    u=zoom_curve(b,[(32,201.*ratio),(33.56,694),(35.9,682),(38,471.25)])
    if MODE=='manage':
        # End the curl on the task itself. Hold the top of the printed proof
        # below trim until the downward move into the actual artwork starts.
        x=remap(b,[(32.39,-71.),(33.64,-83.),(35.9,-82.),(38,-90.875)])
        y=remap(b,[(32.39,-28.),(33.64,-21.),(35.9,-18.),(38,292.5)])
        u=zoom_curve(b,[(32.39,535.),(33.64,518.),(35.9,502.),(38,471.25)])
    frame(c,960,540,1920/u,anchor=(x,y))
    xf(c,left,-98)
    # Genuine Notion mark. Name of demonstration database.
    svg(c,str(HERE/'source'/'icon-raw'),10,6,19)
    ui(c,'Illustration tasks',25,6,15,GREY,'Book',ls=-.02)
    ui(c,BOOK,0,65,41,0x2F2E2B,'Strong',ls=-.033)
    for j,key in enumerate(['Date','Status']):
        row=121+j*39
        if key=='Date':
            property_date(c,9,row)
            ui(c,'July 31, 2026 2:00 PM',161,row,15.2,0x30302C,'Text',ls=-.017)
            start=161+width('July 31, 2026 2:00 PM',15.2,'Text',-.017)+7
            line1(c,start,row,start+12,row,BLACK,1.15)
            path(c,[(start+7,row-4),(start+12,row),(start+7,row+4)],1.15,BLACK)
            ui(c,'3:00 PM',start+19,row,15.2,0x30302C,'Text',ls=-.017)
        else:
            property_status(c,9,row)
            rr(c,161,row-11,110,22,11,0xDCECF8)
            disk(c,173,row,4.4,0x3D95D4)
            ui(c,'In progress',184,row,14.3,0x263957,'Book')
        ui(c,key,25,row,14.6,SUBTLE)
    line1(c,0,201,581,201)
    if y+u*(9/32)>=132.5:
        blit(c,attached_proof(),0,231,580.,681.5)
    c.restore();c.restore()
def proof(b,width=960):
    s=sk.Surface(width,round(width*9/16));c=s.getCanvas();c.scale(width/1920,width/1920)
    c.clear(0xffffffff)
    (drag if b<32 else page)(c,b,b)
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:,:,:3]
if __name__=='__main__':
    for b in [18,21.5,25,27,28.8,29.8,31.8,35]:
        guard.budget(HERE)
        cv.imwrite(str(HERE/'prev'/f'ui-{b}.png'),proof(b)[:,:,::-1])

