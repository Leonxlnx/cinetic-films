"""Desktop Firefox, Nova skin. Sizes in CSS pixels. Website content is original."""
from paint import *

WIDTH=1280
HEIGHT=720
NBAR=50
TBAR=46
SIDE=216
TINT='#59448F'
UI2='#35284F'
PALE='#F7F6FB'
RULE='#D6D1E2'
BRIGHT='#704BDE'
FADED='#736B87'
TABINK='#35264F'
CITRUS='#FA5C28'
CORAL='#F75A48'
PINE='#106958'
FIRE='#ED4F1D'
GROUP='#0A726C'
GROUPBG='#C8F6F0'
NAVSTART='#F0EBFF'
NAVEND='#FFEFE8'
sites={
 'home':('New Tab',''),
 'dive':('Mystery dive','below.example/dives/marianas'),
 'depth':('Ocean zones','soundings.example/ocean-zones'),
 'plankton':('Plankton library','drifters.example/collections'),
 'blue':('Jellyfish gallery','opensea.example/gallery'),
 'french':('Méduses','estran.example/meduses'),
 'english':('Jellyfish','estran.example/meduses'),
 'match':('Crossota','estran.example/meduses/crossota'),
 'notes':('Dive log','logbook.example/marianas'),
}
def hand_path():
    p=sk.Path().moveTo(-1.6,13)
    p.lineTo(-1.6,1.9).cubicTo(-1.6,-.6,1.7,-.7,1.7,1.8)
    p.lineTo(1.7,7.3).cubicTo(2.45,5.63,4.82,5.83,5.09,7.73)
    p.cubicTo(6.6,6.20,8.35,7.4,8.45,8.7)
    p.cubicTo(10.43,7.67,11.67,9.11,11.66,10.8)
    p.lineTo(11.62,13.13).cubicTo(11.42,16.31,9.76,18.19,9.61,20.10)
    p.lineTo(9.6,21.04).lineTo(-.2,21.04).lineTo(-.35,19.65)
    p.cubicTo(-1.39,18.7,-2.16,17.74,-3.04,16.53)
    p.lineTo(-6.34,12.40).cubicTo(-8.14,9.59,-5.69,8.46,-3.73,10.45)
    p.lineTo(-1.6,13).close()
    return p
ARROW=poly([(0,0),(0,19),(4.86,14.18),(8.86,22.64),(12.48,20.92),(8.55,12.69),(15.46,12.69)],True)
HAND=hand_path()
RESIZE=poly([(-12,0),(-6,-5.5),(-6,-1.7),(6,-1.7),(6,-5.5),(12,0),(6,5.5),(6,1.7),(-6,1.7),(-6,5.5)],True)
def pointer(c,x,y,style='arrow',size=1,press=0,op=1,angle=0):
    if op<=0:return
    with local(c,x,y,size*(1-press*.104),angle):
        if style=='cross':
            for col,sw in [('#02040A',3.0),(WHITE,1.3)]:
                seg(c,-11,0,11,0,col,sw,op)
                seg(c,0,-11,0,11,col,sw,op)
            return
        if style=='text':
            for col,sw in [(WHITE,3.0),('#090A11',1.31)]:
                seg(c,0,-7.3,0,7.3,col,sw,op)
                for d in (-1,1):
                    e=sk.Path().moveTo(-3.3,9*d).quadTo(0,9*d,0,6.85*d).quadTo(0,9*d,3.3,9*d)
                    draw(c,e,col,sw,op)
            return
        path={'hand':HAND,'resize':RESIZE,'arrow':ARROW}[style]
        with local(c,.58,1.35):draw(c,path,'#0E0920',sw=1.75,op=.23*op,blur=1.35)
        draw(c,path,'#090A11',sw=1.88,op=op)
        draw(c,path,tint(WHITE,'#DDDCE8',press),op=op)
        if style=='hand':
            for i,(u,v) in enumerate([(1.7,7.1),(5.09,7.74),(8.45,8.8)]):
                seg(c,u,v,u,v+3-i*.43,'#15141C',.84,op)

