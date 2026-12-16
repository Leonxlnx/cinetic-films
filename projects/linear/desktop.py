"""Selected product details drawn against the first-party Codex and Browser UI references."""
from blocking import *
import bay
import opener as O
from PIL import Image
WHITE='FFFFFF'
BLACK='171719'
BODY='202023'
SECOND='6B6D70'
LABEL='86878A'
RULE='E3E4E7'
RAIL='EFEFEF'
PANE='F9F9F9'
CHIP='F1F1F2'
BLUE='2C6CD1'
PIN='3689F2'
TINT='EAF2FE'
GREEN='159153'
RUBY='B2425C'
MONO='141E30'
SIDE=628
BOUND=1757
THUMB=142
TX=BOUND-THUMB*.5
TY=223
TAG='Line 2 replay'
BEGIN=263
LIFT=351
DOCK=403
REPLY=486
RELEASE=567
LEAVE=635
MESSAGE='Add Harbor to Line 2. Test the replay.'
MW=tw(MESSAGE,39,428,k=-.023)+73
MX=BOUND-MW
MY=476
NOTE_X=753
NOTE_Y=709
SECOND_Y=776
NOTE_SZ=38.5
NOTE_W=428
NOTE_K=-.024
def note_width(s):return tw(s,NOTE_SZ,NOTE_W,k=NOTE_K)
IN=note_width('Line 2 in ')
NOTELINK_W=tw('route.js',NOTE_SZ,488,k=NOTE_K)+64
FILE_START=NOTE_X+IN+8
NAME_A=NOTE_X
NAME_B=NOTE_X+note_width('West End to ')
def stroke(c,icon,x,y,size,color=BODY,width=1.6,a=1):
    if a<=0:return
    with save(c,x,y,size/24):
        def l(x,y,u,v,s=width):line(c,x,y,u,v,color,s,a)
        def p(*seq,s=width):path(c,seq,color,s,a)
        def b(x,y,w,h,r=0,s=width):box(c,x,y,w,h,color,r,a,s)
        def o(x,y,r,s=width):circ(c,x,y,r,color,a,s)
        if icon=='more':
            for t in [-7,0,7]:o(t,0,1.66,0)
        elif icon=='plus':
            l(-7,0,7,0);l(0,-7,0,7)
        elif icon=='annotate':
            p((-9,9),(-8,4),(-13,-3,-5,-11,2,-9.6),(10,-8,13,2,6,7),(2,10,-3,9,-5,8),(-9,9))
            l(-4,0,4,0);l(0,-4,0,4)
        elif icon=='comment':
            p((-9,9),(-8,4),(-13,-3,-5,-11,2,-9.6),(10,-8,13,2,6,7),(2,10,-3,9,-5,8),(-9,9))
            l(-3,-2,3,-2);l(-3,1.8,1,1.8)
        elif icon=='sliders':
            l(-9,-5,9,-5);l(-6,0,6,0);l(-3,5,3,5)
        elif icon=='search':
            o(-1.7,-1.7,7.23);l(3.61,3.61,9.3,9.3)
        elif icon in ['split','panel']:
            b(-9,-8,18,16,3);v=-3.2 if icon=='split' else 3.2;l(v,-8,v,8)
        elif icon=='clock':
            o(0,0,9.41);p((0,-5),(0,0),(-2.87,2.77))
        elif icon=='focus':
            o(0,0,9.4);o(0,0,4.27)
        elif icon=='folder':
            p((-9,6.1),(-9,-5.7),(-9,-8,-6.8,-8),(-3.2,-8),(-1,-5.8),(5.5,-5.8),(8,-5.8,8,-3.6))
            p((-9,6.2),(-7.3,-1.48),(-7,-3,-5.61,-3),(8.2,-3),(10.4,-3,10,-1.2),(8.15,5.9),(7.7,7.1,6.46,7.1),(-7.12,7.1),(-9,7.1,-9,6.2))
        elif icon=='tools':
            p((-8,-2),(-8,-6),(-2,-6),(0,-9),(6,-9),(7,-5),(9,-5),(9,-2))
            b(-9,-2,18,10,3);l(-2,2,2,2)
        elif icon=='apps':
            for u in (-8,1.4):
                for v in (-8,1.4):b(u,v,6.75,6.75,1.59)
        elif icon=='shapes':
            b(-8.1,-8.1,6.4,6.4,1.9);o(5.1,-4.8,3.44);o(4.8,4.8,3.31)
            p((-8.6,4.6),(-4.9,.85),(-.98,4.62),(-4.9,8.48),(-8.6,4.6))
        elif icon=='branch':
            o(-5.3,-6.2,2.7);o(-5.3,6.4,2.7);o(5.11,6.4,2.7)
            l(-5.3,-3.2,-5.3,3.51)
            p((5.11,3.41),(5.11,-3.07),(5.11,-6.12,1.5,-6.12),(.25,-6.12))
            p((2.54,-8.2),(-.31,-6),(2.54,-3.67))
        elif icon=='new':
            p((8,1.19),(8,4.9),(8,8,4.91,8),(-5.2,8),(-8.4,8,-8.4,4.4),(-8.4,-5.25),(-8.4,-8,-5.2,-8),(-1.66,-8))
            p((-3.25,2.78),(-2.5,-.87),(5.87,-9.26),(7.2,-10.65,8.67,-9.21),
              (9.94,-7.77,8.54,-6.36),(.44,1.88),(-3.25,2.78))
        elif icon=='out':
            p((-4,-7),(7,-7),(7,4));l(-7,7,7,-7)
        elif icon=='chevron':
            p((-5.7,-2.62),(0,3.05),(5.7,-2.62))
        elif icon=='right':
            p((-2.81,-5.9),(2.81,0),(-2.81,5.9))
        elif icon in ('back','forward'):
            d=1 if icon=='back' else -1
            l(7*d,0,-7*d,0);p((-1*d,-5.7),(-7*d,0),(-1*d,5.76))
        elif icon=='reload':
            ring(c,0,0,7.8,-22,323,color,width,a)
            p((1.57,-1.87),(7.38,-1.87),(7.38,-8.22))
        elif icon=='globe':
            o(0,0,9.57);l(-9,0,9,0)
            p((0,-9.52),(-5.88,-4.68,-5.88,4.68,0,9.52),(5.88,4.68,5.88,-4.68,0,-9.52))
        elif icon=='expand':
            for i in [-1,1]:
                p((7*i,0),(7*i,-7*i),(0,-7*i));l(7*i,-7*i,3*i,-3*i)
        elif icon=='summary':
            l(-7.5,-6,7.5,-6);l(-7.5,-.8,1.5,-.8);l(-7.5,4.5,-1.7,4.5)
            p((5.5,-.21),(8.7,3.53),(5.5,7.49))
        elif icon in ['file','patch']:
            p((-8,7.3),(-8,-7.3),(-8,-10,-5.2,-10),(3,-10),(8,-4.8),(8,7.4),(8,10,5.5,10),(-5.2,10),(-8,10,-8,7.3))
            if icon=='file':
                p((3,-10),(3,-5.14),(8,-5.14));l(-4,1,4,1);l(-4,4.77,2,4.77)
            else:
                l(-2.75,-1.54,2.75,-1.54);l(0,-4.36,0,1.2);l(-2.75,5,2.75,5)
        elif icon=='terminal':
            b(-10,-8,20,16,3.4);p((-5,-3.71),(-1,-.28),(-5,3.4));l(1,3.61,5,3.61)
        else:raise KeyError(icon)

