"""One fictional Gemini export, set as a legible Google Sheets workspace crop."""
from instrument import *
from scipy.interpolate import PchipInterpolator
from gemini import pointer,PROMPT
from interface import planar
from timing import CHOOSE,ARRIVAL
TEXT=0x202124
GREY=0x444746
GRAY=0x606468
HAIR=0xDADCE0
MENU=0xF9FBFD
BAR=0xF0F4F9
SOFT=0xD3E3FD
BLUE=0x0B57D0
HEAD=0xF8F9FA
PANEL=0xE8F0FE
RULER=0xBDC1C6
COL=(46.,149.,266.,375.,478.,581.,684.,787.,890.,993.,1096.)
ROW=143.
PITCH=24.
WIDTH=1280.
CELL_SIZE=13.83
CELL_WEIGHT=434
@cache
def camera():
    table=a([
        [ARRIVAL,191.3,201.25,5.17],
        [31.811,190.4,196.94,5.13],
        [32.219,216.,149.,4.278],
        [32.587,287.,155.,3.174],
        [33.168,304.,162.,3.044],
        [33.772,237.,179.,3.961],
        [34.392,214.,188.,4.317],
        [CHOOSE,199.,191.,4.489],
        [35.381,176.47,179.,5.358],
        [35.734,173.,174.,5.514],
        [36.163,172.,169.5,5.718]])
    return PchipInterpolator(table[:,0],table[:,1:],axis=0)
def pose(t):
    if t<ARRIVAL:t=ARRIVAL-.153*(1.-math.exp((t-ARRIVAL)/.153))
    return camera()(min(t,36.16)).tolist()
def title(c):
    rr(c,.0,.0,WIDTH,98.,.0,MENU)
    blit(c,emblem('sheets'),11.,7.,43.)
    label(c,PROMPT,62.,17.,18.5,435,TEXT,track=-.018)
    x=62.+measure(PROMPT,18.5,435,-.018)+23.
    icon(c,'star_border',x,17.,17.,GREY)
    icon(c,'drive_file_move',x+30.,17.,18.,GREY)
    icon(c,'cloud_done',x+61.,17.,18.,GREY)
    x=62.
    for caption in ('File','Edit','View','Insert','Format','Data','Tools','Extensions','Help'):
        label(c,caption,x,39.5,14.,435,GREY,track=.0)
        x+=measure(caption,14.,435,.0)+17.5
    rr(c,11.,57.,WIDTH-22.,40.,22.,BAR)
    for k,name in enumerate(('search','undo','redo','print','format_paint')):
        icon(c,name,34.+k*31.,77.,18.6,GREY)
    label(c,'100%',184.,77.,13.7,547,GREY)
    icon(c,'arrow_drop_down',229.,77.,17.,GREY)
    for x in (247.,388.,524.,641.,771.):
        rr(c,x,66.,1.,22.,.0,HAIR)
    icon(c,'attach_money',265.,77.,16.8,GREY)
    label(c,'%',296.,77.,14.,530,GREY,align=.5)
    label(c,'.0',319.,74.,12.,547,GREY,align=.5)
    label(c,'.00',347.,74.,12.,547,GREY,align=.5)
    for j,d in ((319.,-1.),(347.,1.)):
        line(c,j-5.,82.,j+5.,82.,1.,GREY)
        path(c,[(j+2.*d,79.7),(j+5.*d,82.),(j+2.*d,84.3)],1.,GREY)
    label(c,'123',374.,77.,13.4,517,GREY,align=.5)
    label(c,'Default…',402.,77.,13.7,540,GREY)
    icon(c,'arrow_drop_down',511.,77.,17.,GREY)
    icon(c,'remove',543.,77.,15.,GREY)
    rr(c,561.,65.,38.,24.,3.,GRAY,stroke=.96)
    label(c,'10',580.,77.,14.,530,GREY,align=.5)
    icon(c,'add',618.,77.,16.,GREY)
