"""Measured artwork for the terminal and the functional waveform player."""
from soundprint import *
from clocking import *

CLI_BG='1F1F1F'
CLI_TOOL_BG='1B1B1A'
CLI_TOP='282828'
CLI_DOTS='808080'
CLI_TIP='969591'
CLI_TEXT='DEDDD5'
CLI_COMMAND='F3F2EF'
CLI_TINT='AFB8FC'
CLI_RULE='515150'
CLI_DONE='82C284'
CLI_OK='2A4533'
CLI_FAIL='502D2A'
CLI_END='73716C'
UNIT=64./106.
PAPER_UI='F7F5EF'
UI_BLACK='242320'
UI_RED='DF6845'
UI_PIN='D7562C'
ASK='Let me scrub the waveform.'
CHECK='Test both ends.'
LABEL='Claude Code'
HEADING='Build in your terminal'
READ='Claude reads your code'
REVIEW='You review the edit'
PLAY='Listen for the rewind'
PROMPT_RES=126

@lru_cache(maxsize=16)
def prompt_metrics(text):
    """Actual pen positions, whitespace cuts and optical centre in em units."""
    f=face('mono',420,PROMPT_RES)
    if not text:return (0.,),(0.,),.0
    glyphs,offset=f.getmask2(text,mode='L',anchor='ls')
    a=np.asarray(glyphs,dtype='u1').reshape(glyphs.size[1],glyphs.size[0])
    columns=np.flatnonzero(np.max(a,axis=0))+offset[0]
    pens=[f.getlength(text[:i]) for i in range(len(text)+1)]
    if len(columns)==0:
        steps=tuple(t/PROMPT_RES for t in pens)
        return steps,steps,steps[-1]*.5
    cuts=[]
    for stop in pens:
        k=int(np.searchsorted(columns,stop))
        if k==0 or k==len(columns):
            cuts.append(stop)
        else:
            gap=.5*(1.+columns[k-1]+columns[k])
            cuts.append(float(clamp(gap,stop-6.,stop+6.)))
    centre=.5*(1.+columns[0]+columns[-1])
    return tuple(x/PROMPT_RES for x in pens),tuple(x/PROMPT_RES for x in cuts),float(centre/PROMPT_RES)

# Each letter bearing follows its freetype advance. This keeps the insertion
# point aligned through close crops as well as the full app.
def cells(s,size):return len(s)*UNIT*size

def lock(c,x=X,y=530,alpha=1.,size=86.,plane=None,tint=PAPER,shift=(0.,0.),soft=0.):
    mask=c.atlas.text(LABEL,'sans',490,-.042)
    w=mask.metrics(size)[0]
    icon=size*1.064
    space=.276*size
    ox=x-(w+icon+space)*.5
    c.icon('star',ox+icon*.5,y,icon,CORAL,alpha,plane=plane,blur=shift,soft=soft)
    c.type(LABEL,x+(icon+space)*.5,y,size,tint,alpha,weight=490,track=-.042,plane=plane,blur=shift,soft=soft)

def thought(c,text,x=X,y=532,size=79.,color=PAPER,alpha=1.,soft=0.,shift=(0.,0.),plane=None):
    c.type(text,x,y,size,color,alpha,weight=470,track=-.039,plane=plane,soft=soft,blur=shift)

def chrome(c,x=104,y=138,w=1712,h=804,alpha=1.,caption='playback — claude',plane=None,
           dots=1.,cap=1.,border=1.,shade=1.,body=CLI_BG,grace=.0):
    p=plane or c.plane
    # Match the charcoal title bar, low corner radius and equal gray title dots
    # of the dark terminal shown on Anthropic's product page.
    c.box(x-3,y+22,w+6,h+9,'3F130C',.29*shade*alpha,soft=37,r=26,plane=p)
    c.box(x,y+5,w,h,'210904',.32*shade*alpha,soft=6.,r=27.,plane=p)
    c.box(x,y,w,h,body,alpha,r=25,plane=p)
    c.box(x,y,w,81,CLI_TOP,alpha,r=25,plane=p)
    c.box(x,y+49,w,32,CLI_TOP,alpha,plane=p)
    c.box(x,y+80,w,1.3,'171717',alpha,plane=p)
    c.box(x,y,w,h,'FFF2E8',.22*border*alpha,r=25,outline=1.3,plane=p)
    c.box(x+15,y+1,w-30,1.8,'FFD8C0',.18*border*alpha,plane=p)
    if dots>0:
        for i in range(3):
            c.dot(x+42+49*i,y+41,25,CLI_DOTS,dots*alpha,plane=p)
    if caption and cap>.001:
        c.type(caption,x+w*.5,y+41,28,'C4C1BC',alpha*cap,weight=505,track=-.022,plane=p,resolution=78)
    if grace>.001:
        c.box(x+4,y+3,w*.38,h-6,'E6BCA6',grace,r=22,gradient=body,axis=(.94,.18),plane=p)

def shell(c,x=216,y=340,size=46,alpha=1.,plane=None):
    c.mono('~/playback',x,y,size,CLI_TIP,alpha,align='baseline',plane=plane)
    c.mono('%',x+cells('~/playback ',size),y,size,'848482',alpha,align='baseline',plane=plane)
    c.mono('claude',x+cells('~/playback % ',size),y,size,CLI_TEXT,alpha,align='baseline',plane=plane)

def welcome(c,x=216,y=451,size=52,alpha=1.,plane=None):
    c.icon('aster',x+size*.37,y-size*.34,size*.55,CORAL,alpha,plane=plane)
    left=x+size*.91
    c.mono('Welcome to',left,y,size,CLI_TIP,alpha,align='baseline',plane=plane)
    main=left+cells('Welcome to ',size)
    c.mono(LABEL,main,y,size,CORAL,alpha,align='baseline',plane=plane)
    c.mono('!',main+cells(LABEL,size),y,size,CLI_TIP,alpha,align='baseline',plane=plane)