@cache
def ui_selection():
    # Keep the original in-product Codex selector tile in context in the left rail.
    # This is an unmodified crop of OpenAI's 'Designed' illustration.
    im=Image.open(P/'private'/'current10.png').convert('RGBA')
    px=np.array(im.crop((205,196,267,258)),dtype='u1')
    return sk.Image.fromarray(px,colorType=sk.ColorType.kRGBA_8888_ColorType,
                              alphaType=sk.AlphaType.kOpaque_AlphaType,copy=True)
@cache
def sidebar_image(title,width):
    s=sk.Surface(1920,1080)
    draw_sidebar(s.getCanvas(),title,width)
    return s.makeImageSnapshot()
def sidebar(c,title=TAG,width=SIDE):
    c.drawImage(sidebar_image(title,width),0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
def draw_sidebar(c,title=TAG,width=SIDE,height=1080):
    box(c,0,0,1920,height,WHITE)
    box(c,0,0,1920,89,RAIL)
    for i,(base,edge) in enumerate([('FA615A','DF564D'),('FCBF2D','E6AA20'),('29C443','24B739')]):
        circ(c,48+38*i,44.5,11.74,edge);circ(c,48+38*i,44.5,10.88,base)
    for i,name in enumerate(('back','forward')):stroke(c,name,177+53*i,44.5,30.1,'69696A' if not i else 'C1C1C1')
    txt(c,title,966,43,30.4,BODY,558,align=.5,k=-.022)
    stroke(c,'terminal',1807,44,31,'575757',1.45)
    stroke(c,'panel',1863,44,31,'575757',1.49)
    box(c,0,89,106,height-89,RAIL)
    box(c,106,89,width-106,height-89,PANE)
    line(c,width,89,width,height,RULE,1.6)
    tile=ui_selection()
    c.drawImageRect(tile,R(11,102,84,84),sk.SamplingOptions(sk.CubicResampler.Mitchell()))
    for y,name in [(232,'focus'),(323,'clock'),(412,'folder'),(501,'tools'),(608,'shapes'),(698,'branch'),(788,'apps')]:
        stroke(c,name,53,y,38,'595A5C',1.52)
    circ(c,70,301,10.2,RAIL);circ(c,70,301,8.25,'2B6DCD')
    line(c,17,556,89,556,'D8D8D8',1.22)
    txt(c,'Codex',139,142.5,44,'2C2C2D',615,k=-.035)
    stroke(c,'chevron',291,146,30,'606062')
    for i,key in enumerate(['sliders','search','split']):
        stroke(c,key,width-169+58*i,143,32.4,'565758',1.57)
    stroke(c,'new',161,232,34,'28292A',1.56)
    txt(c,'New chat',197,230,31.22,'303032',420,k=-.018)
    txt(c,'Pinned',140,340,30.7,'969699',484,k=-.022)
    stroke(c,'folder',158,412,35,'333437',1.52)
    txt(c,'harbor',197,411,32,BODY,451,k=-.018)
    box(c,121,448,width-139,71,'E9EAED',20)
    txt(c,title,197,482,31.16,BLACK,466,k=-.019)
    stroke(c,'out',width-111,483,29,'444548')
    stroke(c,'branch',width-54,483,31,'444548')
    txt(c,'Recents',140,596,30.7,'999A9D',484,k=-.022)
    for i,thread in enumerate(['Train windows','Sunset palette','Map labels']):
        txt(c,thread,141,665+i*70.5,31.4,'515358',434,k=-.021)
    # Keep the quieter threads visible and the divider continuous in the two-pane crop.
    box(c,0,522,width-1,height-522,grad(0,522,0,903,[('FFFFFF',0),('FFFFFF',.18),('FFFFFF',.33)]))

def tabs(c,width=1920,scale=1,selected=True,url='127.0.0.1:4173',tag='Summary'):
    z=scale
    with save(c,0,0,z):
        w=width/z
        box(c,0,0,w,179,WHITE)
        stroke(c,'summary',54,43,35,'68686A',1.54)
        txt(c,tag,90,42,29,SECOND,437,k=-.023)
        end=103+tw(tag,29,437,k=-.023)
        box(c,end+13,14,192,60,'F2F2F4',17)
        stroke(c,'globe',end+49,44,34,'313135',1.61)
        txt(c,'Browser',end+82,42.5,29,BLACK,499,k=-.023)
        stroke(c,'plus',end+247,44,31,LABEL,1.41)
        stroke(c,'expand',w-57,44,30,SECOND,1.36)
        for i,k in enumerate(['back','forward','reload']):
            stroke(c,k,47+i*66,132,34,['626265','B7B7B8','696A6B'][i],1.45)
        txt(c,url,w*.5,130.3,29,BODY,451,align=.5,k=-.02)
        text='Commenting' if selected else 'Annotate'
        w0=tw(text,29,480,k=-.019)+86
        x=w-w0-20
        if selected:box(c,x,101,w0,62,'E9F0FA',16)
        stroke(c,'annotate',x+35,132,34,'2C64AC' if selected else BODY,1.58)
        txt(c,text,x+63,130.8,29,'245BA0' if selected else BODY,480,k=-.019)
        line(c,0,178,w,178,RULE,1.52)
def pin(c,x,y,k=1,a=1,bg=PIN):
    if k<=0 or a<=0:return
    with save(c,x,y,k):
        p=poly([(-23,23),(-20.1,13),(-30,-6,-19,-25,.3,-25),
                (15.9,-25,25.9,-14,25.9,-.3),(25.9,15.2,13.8,25.3,.3,25.3),
                (-4.2,25.3,-8.13,24.3,-11.2,22),(-21.11,25.13),(-24.4,25.8,-23,23)],True)
        with save(c,0,2.6):path(c,p,'0D2252',3.3,a*.29,4.2)
        path(c,p,WHITE,6.84,a)
        path(c,p,bg,0,a)
        txt(c,'1',1,-.33,26.8,WHITE,679,a,.5,k=-.022)
def annotation_pose(f):
    r=sm(f,LIFT,DOCK)
    x=glide(f,[(LIFT,960.),(366,998,12.67),(391,TX-37,9.83),(DOCK,TX)])
    y=glide(f,[(LIFT,690.),(366,611,-11.94),(387,281,-10.1),(DOCK,TY)])
    k=1-sm(f,LIFT+8,DOCK)*.853
    return x,y,k
def feedback(c,f):
    """The selected region is kept in registration as it becomes the attachment."""
    x,y,k=annotation_pose(f)
    t=sm(f,LIFT,DOCK)
    mask_x=glide(f,[(LIFT,960.),(366,999,11.89),(391,TX-36,10.3),(DOCK,TX)])
    mask_y=glide(f,[(LIFT,540.),(366,559,-1.7),(387,273,-9.68),(DOCK,TY)])
    w=glide(f,[(LIFT,1920.),(362,1650,-47),(380,599,-44),(DOCK,THUMB)])
    h=glide(f,[(LIFT,1080.),(366,959,-18),(388,312,-24.3),(DOCK,THUMB)])
    radius=glide(f,[(LIFT,0),(367,36),(386,57),(DOCK,23)])
    l=mask_x-w*.5;v=mask_y-h*.5
    with save(c):
        clip(c,l,v,w,h,radius)
        with save(c,x,y,k):
            c.translate(-960,-690)
            O.before_app(c,min(f,LIFT))
            # A region selection also works on custom graphics.
            u=sm(f,294,317)
            if u>0:
                x0=838;y0=591;ww=244;hh=188
                box(c,x0,y0,ww,hh,PIN,15,.132*u)
                rim=sk.Path();rim.addRoundRect(R(x0,y0,ww,hh),15,15)
                path(c,reveal(rim,0,out(f,294,319,2.37)),WHITE,6.81,.94*u)
                path(c,reveal(rim,0,out(f,294,319,2.37)),PIN,4.1,u)
                p=land(f,306,330,.106,.61)
                if f<RELEASE:pin(c,960,649,p,sm(f,306,312))
        if f<=370:
            with save(c,0,-181*(1-out(f,263,293,2.66))-193*sm(f,349,367)):
                tabs(c,1920,1,selected=f>=284)
    if t>0:box(c,l+.6,v+.6,w-1.2,h-1.2,'283749',radius,t*.39,1.33)
def user_words(c,f):
    if f<393:return
    small=out(f,394,416,2.38)
    end=tw('1 comment',32.3,482,k=-.022)+88.
    bx=BOUND-end
    by=351.
    if small>0:
        with save(c,0,(1-small)*17):
            box(c,bx,by-34,end,68,'FFFFFF',34,small)
            box(c,bx,by-34,end,68,'DBDDE0',34,small,1.79)
            stroke(c,'comment',bx+38,by+1,28,SECOND,1.55,small)
            txt(c,'1 comment',bx+66,by-1.47,32.3,BODY,482,small,k=-.022)
    x=glide(f,[(395,BOUND-137),(409,BOUND-MW*.81,-21),(431,MX)])
    if f>402:
        box(c,x,MY-51,BOUND-x,102,CHIP,39,sm(f,402,414))
        with save(c):
            clip(c,x+3,MY-47,BOUND-x-7,94,34)
            offset=0
            for i,(w,start) in enumerate([('Add ',408),('Harbor ',404),('to Line 2. ',415),('Test the replay.',423)]):
                p=out(f,start,start+21,2.52)
                px=MX+36+tw(MESSAGE[:offset],39,428,k=-.023)
                txt(c,w.rstrip(),px+42*(1-p),MY-2-(1-p)*38,39,BODY,428,sm(f,start,start+12),k=-.023)
                offset+=len(w)
def file_pill(c,x,y,w=NOTELINK_W,sz=NOTE_SZ,a=1,name='route.js',shade=CHIP,color=BLUE):
    box(c,x-4,y-sz*.69,w+8,sz*1.52,shade,sz*.37,a)
    stroke(c,'file',x+23,y+2,sz*.88,'65666B',1.51,a)
    txt(c,name,x+49,y,sz,color,488,a,k=NOTE_K)
def diagnosis(c,f,anchor=True):
    if f<REPLY:return
    r=out(f,REPLY,REPLY+15)
    txt(c,'Line 2 in',NOTE_X,NOTE_Y,NOTE_SZ,BODY,NOTE_W,r,k=NOTE_K)
    if anchor:file_pill(c,FILE_START,NOTE_Y,a=r)
    txt(c,'goes straight from',FILE_START+NOTELINK_W+18,NOTE_Y,NOTE_SZ,BODY,NOTE_W,sm(f,REPLY+5,REPLY+22),k=NOTE_K)
    if anchor:
        txt(c,O.FROM,NAME_A,SECOND_Y,NOTE_SZ,BODY,NOTE_W,sm(f,REPLY+13,REPLY+27),k=NOTE_K)
        txt(c,O.TO,NAME_B,SECOND_Y,NOTE_SZ,BODY,NOTE_W,sm(f,REPLY+18,REPLY+32),k=NOTE_K)
    txt(c,' to ',NAME_A+note_width(O.FROM),SECOND_Y,NOTE_SZ,BODY,NOTE_W,sm(f,REPLY+16,REPLY+30),k=NOTE_K)
    txt(c,'.',NAME_B+note_width(O.TO),SECOND_Y,NOTE_SZ,BODY,NOTE_W,sm(f,REPLY+18,REPLY+32),k=NOTE_K)
def context(c,f):
    if f>=LIFT:sidebar(c)
    feedback(c,f)
    if f>=LIFT:
        user_words(c,f)
        diagnosis(c,f)

def changed_files(c,x,y,k=1,impact=0):
    """Macro reconstruction of OpenAI's current Edited files summary."""
    with save(c,x,y,k):
        box(c,0,0,614,284,WHITE,31)
        box(c,0,0,614,284,'E2E2E5',31,1,1.41)
        box(c,22,25,69,69,'F3F3F4',18)
        stroke(c,'patch',56,59,39,'525255',1.62)
        txt(c,'Edited 2 files',113,39.6,24.8,BLACK,448,k=-.023)
        txt(c,'+13',113,75.2,24.8,GREEN,452,k=-.023)
        box(c,475,26,116,65,blend('FFFFFF','EAEFF4',impact),21)
        box(c,475,26,116,65,'DADBDD',21,1,1.5)
        txt(c,'Review',533,58,24.8,BLACK,468,align=.5,k=-.023)
        for i,(name,count) in enumerate([('route.js','+1'),('route.test.js','+12')]):
            yo=150+i*64
            txt(c,name,28,yo,25,BLACK,453,k=-.023)
            txt(c,count,585,yo,25,GREEN,460,align=1,k=-.014)

def sheets():
    ff=[274,292,315,346,363,375,389,402,420,439,498,552]
    contact([(f,context) for f in ff],'pin',464)
    still(lambda c:context(c,544),'codex-ui')
    still(lambda c:context(c,341),'in-browser')
if __name__=='__main__':sheets()