@memo(2)
def tinted_paper(sidebar=False):
    width,height=(216,670) if sidebar else (512,288)
    pixels,b=canvas(width,height)
    b.clear(argb('#F2EEFC'))
    if sidebar:shade=grad((0,0),(width,height),['#EFEAFF','#F5F0FE','#F2ECFE'])
    else:shade=grad((.08*width,.5*height),(width,-.06*height),['#EEE9FF','#F4ECFC','#FDFAF3','#FFECE8'],[0,.36,.78,1])
    rect(b,0,0,width,height,shade)
    arr=np.asarray(pixels.makeImageSnapshot())
    return sk.Image.fromarray(arr,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def browser_back(c,x=0,y=0,w=WIDTH,h=HEIGHT):
    # The browser frame's selected Nova theme, violet at the left and warm at the right.
    photo(c,tinted_paper(),x,y,w,h)
def chrome_bg(c,w,h,sidebar=0,tabs=1):
    rect(c,0,0,w,h,'#F3EEFC')
    with local(c):
        clip(c,0,0,w,NBAR+TBAR*tabs+8,aa=False)
        browser_back(c,w=w,h=h)
    if sidebar:photo(c,tinted_paper(True),0,NBAR,sidebar,h-NBAR)
    if tabs>0:rect(c,0,TBAR*tabs,w,NBAR,'#F9F5FB')
def windows(c,w,y):
    # Unmaximized Windows title controls.
    for i in [3,2,1]:
        x=w-46*i+23
        if i==3:seg(c,x-4.8,y+.2,x+4.8,y+.2,TABINK,.9)
        elif i==2:center_rect(c,x,y,9.2,9.2,TABINK,.65,sw=.9)
        else:
            seg(c,x-4.5,y-4.5,x+4.5,y+4.5,TABINK,.95)
            seg(c,x+4.5,y-4.5,x-4.5,y+4.5,TABINK,.95)
def hover(c,x,y,size=32,strength=0,pressed=0,r=None,col=UI):
    if strength>0:center_rect(c,x,y,size,size,col,size/2 if r is None else r,op=(.096+.072*pressed)*strength)
def chevron(c,x,y,d=0,size=5,col=LABEL,op=1):
    with local(c,x,y,size/5,d):
        p=poly([(-4.5,-2.15),(-.28,1.93),(.27,1.93),(4.5,-2.15)])
        draw(c,p,col,sw=1.35,op=op)

def emblem(c,k,x,y,size,op=1,light=False):
    """Favicon artwork for fictional web publications, also used in their mastheads."""
    if op<=0 or size<.1:return
    if k=='home':icon(c,'logo',x,y,size,op=op);return
    with local(c,x,y,size/40):
        with opacity(c,op,(-21,-21,42,42)):
            if k=='dive':
                # Sunlit surface and a down-facing scallop.
                circ(c,0,0,19.7,'#162548' if not light else WHITE)
                p=sk.Path().moveTo(-14,-1).cubicTo(-10,-13,1,-17.5,10,-10)
                p.cubicTo(4,-11,1,-8,0,-5).cubicTo(-3,-.2,-7,1,-14,-1).close()
                draw(c,p,'#FE8B5C')
                p=sk.Path().moveTo(-12,5).cubicTo(-4,7,0,1.7,3,-2.45)
                p.cubicTo(5.5,-6,9,-7.2,14,-4.3).cubicTo(11.5,4,0,11,-12,5).close()
                draw(c,p,'#F43D35' if light else '#FFF3D6')
                circ(c,7,9,3.8,'#F43D35' if light else '#5EE4DB')
            elif k=='depth':
                rect(c,-19,-19,38,38,'#1E64E1',10)
                for j in range(3):
                    p=poly([(-11,-9+j*7),(0,-4+j*7),(11,-9+j*7)])
                    draw(c,p,'#BAF8EB' if j==2 else WHITE,sw=2.6)
            elif k=='plankton':
                for i in range(10):
                    with local(c,0,0,1,36*i):
                        oval(c,0,-11,2.4,7.25,'#FF6149')
                circ(c,0,0,4.8,'#BA2F43')
            elif k=='blue':
                circ(c,0,0,19,'#1744E3')
                for i in range(3):
                    p=sk.Path().moveTo(-12,-5+i*5.7).cubicTo(-4,-7+i*5.7,-6,-13+i*5.7,1,-7+i*5.7)
                    p.cubicTo(5,-3+i*5.7,8,-6+i*5.7,12,-9+i*5.7)
                    draw(c,p,WHITE,sw=2.1)
            elif k in ('french','english','match'):
                shade='#E84E21' if not light else WHITE
                # Tidal lines. Narrow ripples become one shore.
                for i in range(6):
                    a=pi*(i+.5)/6
                    x0=17.95*math.cos(a);y0=17.95*math.sin(a)
                    seg(c,-y0,-x0,y0,-x0,shade,2.9)
                circ(c,7,-4,4.15,'#FFD56A')
            elif k=='notes':
                col='#006C61'
                with local(c,0,0,1,-7):
                    rect(c,-16,-18,32,36,col,5)
                    seg(c,-9,-18,-9,18,'#8DE8BE',1.8)
                    for i in range(3):seg(c,-4,-9+5*i,9-(5 if i==2 else 0),-9+5*i,WHITE,1.7)
            elif k=='map':
                p=poly([(-18,-12),(-6,-16),(6,-12),(18,-16),(18,12),(6,16),(-6,12),(-18,16)],True);draw(c,p,'#F2B538')
                draw(c,poly([(-6,-16),(6,-12),(6,16),(-6,12)],True),'#FA7438')
                circ(c,5,-2,7,'#214963');circ(c,5,-2,2.7,'#FFEEC0')
            else:raise KeyError(k)

def tab_outline(c,x,y,w,h,active=1,hovered=0):
    if hovered>0:rect(c,x,y,w,h,UI,h/2,.082*hovered)
    if active>0:
        ring=grad((x+w*.15,y+h*.32),(x+w*.85,y+h*.68),['#B18EF7','#FFA06E'])
        rect(c,x,y,w,h,ring,h/2,active)
        rect(c,x+1.25,y+1.25,w-2.5,h-2.5,WHITE,h/2,active)
def tab(c,k,x,y,w,active=0,hot=0,op=1,pip=False,showx=True,h=34):
    # A true 16px favicon is registered in the same position in both layouts.
    if op<=0:return
    with opacity(c,op,(x-1,y-1,w+2,h+2)):
        tab_outline(c,x,y,w,h,active,hot)
        cy=y+h/2
        emblem(c,k,x+17,cy,16)
        available=w-42-(23 if showx else 0)
        if available>20:
            title=sites[k][0]
            with local(c):
                clip(c,x+29,y,available+4,h)
                label(c,title,x+31,cy+.33,13,TABINK,'ui')
            if pip:icon(c,'pip',x+w-43,cy,13.5,LABEL)
        if showx and w>76:icon(c,'close',x+w-17,cy,13.8,LABEL)
def group_chip(c,x,y,w=100,open=0,op=1,hot=0):
    col=tint(GROUP,'#004841',hot*.46)
    rect(c,x,y,w,26,tint(GROUPBG,col,open),13,op)
    rect(c,x+.5,y+.5,w-1,25,col,12.5,op*(1-open),1)
    mid(c,'Field guides',x+w/2,y+13,12.8,WHITE if open>=.69 else ('#053532' if open>.06 else GROUP),family='uis',op=op)
def horizontal(c,w=WIDTH,k='home',t=0,hot=0):
    # A collapsed group keeps references to the right of the video.
    tab(c,k,10,6,205,1,op=1,pip=t>0)
    group_chip(c,226,10,96)
    tab(c,'notes',327,6,170,0)
    hover(c,516,23,31,hot)
    icon(c,'plus',516,23,16,TABINK)
    chevron(c,w-160,23,col=UI)
    windows(c,w,23)

def bar(c,w=WIDTH,k='home',y=TBAR,vertical=0,side=0,action='',hover_power=0,pressed=0,split=False):
    # Back, forward, reload; real sidebar control and URL bar page actions.
    center=y+NBAR/2
    field_start=160
    field_end=w-168-137*vertical
    field_w=field_end-field_start
    home=k=='home'
    left=(('sideon' if side>100 else 'side'), 'back','forward','reload')
    for i,name in enumerate(left):
        x=24+i*38
        active=action==name or i==0 and action=='sidebar'
        hover(c,x,center,32,hover_power if active else 0,pressed)
        icon(c,name,x,center,16,TINT,op=.31 if (i==2 or i==1 and not (k in ('dive','match'))) else .95)
    rect(c,field_start,center-16,field_w,32,'#FCFAFD' if not vertical else '#F9F6FC',16)
    rect(c,field_start+.5,center-15.5,field_w-1,31,'#BCB5CB',15.5,.47,1)
    left_x=field_start+16
    if home:
        rect(c,field_start+3,center-13,43,26,'#E6E2EF',14)
        icon(c,'search',left_x,center,16,LABEL)
        chevron(c,left_x+20,center,size=3.4)
        label(c,'Search or enter address',field_start+55,center,14,MUTED)
    else:
        icon(c,'shield',left_x,center,16,LABEL)
        domain,rest=sites[k][1].split('/',1)
        lx=label(c,domain,field_start+33,center-.15,14,UI)
        label(c,'/'+rest,field_start+33+lx,center-.15,14,MUTED)
        controls=['star']
        if split and k!='notes':controls.append('splitR' if k!='dive' else 'split')
        if k in ('french','english','match'):controls.append('translate')
        for i,name in enumerate(controls):
            x=field_end-17-i*30
            hover(c,x,center,27,hover_power if name==action else 0,pressed)
            if name=='translate' and k!='french':
                rect(c,x-27,center-11,40,22,'#EFE8FF',11)
                icon(c,name,x-16,center,14,BRIGHT)
                label(c,'en',x+2,center,10.5,BRIGHT,'uis',align=.5)
            else:icon(c,name,x,center,16,BRIGHT if name==action and pressed else LABEL)
    for i,name in enumerate(('screen','user','extension','menu')):
        x=field_end+25+38*i
        hover(c,x,center,32,hover_power if action==name else 0,pressed)
        icon(c,name,x,center,16,TINT)
    if vertical>0:
        with opacity(c,vertical,(w-139,y+1,139,47)):windows(c,w,center)
    seg(c,0,center+24.8,w,center+24.8,'#6F6387',.62,.23)

def sidebar(c,w=SIDE,k='dive',expanded=0,show=1,pip=0,hot='',hotness=0,split=False,translated=False):
    if w<2 or show<=0:return
    with local(c):
        clip(c,0,NBAR,w+1,HEIGHT-NBAR)
        with opacity(c,show,(0,NBAR,w+1,HEIGHT-NBAR)):
            names=['depth','plankton','blue','english' if k in ('english','match') or split or translated else 'french']
            if split:
                if split!='picker':names=names[:3]
                title='home' if split=='picker' else 'match' if split=='matched' else k if k in ('english','match') else 'english'
            base=NBAR+6
            available=w-16
            tw=available
            slim=smooth(w,140,48)
            # When the sidebar collapses only favicons remain.
            if split:
                # Firefox's vertical tab pair folds to one column below 211px.
                stacked=w<211
                block=72 if stacked else 34
                active=k in ('dive','match','english')
                rect(c,5,base-3,w-10,block+6,'#DDD6F0' if active else '#EBE7F5',14)
                if not active:rect(c,5,base-3,w-10,block+6,'#D6CDE2',14,sw=.95)
                chord=tw if stacked else (tw-3.5)/2
                for j,name in enumerate(('dive',title)):
                    xx=8+(0 if stacked else (chord+3.5)*j)
                    yy=base+(38*j if stacked else 0)
                    tab(c,name,xx,yy,chord,1 if active and name==k else 0,showx=stacked)
                if stacked:base+=38
            else:
                tab(c,'dive',8,base,tw,1 if k=='dive' else 0,hotness if hot=='dive' else 0,pip=pip>0)
            if slim<.98:
                group_chip(c,12,base+44,100,expanded,op=1-slim,hot=hotness if hot=='group' else 0)
            if slim>0:
                circ(c,24,base+57,10,GROUP,slim)
                mid(c,'F',24,base+57,11.5,WHITE,op=slim)
            total=38*len(names)
            n=base+76
            if expanded>0:
                with local(c):
                    clip(c,0,n-2,w,total*expanded+1)
                    seg(c,10,n,10,n+total*expanded-5,GROUP,2,expanded)
                    for i,name in enumerate(names):
                        local_t=stage(expanded,0.10*i,.75+.08*i)
                        if local_t<=0:continue
                        name='match' if name=='english' and k=='match' else name
                        tab(c,name,16-8*slim,n+i*38-12*(1-local_t),tw-8+8*slim,1 if name==k else 0,hotness if hot==name else 0,op=local_t)
            yy=n+total*expanded+3
            tab(c,'notes',8,yy,tw,1 if k=='notes' else 0,hotness if hot=='notes' else 0)
            yy+=54
            icon(c,'plus',25,yy,16,LABEL)
            label(c,'New Tab',41,yy+.4,13.2,LABEL,'ui',op=1-slim)
            for i,(ico,txt) in enumerate([('settings','Customize sidebar'),('star','Bookmarks'),('history','History')]):
                yy=HEIGHT-24-i*37
                icon(c,ico,25,yy,16,TINT)
                label(c,txt,41,yy,13,LABEL,op=1-slim)
def content_box(tabs=1,side=0):
    return side,TBAR*tabs+NBAR,WIDTH-side,HEIGHT-TBAR*tabs-NBAR
def window(c,k='home',tabs=1,side=0,expanded=0,pip=0,hot='',strength=0,pressed=0,split=False,translated=False):
    chrome_bg(c,WIDTH,HEIGHT,side,tabs)
    if tabs>0:
        with opacity(c,tabs,(0,0,WIDTH,TBAR)):horizontal(c,WIDTH,k,pip)
    bar(c,WIDTH,k,TBAR*tabs,1-tabs,side,hot,strength,pressed,split)
    if side:sidebar(c,side,k,expanded,1-tabs,pip,hot,strength,split,translated)
    return content_box(tabs,side)

def home_page(c,w,h,hot=0,pressed=0,roll=0,wall=None,drift=0,more=0):
    walltype=WHITE if wall else UI
    if wall is True:
        pass
    elif wall:
        photo(c,wall,0,0,w,h,anchor=(.33,.16+drift*.68),zoom=1.04)
    else:
        rect(c,0,0,w,h,'#F7F6FB')
    # Customized page with widgets, stories, weather and sponsored shortcuts off.
    mx=w/2;my=h*.416
    icon(c,'logo',mx-60,my-83,64)
    icon(c,'word',mx+39,my-82,105*80/359,walltype)
    field_width=min(726.4,w-120)
    x=mx-field_width/2
    rect(c,x,my-23,field_width,51,UI,27,.038,blur=9)
    rect(c,x,my-26,field_width,52,WHITE,26)
    rect(c,x+.5,my-25.5,field_width-1,51,'#CEC9DA',25.5,sw=1)
    icon(c,'search',x+28,my,20,LABEL)
    label(c,'Search or enter address',x+52,my,16,FADED)
    for i,(name,desc) in enumerate([('notes','Dive log'),('depth','Soundings'),('dive','Dive films'),('plankton','Plankton'),('map','Ocean map')]):
        tx=mx+(i-2)*87
        ty=my+103+roll*(i-2)
        focus=hot if i==2 else 0
        z=1-(pressed*.075 if i==2 else 0)
        size=64+11*focus
        with local(c,tx,ty-5.5*focus,z):
            center_rect(c,0,1.5,size-1,size-1,'#241738',12,.035,blur=3)
            center_rect(c,0,0,size,size,WHITE,12)
            emblem(c,name,0,.4,35)
        if i==2:icon(c,'/global/icons/more.svg',tx+23.5,ty-29,16,UI,more)
        mid(c,desc,tx,ty+47,12.5,walltype)
    circ(c,w-35,h-33,17,VIOLET)
    with local(c,w-35,h-33,1,-43):
        rect(c,-4.8,-1.5,10.8,3,WHITE,.6,sw=1.3)
        seg(c,3,-1.4,3,1.4,WHITE,1)
        draw(c,poly([(-8,0),(-5.3,-1.8),(-5.3,1.8)],True),WHITE)
    return mx,my+103
def boardtest():
    s,c=canvas(1536,864);c.scale(1.2,1.2)
    x,y,w,h=window(c)
    with region(c,x,y,w,h):px,py=home_page(c,w,h,.84)
    pointer(c,x+px+16,y+py+12,'hand')
    write(s,'style/home-test.jpg')
if __name__=='__main__':boardtest()