def shortcuts(c,x=224,y=785,size=33,alpha=1.,plane=None):
    c.mono('? for shortcuts',x,y,size,CLI_TIP,alpha,align='baseline',plane=plane)

def prompt(c,text=ASK,count=None,y=618,x=207,width=1506,height=160,size=54.,alpha=1.,
           field=1.,caret=1.,tint=CORAL,plane=None,focus=0.,dx=0.,blur=(0.,0.),mark=True):
    p=plane or c.plane
    if count is None:count=len(text)
    count=int(clamp(count,0,len(text)))
    line=x+112+dx
    pens,stops,_=prompt_metrics(text)
    end=line+size*pens[count]+4.
    c.box(x,y-height*.5,width,height,mix('696967',tint,focus),field*alpha,r=19.,outline=2.3,plane=p)
    if mark:c.mono('>',x+53+dx,y,size*1.1,'ECEBE8',alpha*float(mark),plane=p,blur=blur)
    if count:
        cut=p(line+size*stops[count],y)[0]
        c.mono(text,line,y+size*.332,size,CLI_COMMAND,alpha,align='baseline',plane=p,blur=blur,
               resolution=PROMPT_RES,clip=(-3200.,-2200.,cut,2800.))
    if caret>0:
        c.rect(end,y,6.,size*1.15,tint,alpha*caret,plane=p)
    return p(end,y)

def clock(c,t,x,y,size,color=UI_BLACK,align='right',alpha=1.,weight=425,plane=None,soft=.0):
    s=stamp(t)
    unit=size*(UNIT-.031)
    if align=='center':x-=len(s)*unit*.5
    if align=='right':x-=len(s)*unit
    for i,a in enumerate(s):
        c.mono(a,x+unit*i,y+size*.344,size,color,alpha,align='baseline',resolution=151,
               weight=weight,plane=plane,soft=soft)

def header(c,t,alpha=1.,pl=None,shift=0.,scale=1.):
    p=(pl or c.plane).shift(0.,shift)
    c.type('Miami Spice',160.,176.,43.5*scale,UI_BLACK,alpha,align='left',weight=490,track=-.035,plane=p,resolution=125)
    c.type('Grumplefunk',160.,223.,29.5*scale,'76726A',alpha,align='left',weight=410,track=-.035,plane=p,resolution=90)
    clock(c,t,1550.,194.,45.1*scale,UI_BLACK,alpha=alpha,plane=p)
    c.mono('/ 00:09.67',1760.,197.,32.6*scale,'79756C',alpha,align='right',weight=410,plane=p,resolution=100)

def transport(c,alpha=1.,pl=None,shift=0.,pause=1.,press=0.,hover=0.):
    p=(pl or c.plane).shift(0.,shift)
    stature=1.-press*.07
    c.dot(X,881.6,115.2*stature,mix(UI_BLACK,'393832',hover),alpha,plane=p)
    c.icon('pause',X,881.6,56.*stature,'FFFDF6',alpha*pause,plane=p)
    c.icon('play',X,881.6,56.*stature,'FFFDF6',alpha*(1.-pause),plane=p)
    c.icon('back',825.6,881.6,39.2,UI_BLACK,alpha,plane=p)
    c.icon('repeat',1094.4,881.6,39.2,UI_BLACK,alpha,plane=p)

def cursor(c,x,y,size=64.,alpha=1.,press=.0,blur=(.0,.0),shape='pointer',plane=None):
    if alpha<.001:return
    p=plane or c.plane
    size*=1.-.094*press
    xx=x+21.*size/64. if shape=='pointer' else x
    yy=y+28.*size/64. if shape=='pointer' else y
    c.icon(shape+'_border',xx+size*.025,yy+size*(.115-.07*press),size,'100803',.34*alpha,
           soft=3.0-1.6*press,plane=p,blur=blur)
    c.icon(shape+'_border',xx,yy,size,'FFFCF6',alpha,plane=p,blur=blur)
    c.icon(shape,xx,yy,size,'171714',alpha,plane=p,blur=blur)

def tag(c,x,y,t,alpha=1.,rise=.0,plane=None):
    if alpha<=.001:return
    x=clamp(x,256,1664)
    y-=43.9+rise
    p=plane or c.plane
    c.rect(x+1.6,y+3.4,184.,57.6,'332C22',alpha*.12,r=9.6,soft=6.,plane=p)
    c.rect(x,y,184.,57.6,UI_BLACK,alpha,r=9.6,plane=p)
    clock(c,t,x,y,31.8,'FFFAF1','center',alpha,440,plane=p)

def player(c,a,frac,pl=flat,alpha=1.,buttons=1.,head=1.,pressed=0.,pause=1.,hover=None,
           info=0.,tagRise=0.,panel=True,options=None,headerY=0.,footerY=0.,
           transport_press=0.,transport_hover=0.):
    opts=options or {}
    if panel:c.world(PAPER_UI,shade=0.,grain=.002)
    c.use(pl)
    if head>0:header(c,frac*LENGTH*BEAT,head*alpha,shift=headerY)
    if buttons>0:transport(c,buttons*alpha,shift=footerY,pause=pause,press=transport_press,hover=transport_hover)
    sample=(hover,info) if hover is not None else (.0,.0)
    a.ui(frac,y=537.6,drag=pressed,alpha=alpha,hover=sample,**opts)
    if hover is not None:
        x=160.+1600.*hover
        tag(c,x,289.6,hover*LENGTH*BEAT,info*alpha,tagRise,plane=pl)
    c.use()