def formula(c,chosen):
    rr(c,.0,98.,WIDTH,25.,.0,W)
    label(c,'2:2' if chosen else 'A1',14.,110.5,12.9,496,GREY)
    icon(c,'arrow_drop_down',87.,110.5,16.,GREY)
    rr(c,100.,102.,1.,17.,.0,HAIR)
    # Formula bar mark in a drawn oblique sans. No serif math fallback.
    label(c,'fx',118.,110.5,16.,579,0x85898D,track=-.077,align=.5,slant=-.24)
    label(c,DATA[1 if chosen else 0][0],144.,110.5,13.4,427,TEXT,family=CELL,track=.0)
def grid(c,factor,point=0.,body=True,selection=True,headings=True,first=False):
    chosen=factor>=.5
    rr(c,0.,123.,WIDTH,635.,.0,W)
    rr(c,0.,123.,WIDTH,ROW-123.,.0,HEAD)
    rr(c,0.,123.,46.,635.,.0,HEAD)
    rr(c,0.,ROW+PITCH*(1.-.0),WIDTH,PITCH,.0,PANEL,factor)
    rr(c,COL[0],123.,COL[1]-COL[0],20.,.0,SOFT,1.-factor)
    rr(c,.0,ROW,46.,PITCH,.0,SOFT,1.-factor)
    rr(c,.0,ROW+PITCH,46.,PITCH,.0,0xE0E2E5,point*(1.-factor))
    rr(c,.0,ROW+PITCH,46.,PITCH,.0,BLUE,factor)
    for j,(lo,hi) in enumerate(zip(COL,COL[1:])):
        rr(c,lo,123.,1.,493.,.0,HAIR)
        if headings or j>2:label(c,chr(65+j),.5*(lo+hi),133.,12.,507 if j==0 else 441,0x174EA6 if j==0 and not chosen else GREY,align=.5)
    for r in range(18):
        y=ROW+PITCH*r
        rr(c,0.,y,WIDTH,1.,.0,HAIR)
        label(c,str(r+1),23.,y+PITCH*.5,12.,512 if r==0 else 445,W if chosen and r==1 else GREY,align=.5)
    rr(c,45.,123.,1.4,580.,.0,RULER)
    rr(c,.0,142.,WIDTH,1.3,.0,RULER)
    rr(c,.0,123.,WIDTH,1.,.0,HAIR)
    if body or not headings or first:
        for j,row in enumerate(DATA if body else DATA[:1]):
            for k,txt in enumerate(row):
                y=ROW+PITCH*(j+.5)
                right=j>0 and k==0
                x=COL[k+1]-5.4 if right else COL[k]+5.1
                label(c,txt,x,y+.51,CELL_SIZE,CELL_WEIGHT,0x202124,track=.0,
                      align=1. if right else .0,family=CELL)
    if selection:
        rr(c,46.,ROW+PITCH,WIDTH-46.,PITCH,.0,BLUE,factor,1.76)
        rr(c,46.6,ROW+.32,102.7,PITCH,.0,BLUE,1.-factor,1.93)
        disk(c,149.,ROW+PITCH,3.98,W,1.-factor)
        disk(c,149.,ROW+PITCH,3.12,BLUE,1.-factor)
def approach(pos):
    # Leave all three times clear on the way up the left margin.
    # This added bow has zero displacement at both ends of the eased move.
    return (mix(339.,25.,pos),
            mix(229.,179.,pos)+39.*math.sin(pos*PI)+170.*pos**3*(1.-pos))
def setup(c,t):
    c.clear(color(MENU))
    x,y,z=pose(t)
    a0=step(CHOOSE-.011,CHOOSE+.053,t)
    c.save();c.scale(z,z);c.translate(-x,-y)
    title(c);formula(c,a0>.5);grid(c,a0,step(34.422,34.608,t))
    pos=ee(33.349,CHOOSE-.083,t)
    pos2=step(CHOOSE+.364,CHOOSE+.867,t)
    x,y=approach(pos)
    x-=39.*pos2
    y+=8.*pos2
    click=math.exp(-((t-CHOOSE)*37.)**2)
    pointer(c,x,y,.937*(1.-.16*click),-5.,step(33.233,33.467,t)*(1.-pos2))
    c.restore()
def expose(s,t,jitter=(0.,0.)):
    planar(s,t,jitter,setup)
if __name__=='__main__':
    s=Stage(736)
    for t in (31.46,32.33,33.,34.5,35.6):
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'sheet-{t:g}.png')
